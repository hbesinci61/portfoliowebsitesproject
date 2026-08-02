"""Parola hash'leme ve JWT token işlemleri.

İKİ TEMEL GÜVENLİK KURALI

1. **Parola asla düz metin saklanmaz.** Veritabanın veya .env dosyan sızarsa
   saldırgan parolayı doğrudan okuyamamalı. Hash tek yönlüdür: paroladan hash
   üretilir, hash'ten parola üretilemez.

2. **Hash için SHA-256 gibi hızlı algoritmalar KULLANILMAZ.** Hızlı olmaları
   saldırganın saniyede milyarlarca deneme yapmasını sağlar. Argon2 kasıtlı
   olarak yavaş ve bellek yoğundur — bu bir kusur değil, tasarım amacıdır.
"""

from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from pwdlib import PasswordHash

from app.config import settings

# Argon2: 2015 Password Hashing Competition kazananı, güncel öneri.
# bcrypt de kabul edilebilir; MD5/SHA ailesi parola için ASLA uygun değildir.
_hasher = PasswordHash.recommended()

_ALGORITHM = "HS256"


def hash_password(plain: str) -> str:
    """Düz paroladan saklanabilir hash üretir."""
    return _hasher.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Parolayı hash ile karşılaştırır.

    `==` ile karşılaştırma YAPILMAZ. Kütüphane sabit zamanlı karşılaştırma
    kullanır — normal karşılaştırma ilk farklı karakterde durur ve geçen süreden
    parolanın kaç karakterinin doğru olduğu anlaşılabilir (timing attack).
    """
    try:
        return _hasher.verify(plain, hashed)
    except Exception:
        # Bozuk/eksik hash formatı da "doğrulanamadı" demektir.
        return False


def create_access_token(subject: str) -> str:
    """Giriş yapan kullanıcı için imzalı token üretir.

    Token ŞİFRELİ DEĞİLDİR, sadece İMZALIDIR. İçeriğini herkes okuyabilir
    (jwt.io'ya yapıştırıp görebilirsin) ama gizli anahtar olmadan
    DEĞİŞTİREMEZ. Bu yüzden token'a asla gizli bilgi konmaz.
    """
    now = datetime.now(UTC)
    payload = {
        "sub": subject,  # kime ait
        "iat": now,  # ne zaman üretildi
        "exp": now + timedelta(minutes=settings.jwt_expire_minutes),  # ne zaman geçersiz
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any] | None:
    """Token'ı doğrular. Geçersiz veya süresi dolmuşsa None döner.

    `jwt.decode` imzayı ve `exp` alanını otomatik kontrol eder — süre kontrolünü
    elle yazmana gerek yok, yazsan da unutma riski olurdu.
    """
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=[_ALGORITHM])
    except jwt.InvalidTokenError:
        # Süre dolmuş, imza tutmuyor, format bozuk — hepsi bu dalda.
        # Hangisi olduğunu İSTEMCİYE söylemiyoruz: saldırgana ipucu verir.
        return None
