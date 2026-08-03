"""Ayar okuma ve normalleştirme testleri."""

import pytest

from app.config import Settings

# GERÇEK bir Argon2id hash'i (97 karakter) — anlamsız bir test parolasından
# üretildi, hiçbir yerde kullanılmıyor.
#
# Neden uydurma bir metin değil? İlk yazımda "hash" ve kısaltılmış örnekler
# kullanmıştım; kod uzunluk kontrolü kazanınca testler kırıldı. Test verisi
# gerçeğe benzemiyorsa test, kodun gerçek girdilerle ne yapacağını göstermez.
GECERLI_HASH = "$argon2id$v=19$m=65536,t=3,p=4$YCyq1RkuiRm4cpER6HXY5g$HsE7JocVCqt9SkjCjhjVYEasDpDx0KdkMBxPsdjA9H4"


def _ayar(**kwargs) -> Settings:
    """Test için Settings üretir; .env'e bağımlı kalmadan."""
    varsayilan = {
        "database_url": "postgresql+psycopg://u:p@localhost/db",
        "cors_origins": "",
    }
    return Settings(**{**varsayilan, **kwargs})


class TestVeritabaniAdresi:
    """Barındırma sağlayıcıları adresi farklı öneklerle verir.

    Elle düzeltmeyi unutmak "ModuleNotFoundError: psycopg2" ile sonuçlanır —
    sorunu hiç anlatmayan bir hata. Bu yüzden normalleştirme test ediliyor.
    """

    @pytest.mark.parametrize(
        "gelen",
        [
            "postgresql://u:p@host/db",  # Neon, Vercel Storage, Supabase
            "postgres://u:p@host/db",  # eski sağlayıcılar
            "postgresql+psycopg2://u:p@host/db",  # yanlışlıkla psycopg2
            "postgresql+psycopg://u:p@host/db",  # zaten doğru
        ],
    )
    def test_psycopg3_surucusune_sabitlenir(self, gelen: str):
        sonuc = _ayar(database_url=gelen).database_url

        assert sonuc.startswith("postgresql+psycopg://")
        assert "psycopg2" not in sonuc

    def test_adresin_geri_kalani_bozulmaz(self):
        """Sorgu parametreleri korunmalı — sslmode kaybolursa Neon reddeder."""
        sonuc = _ayar(
            database_url="postgresql://kullanici:parola@ep-x-pooler.neon.tech/db?sslmode=require"
        ).database_url

        assert sonuc.endswith("@ep-x-pooler.neon.tech/db?sslmode=require")

    def test_sqlite_gibi_baska_surucuye_dokunulmaz(self):
        """Yalnızca postgres önekleri değiştirilir."""
        sonuc = _ayar(database_url="sqlite:///test.db").database_url

        assert sonuc == "sqlite:///test.db"


class TestCorsOrigins:
    def test_virgulle_ayrilmis_liste_parcalanir(self):
        ayar = _ayar(cors_origins="https://a.com, https://b.com")

        assert ayar.cors_origins == ["https://a.com", "https://b.com"]

    def test_bos_deger_bos_liste(self):
        assert _ayar(cors_origins="").cors_origins == []


class TestAuthYapilandirmasi:
    def test_eksik_yapilandirma_tespit_edilir(self):
        """Boş jwt_secret ile herkes geçerli token üretebilirdi."""
        assert _ayar(admin_password_hash="", jwt_secret="").auth_configured is False
        assert _ayar(admin_password_hash=GECERLI_HASH, jwt_secret="").auth_configured is False
        assert _ayar(admin_password_hash="", jwt_secret="gizli").auth_configured is False

    def test_tam_yapilandirma(self):
        assert _ayar(admin_password_hash=GECERLI_HASH, jwt_secret="gizli").auth_configured is True


class TestBozukHashTespiti:
    """Hash dolu ama bicimi bozuksa bu bir YAPILANDIRMA hatasidir.

    Bunu "yanlis parola" (401) saymak yoneticiyi yanlis yone iter:
    parolasini degistirerek cozmeye calisir ama sorun orada degildir.
    """

    def test_argon2_olmayan_deger_yapilandirilmamis_sayilir(self):
        assert _ayar(jwt_secret="s", admin_password_hash="duz-metin").auth_configured is False

    def test_onek_kopyalanmis_deger_yakalanir(self):
        """En sik hata: panele yapistirirken anahtar adi da kopyalanmis."""
        bozuk = "ADMIN_PASSWORD_HASH=" + GECERLI_HASH
        assert _ayar(jwt_secret="s", admin_password_hash=bozuk).auth_configured is False

    def test_gecerli_argon2_hash_kabul_edilir(self):
        assert _ayar(jwt_secret="s", admin_password_hash=GECERLI_HASH).auth_configured is True

    def test_kirpilmis_hash_yakalanir(self):
        """Kirpilmis hash dogrulamada ISTISNA FIRLATMAZ, sessizce False doner —
        yani "yanlis parola" ile birebir ayni gorunur. Uzunluk kontrolu bu
        bulunmasi zor hatayi ortaya cikarir."""
        kirpik = GECERLI_HASH[:40]
        ayar = _ayar(jwt_secret="s", admin_password_hash=kirpik)

        assert ayar.auth_configured is False
        assert any("eksik gorunuyor" in s for s in ayar.auth_config_problems)

    def test_sorun_listesi_saglamda_bos(self):
        assert _ayar(jwt_secret="s", admin_password_hash=GECERLI_HASH).auth_config_problems == []


class TestSessizceBozulmusHash:
    """Onek ve uzunluk DOGRU gorunen ama cozulemeyen hash.

    YASANMIS SENARYO: 97 karakterlik hash terminalde satir sonuna sariyor;
    fareyle secerken ortadan bir karakter dusuyor. Sonuc onek kontrolunu de
    uzunluk kontrolunu de gecer, ama dogrulama SESSIZCE False doner —
    "yanlis parola" (401) ile birebir ayni gorunur ve yonetici parolasini
    yanlis hatirladigini sanip saatlerce dener.

    Olculmus davranis (bkz. argon2-cffi):
      VerifyMismatchError -> hash SAGLAM, yalnizca parola tutmadi
      VerificationError   -> hash COZULEMEDI
    pwdlib bu ayrimi yutup ikisine de False dondugu icin kontrol burada.
    """

    # Ortadan bir karakter dusmus hali: uzunluk 96, onek saglam, '$' sayisi 5.
    ORTADAN_KARAKTER_DUSMUS = GECERLI_HASH[:40] + GECERLI_HASH[41:]

    def test_bozuk_hash_yapilandirilmamis_sayilir(self):
        ayar = _ayar(jwt_secret="s", admin_password_hash=self.ORTADAN_KARAKTER_DUSMUS)

        assert ayar.auth_configured is False

    def test_sorun_cozulemiyor_diye_bildirilir(self):
        """Mesaj yonetlciyi dogru yere baksin diye acik olmali."""
        ayar = _ayar(jwt_secret="s", admin_password_hash=self.ORTADAN_KARAKTER_DUSMUS)

        assert any("cozulemiyor" in s for s in ayar.auth_config_problems)

    def test_araya_bosluk_girmis_hash_yakalanir(self):
        bozuk = GECERLI_HASH[:50] + " " + GECERLI_HASH[50:]

        assert _ayar(jwt_secret="s", admin_password_hash=bozuk).auth_configured is False

    def test_saglam_hash_bu_kontrolden_gecer(self):
        """Kontrol fazla hassas olmamali: gecerli hash reddedilirse giris hic acilmaz."""
        assert _ayar(jwt_secret="s", admin_password_hash=GECERLI_HASH).auth_configured is True


class TestKopyalaYapistirKiri:
    """Gorunmez karakterler dogrulamayi SESSIZCE bozar.

    Deger dolu gorunur, giris "parola hatali" der ve kullanici parolasini
    yanlis hatirladigini sanir. Kullanicinin goremedigi bir karakter yuzunden
    saatlerce ugrasmasi kabul edilebilir degil — temizliyoruz.
    """

    @pytest.mark.parametrize(
        "kirli",
        [
            GECERLI_HASH + "\n",
            GECERLI_HASH + " ",
            " " + GECERLI_HASH,
            '"' + GECERLI_HASH + '"',
            "'" + GECERLI_HASH + "'",
            "  " + GECERLI_HASH + "\r\n",
        ],
    )
    def test_hash_temizlenir(self, kirli: str):
        assert _ayar(admin_password_hash=kirli).admin_password_hash == GECERLI_HASH

    def test_kullanici_adi_da_temizlenir(self):
        assert _ayar(admin_username=" admin\n").admin_username == "admin"

    def test_jwt_secret_de_temizlenir(self):
        assert _ayar(jwt_secret='"gizli"').jwt_secret == "gizli"
