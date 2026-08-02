"""IP bazlı istek sınırlama — veritabanı destekli.

NEDEN VERİTABANI, BELLEK DEĞİL?

İlk sürüm sayacı bir Python sözlüğünde tutuyordu. Tek süreçli bir sunucuda
çalışıyordu ama serverless'a (Vercel) taşınınca tamamen işlevsiz kaldı:
her çağrı ayrı bir süreçte çalışabiliyor, sözlük her seferinde boş doğuyor.
Yani sınır hiç uygulanmıyordu.

Veritabanı bütün süreçlerin paylaştığı tek gerçek kaynak; sayaç orada
tutulunca kaç süreç olduğu fark etmiyor.

NE SAYILIYOR? Kaydedilmiş mesajlar. Doğrulamadan geçemeyen istekler (422)
zaten veritabanına hiçbir şey yazmıyor, yani gerçek zararı doğurmuyorlar.
Korumak istediğimiz şey tablonun spam ile şişmesi.

DAHA İYİSİ NE OLURDU? Redis gibi bir sayaç deposu — yazma yükü daha az ve
tüm istekleri sayabilir. Bu ölçekte gereksiz bir bağımlılık; tek indeksli
bir COUNT sorgusu yeterli.
"""

import hashlib
from datetime import UTC, datetime, timedelta

from fastapi import Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.contact.models import ContactMessage

# Varsayılan sınır: dakikada 5 mesaj. Gerçek bir insanın form doldurma
# hızının çok üstünde, bot için anlamlı bir engel.
LIMIT = 5
WINDOW_SECONDS = 60


def client_ip(request: Request) -> str | None:
    """İsteği atan istemcinin IP'si.

    Vercel gibi bir ters vekil (reverse proxy) arkasında `request.client.host`
    vekilin adresini verir — herkes aynı görünür ve sınır tüm siteyi kilitler.
    Gerçek adres `x-forwarded-for` başlığındadır, ilk değer istemcidir.

    UYARI: Bu başlık istemci tarafından TAKLİT EDİLEBİLİR. Vercel kendi
    başlığını en sona eklediği ve öncekileri koruduğu için mutlak güvenlik
    sağlamaz; kararlı bir spam'ci sınırı aşabilir. Bu kabul edilmiş bir
    takas — amaç kararlı saldırganı değil, gürültüyü engellemek.
    """
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip() or None
    return request.client.host if request.client else None


def hash_ip(ip: str | None) -> str | None:
    """IP'yi geri döndürülemez biçimde etiketler.

    Tuz (salt) olarak JWT anahtarını kullanıyoruz. Tuzsuz SHA-256 yetersiz
    olurdu: IPv4 uzayı sadece 4 milyar adres, saldırgan hepsinin hash'ini
    saatler içinde hesaplayıp tabloyu geri çözebilirdi. Tuz bunu imkânsız kılar.
    """
    if not ip:
        return None
    return hashlib.sha256(f"{settings.jwt_secret}:{ip}".encode()).hexdigest()


def son_mesaj_sayisi(db: Session, ip_hash: str | None) -> int:
    """Bu IP'den son pencerede kaç mesaj gelmiş?"""
    if ip_hash is None:
        # IP okunamadıysa sınır uygulanamaz. Engellemek yerine geçiriyoruz:
        # meşru kullanıcıyı susturmak, birkaç spam mesajından daha kötüdür.
        return 0

    esik = datetime.now(UTC) - timedelta(seconds=WINDOW_SECONDS)

    stmt = select(func.count()).where(
        ContactMessage.ip_hash == ip_hash,
        ContactMessage.created_at > esik,
    )
    return db.execute(stmt).scalar_one()
