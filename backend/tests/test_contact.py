"""İletişim formu testleri."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common import rate_limit
from app.contact.models import ContactMessage, MessageStatus

GECERLI = {
    "name": "Ahmet Yilmaz",
    "email": "ahmet@ornek.com",
    "businessName": "Otel Deniz",
    "message": "Merhaba, otelim icin site yaptirmak istiyorum.",
    "lang": "tr",
}


@pytest.fixture(autouse=True)
def _sayaci_sifirla():
    """Her testten önce rate limit sayacını temizler.

    autouse=True = bu dosyadaki HER test otomatik kullanır, parametre
    olarak yazmaya gerek yok. Olmasaydı testler birbirini 429'a düşürürdü.
    """
    rate_limit.reset()
    yield
    rate_limit.reset()


class TestSubmit:
    def test_gecerli_mesaj_201_doner_ve_kaydedilir(self, client: TestClient, db: Session):
        cevap = client.post("/api/v1/contact-messages", json=GECERLI)

        assert cevap.status_code == 201
        kayit = db.execute(select(ContactMessage)).scalars().one()
        assert kayit.email == "ahmet@ornek.com"
        assert kayit.business_name == "Otel Deniz"

    def test_yanit_govdesi_bos(self, client: TestClient):
        """Mesaj içeriğini geri yansıtmıyoruz — gereksiz veri sızıntısı olurdu."""
        cevap = client.post("/api/v1/contact-messages", json=GECERLI)

        assert cevap.content == b""

    def test_yeni_mesaj_NEW_durumuyla_baslar(self, client: TestClient, db: Session):
        client.post("/api/v1/contact-messages", json=GECERLI)

        kayit = db.execute(select(ContactMessage)).scalars().one()
        assert kayit.status == MessageStatus.NEW

    def test_bosluklar_temizlenir_ve_eposta_kucuk_harfe_cevrilir(
        self, client: TestClient, db: Session
    ):
        client.post(
            "/api/v1/contact-messages",
            json={**GECERLI, "name": "  Ahmet  ", "email": "  AHMET@Ornek.COM  "},
        )

        kayit = db.execute(select(ContactMessage)).scalars().one()
        assert kayit.name == "Ahmet"
        assert kayit.email == "ahmet@ornek.com"

    def test_isletme_adi_opsiyoneldir(self, client: TestClient, db: Session):
        gonderi = {k: v for k, v in GECERLI.items() if k != "businessName"}

        cevap = client.post("/api/v1/contact-messages", json=gonderi)

        assert cevap.status_code == 201
        kayit = db.execute(select(ContactMessage)).scalars().one()
        assert kayit.business_name is None

    def test_lang_verilmezse_tr_olur(self, client: TestClient, db: Session):
        gonderi = {k: v for k, v in GECERLI.items() if k != "lang"}

        client.post("/api/v1/contact-messages", json=gonderi)

        kayit = db.execute(select(ContactMessage)).scalars().one()
        assert kayit.lang == "tr"


class TestDogrulama:
    """Her doğrulama kuralı en az bir negatif senaryoyla test edilir."""

    @pytest.mark.parametrize(
        ("alan", "deger"),
        [
            ("email", "eposta-degil"),
            ("email", ""),
            ("name", ""),
            ("message", ""),
            ("lang", "de"),
        ],
    )
    def test_gecersiz_alan_422_doner(self, client: TestClient, alan: str, deger: str):
        cevap = client.post("/api/v1/contact-messages", json={**GECERLI, alan: deger})

        assert cevap.status_code == 422

    def test_eksik_zorunlu_alan_422_doner(self, client: TestClient):
        cevap = client.post("/api/v1/contact-messages", json={"name": "Ahmet"})

        assert cevap.status_code == 422

    def test_cok_uzun_mesaj_422_doner(self, client: TestClient):
        cevap = client.post("/api/v1/contact-messages", json={**GECERLI, "message": "a" * 5001})

        assert cevap.status_code == 422

    def test_gecersiz_istek_veritabanina_yazilmaz(self, client: TestClient, db: Session):
        client.post("/api/v1/contact-messages", json={**GECERLI, "email": "bozuk"})

        assert db.execute(select(ContactMessage)).scalars().all() == []


class TestRateLimit:
    def test_limit_asilinca_429_doner(self, client: TestClient):
        for _ in range(5):
            assert client.post("/api/v1/contact-messages", json=GECERLI).status_code == 201

        altinci = client.post("/api/v1/contact-messages", json=GECERLI)

        assert altinci.status_code == 429
        assert altinci.headers["Retry-After"] == "60"
