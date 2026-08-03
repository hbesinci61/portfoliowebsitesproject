"""Giriş denemesi sınırı — kaba kuvvete karşı.

NEDEN GEREKLİ? İletişim formu sınırlıydı ama giriş ucu sınırsızdı — oysa
saldırganın asıl hedefi burasıdır. Argon2'nin yavaşlığı (~100ms) tek başına
yeterli bir engel değil: saldırgan paralel istek atarak bunu aşar.

NE SAYILIYOR? Yalnızca BAŞARISIZ denemeler. Başarılıları da saysaydık
yöneticiyi kendi paneline girdiği için kilitlemiş olurduk.

Bu modül HTTP bilmez — sınır bir iş kuralıdır. Aşıldığında `RateLimitExceeded`
fırlatır, onu HTTP 429'a çeviren tek yer `main.py`'deki handler'dır.
"""

from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.common.errors import RateLimitExceeded
from app.common.models import LoginAttempt

# 5 deneme / 5 dakika. Parolasını yanlış hatırlayan yönetici için rahatsız
# edici değil; saniyede binlerce deneme yapmak isteyen için anlamlı bir duvar.
LIMIT = 5
WINDOW_SECONDS = 300


def basarisiz_deneme_sayisi(db: Session, ip_hash: str | None) -> int:
    """Bu kaynaktan son pencerede kaç başarısız giriş denendi?"""
    if ip_hash is None:
        # IP okunamadıysa sınır uygulanamaz. Engellemek yerine geçiriyoruz:
        # meşru yöneticiyi kendi panelinden kilitlemek daha kötü bir sonuç.
        return 0

    esik = datetime.now(UTC) - timedelta(seconds=WINDOW_SECONDS)

    stmt = select(func.count()).where(
        LoginAttempt.ip_hash == ip_hash,
        LoginAttempt.created_at > esik,
    )
    return db.execute(stmt).scalar_one()


def sinir_asildi_mi(db: Session, ip_hash: str | None) -> None:
    """Sınır aşıldıysa `RateLimitExceeded` fırlatır.

    KONTROL PAROLA DOĞRULAMASINDAN ÖNCE yapılır. Sonra yapsaydık saldırgan
    her istekte bir Argon2 hesabı yaptırabilirdi — sınırın engellemek istediği
    yükü sınırın kendisi üretirdi.
    """
    if basarisiz_deneme_sayisi(db, ip_hash) >= LIMIT:
        raise RateLimitExceeded(WINDOW_SECONDS)


def basarisizligi_kaydet(db: Session, ip_hash: str | None) -> None:
    """Başarısız denemeyi yazar.

    `commit` BURADA yapılıyor — istisnai bir durum. Sebep: bu kayıt, isteğin
    başarısız olmasından BAĞIMSIZ olarak kalıcı olmalı. Çağıran hemen ardından
    "kimlik hatalı" istisnası fırlatacak; commit etmeseydik sayaç hiç artmaz
    ve sınır hiçbir zaman devreye girmezdi.
    """
    db.add(LoginAttempt(ip_hash=ip_hash))
    db.commit()
