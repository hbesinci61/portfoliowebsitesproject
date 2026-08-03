"""Uygulama ayarları.

Ayarlar koda gömülmez, ortam değişkeninden okunur. Neden? Aynı kod lokalde,
test ortamında ve prod'da çalışacak — değişen tek şey bağlantı bilgileri olmalı.
Şifreyi koda yazarsan onu değiştirmek için kod değiştirip yeniden deploy etmen
gerekir ve şifre git geçmişine kalıcı olarak girer.
"""

from functools import lru_cache
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        # .env'de tanımlı olup burada karşılığı olmayan anahtarlar hata vermesin
        extra="ignore",
    )

    database_url: str
    debug: bool = False

    @field_validator("database_url", mode="after")
    @classmethod
    def _normalize_driver(cls, v: str) -> str:
        """Bağlantı adresini psycopg 3 sürücüsüne sabitler.

        NEDEN GEREKLİ? Barındırma sağlayıcıları (Neon, Vercel Storage, Supabase,
        Railway) adresi `postgresql://` önekiyle verir. SQLAlchemy bu öneki
        görünce VARSAYILAN sürücüyü, yani psycopg2'yi arar — biz psycopg 3
        kullandığımız için "ModuleNotFoundError: psycopg2" ile patlar.

        Hata mesajı sorunu hiç anlatmaz ve bulması can sıkıcıdır. Öneki elle
        düzeltmek yerine burada normalleştiriyoruz: kopyala-yapıştır ne gelirse
        gelsin çalışsın.

        `postgres://` biçimi de eski sağlayıcılarda görülür, o da kapsanıyor.
        """
        for eski in ("postgresql+psycopg2://", "postgresql://", "postgres://"):
            if v.startswith(eski):
                return "postgresql+psycopg://" + v[len(eski) :]
        return v

    # NoDecode olmadan pydantic-settings, list[str] tipli bir alanı ortam
    # değişkeninden okurken ÖNCE JSON parse etmeye çalışır ve
    # "http://localhost:3000" geçerli JSON olmadığı için hata verir.
    # NoDecode = "ham string'i bana ver, ayrıştırmayı ben yaparım".
    cors_origins: Annotated[list[str], NoDecode] = Field(default_factory=list)

    # --- Kimlik doğrulama ---
    # Tek yöneticili bir site: kullanıcı tablosu yok, bilgiler ortamdan gelir.
    # Kullanıcı sayısı artacaksa buranın yeri bir `users` tablosudur.
    admin_username: str = "admin"

    # Parolanın KENDİSİ değil, Argon2 hash'i saklanır.
    # Üretmek için:  uv run python -m app.cli hash-password
    admin_password_hash: str = ""

    # Token imzalama anahtarı. Sızarsa saldırgan istediği token'ı üretebilir.
    # Üretmek için:  python -c "import secrets; print(secrets.token_urlsafe(32))"
    jwt_secret: str = ""

    jwt_expire_minutes: int = 60

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_origins(cls, v: str | list[str]) -> list[str]:
        """CORS_ORIGINS "a,b,c" biçiminde tek satır gelir, listeye çevirir.

        mode="before" = doğrulamadan ÖNCE çalış, yani ham string'i gör.
        """
        if isinstance(v, str):
            return [o.strip() for o in v.split(",") if o.strip()]
        return v

    @property
    def auth_configured(self) -> bool:
        """Admin girişi kullanılabilir durumda mı?

        Eksik yapılandırmayla sessizce çalışmak tehlikeli: boş bir jwt_secret
        ile herkes geçerli token üretebilirdi. Login endpoint'i bunu kontrol
        eder ve yapılandırılmamışsa girişi tamamen reddeder.
        """
        return bool(self.admin_password_hash and self.jwt_secret)


@lru_cache
def get_settings() -> Settings:
    """Ayarları bir kez okuyup önbelleğe alır.

    lru_cache olmadan her çağrıda .env dosyası diskten tekrar okunurdu.
    Ayarlar uygulama ömrü boyunca değişmediği için bu güvenli.
    """
    return Settings()  # type: ignore[call-arg]


settings = get_settings()
