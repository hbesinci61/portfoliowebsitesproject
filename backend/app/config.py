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

    @field_validator("admin_password_hash", "jwt_secret", "admin_username", mode="after")
    @classmethod
    def _temizle(cls, v: str) -> str:
        """Kopyala-yapıştır kirini temizler.

        Panele değer yapıştırırken şunlar sık olur ve HEPSİ doğrulamayı
        sessizce bozar — değer "dolu" görünür, giriş "parola hatalı" der:
          - sonda görünmez satır sonu (\\n) ya da boşluk
          - değerin tırnak içine alınması ("...") — bazı araçlar ekler
          - başta boşluk

        Bunları rapor etmek yerine düzeltiyoruz: kullanıcının göremediği bir
        karakter yüzünden saatlerce parola denemesi kabul edilebilir değil.
        """
        v = v.strip()
        for tirnak in ('"', "'"):
            if len(v) >= 2 and v.startswith(tirnak) and v.endswith(tirnak):
                v = v[1:-1].strip()
        return v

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

        HASH'İN BİÇİMİ DE KONTROL EDİLİYOR — sadece "dolu mu" yetmez.

        Yaşanmış senaryo: değeri panele yapıştırırken `ADMIN_PASSWORD_HASH=`
        öneki de kopyalanıyor. Hash dolu görünüyor, giriş "kullanıcı adı veya
        parola hatalı" (401) diyor ve kullanıcı parolasını yanlış hatırladığını
        sanıp saatlerce deniyor. Oysa sorun parolada değil, yapılandırmada.

        Biçim bozuksa 503 döneriz: "bu bir yapılandırma sorunu, parolanı
        değiştirmekle çözülmez."
        """
        return not self.auth_config_problems

    @property
    def auth_config_problems(self) -> list[str]:
        """Yapılandırmadaki sorunların listesi. Boşsa her şey yolunda.

        UZUNLUK KONTROLÜ NEDEN VAR? Kırpılmış bir hash ("$argon2id$v=19$m=6"
        gibi) doğrulama sırasında istisna FIRLATMAZ — sessizce False döner ve
        "yanlış parola" ile birebir aynı görünür. Bu, bulunması en zor
        yapılandırma hatalarından biri: doğru parolayı yazsan da girmiyor.

        Argon2id hash'i bu kütüphanede sabit 97 karakter (parola uzunluğundan
        bağımsız). 80'i alt sınır aldık — sürüm değişiminde parametreler biraz
        oynayabilir, ama kırpılmış bir değer bunun çok altında kalır.
        """
        sorunlar: list[str] = []

        if not self.jwt_secret:
            sorunlar.append("JWT_SECRET tanimli degil")

        h = self.admin_password_hash
        if not h:
            sorunlar.append("ADMIN_PASSWORD_HASH tanimli degil")
        elif not h.startswith("$argon2"):
            sorunlar.append(
                "ADMIN_PASSWORD_HASH bir Argon2 hash'i degil ('$argon2' ile "
                "baslamali; yapistirilirken 'ADMIN_PASSWORD_HASH=' oneki de "
                "kopyalanmis olabilir)"
            )
        elif len(h) < 80:
            sorunlar.append(
                f"ADMIN_PASSWORD_HASH eksik gorunuyor ({len(h)} karakter, "
                "en az 80 bekleniyor) - kopyalarken kirpilmis olabilir"
            )
        elif not _hash_cozulebiliyor_mu(h):
            # Onek ve uzunluk kontrollerini GECEN ama yine de bozuk olan hash.
            # Bu en sinsi durum: deger gozle bakildiginda kusursuz gorunur.
            sorunlar.append(
                "ADMIN_PASSWORD_HASH cozulemiyor: onek ve uzunluk dogru ama "
                "kutuphane hash'i okuyamiyor - kopyalanirken bozulmus olabilir "
                "(satir sarmasinda karakter dusmesi, araya bosluk/satir sonu girmesi)"
            )

        return sorunlar


def _hash_cozulebiliyor_mu(h: str) -> bool:
    """Hash'i gerçekten okuyabiliyor muyuz?

    GEÇ IMPORT — bilinçli: `app.common.security` modül seviyesinde
    `app.config`'i import eder. Buradan da onu modül seviyesinde import
    etseydik dairesel import oluşur ve uygulama hiç açılmazdı. Fonksiyonun
    içine almak zinciri kırar: import ilk çağrıda yapılır, o an config
    zaten yüklenmiş durumdadır.
    """
    from app.common.security import hash_saglam_mi

    return hash_saglam_mi(h)


@lru_cache
def get_settings() -> Settings:
    """Ayarları bir kez okuyup önbelleğe alır.

    lru_cache olmadan her çağrıda .env dosyası diskten tekrar okunurdu.
    Ayarlar uygulama ömrü boyunca değişmediği için bu güvenli.
    """
    return Settings()  # type: ignore[call-arg]


settings = get_settings()
