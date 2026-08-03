"""Ayar okuma ve normalleştirme testleri."""

import pytest

from app.config import Settings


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
        assert _ayar(admin_password_hash="hash", jwt_secret="").auth_configured is False
        assert _ayar(admin_password_hash="", jwt_secret="gizli").auth_configured is False

    def test_tam_yapilandirma(self):
        assert _ayar(admin_password_hash="hash", jwt_secret="gizli").auth_configured is True
