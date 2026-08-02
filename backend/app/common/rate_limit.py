"""Basit IP bazlı istek sınırlama.

NEDEN GEREKLİ? İletişim formu herkese açık ve kimlik doğrulaması yok.
Sınır koymazsan bir bot dakikada binlerce kayıt atıp veritabanını şişirir.

BU ÇÖZÜMÜN SINIRLARI — dürüstçe:
- Sayaç BELLEKTE tutulur. Uygulama yeniden başlayınca sıfırlanır.
- Birden fazla worker/sunucu ile çalışırsan her biri kendi sayacını tutar,
  yani gerçek sınır worker sayısı kadar katlanır.
- Ciddi trafik veya çok sunuculu kurulumda yeri Redis'tir (ortak sayaç).

Tek süreçli bir portfolyo sitesi için bu yeterli. Büyürsen değiştirilecek
ilk yer burasıdır.

Bu modül HTTP katmanına aittir (HTTPException fırlatır) — service'ten çağrılmaz.
"""

import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import HTTPException, Request, status

# IP -> son isteklerin zaman damgaları
_hits: dict[str, deque[float]] = defaultdict(deque)

# FastAPI senkron endpoint'leri THREAD HAVUZUNDA çalıştırır, yani bu sözlüğe
# aynı anda birden fazla thread dokunabilir. Lock olmadan sayaç bozulur.
_lock = Lock()


class RateLimiter:
    """Kullanımı:  Depends(RateLimiter(limit=5, window_seconds=60))"""

    def __init__(self, *, limit: int, window_seconds: int) -> None:
        self.limit = limit
        self.window = window_seconds

    def __call__(self, request: Request) -> None:
        ip = request.client.host if request.client else "unknown"
        now = time.monotonic()

        with _lock:
            timestamps = _hits[ip]

            # Pencereden çıkmış eski kayıtları at. deque'in solundan silmek
            # O(1) — normal listede olsaydı her silme listeyi kaydırırdı.
            while timestamps and now - timestamps[0] > self.window:
                timestamps.popleft()

            if len(timestamps) >= self.limit:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=(
                        f"Çok fazla istek gönderdiniz. "
                        f"{self.window} saniye içinde en fazla {self.limit} mesaj."
                    ),
                    # İstemciye ne kadar bekleyeceğini söyler — HTTP standardı.
                    headers={"Retry-After": str(self.window)},
                )

            timestamps.append(now)


def reset() -> None:
    """Testler için sayaçları temizler.

    Olmasa testler birbirini etkilerdi: ilk test 5 istek atınca ikinci test
    daha ilk isteğinde 429 alırdı.
    """
    with _lock:
        _hits.clear()
