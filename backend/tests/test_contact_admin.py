"""İletişim mesajı yönetim endpoint'leri testleri."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.contact.models import ContactMessage, MessageStatus


def _mesaj(**overrides) -> ContactMessage:
    defaults = {
        "name": "Ahmet",
        "email": "ahmet@ornek.com",
        "message": "Merhaba",
        "lang": "tr",
    }
    return ContactMessage(**{**defaults, **overrides})


class TestList:
    def test_mesajlar_listelenir(self, client: TestClient, db: Session, admin_headers: dict):
        db.add(_mesaj(name="Ahmet"))
        db.add(_mesaj(name="Mehmet"))
        db.flush()

        cevap = client.get("/api/v1/admin/contact-messages", headers=admin_headers)

        assert cevap.status_code == 200
        assert len(cevap.json()) == 2

    def test_duruma_gore_suzulur(self, client: TestClient, db: Session, admin_headers: dict):
        db.add(_mesaj(name="Yeni", status=MessageStatus.NEW))
        db.add(_mesaj(name="Okunmus", status=MessageStatus.READ))
        db.flush()

        cevap = client.get("/api/v1/admin/contact-messages?status=NEW", headers=admin_headers)

        assert [m["name"] for m in cevap.json()] == ["Yeni"]

    def test_size_ust_siniri_zorlanir(self, client: TestClient, admin_headers: dict):
        """size=1000000 tüm tabloyu belleğe çekerdi."""
        cevap = client.get("/api/v1/admin/contact-messages?size=1000000", headers=admin_headers)

        assert cevap.status_code == 422

    def test_yanit_camelcase_kullanir(self, client: TestClient, db: Session, admin_headers: dict):
        db.add(_mesaj(business_name="Otel Deniz"))
        db.flush()

        kayit = client.get("/api/v1/admin/contact-messages", headers=admin_headers).json()[0]

        assert kayit["businessName"] == "Otel Deniz"
        assert kayit["createdAt"]


class TestStatusUpdate:
    def test_durum_guncellenir(self, client: TestClient, db: Session, admin_headers: dict):
        mesaj = _mesaj()
        db.add(mesaj)
        db.flush()

        cevap = client.patch(
            f"/api/v1/admin/contact-messages/{mesaj.id}/status",
            json={"status": "READ"},
            headers=admin_headers,
        )

        assert cevap.status_code == 200
        assert cevap.json()["status"] == "READ"

    def test_gecersiz_durum_422_doner(self, client: TestClient, db: Session, admin_headers: dict):
        mesaj = _mesaj()
        db.add(mesaj)
        db.flush()

        cevap = client.patch(
            f"/api/v1/admin/contact-messages/{mesaj.id}/status",
            json={"status": "BOYLE_BIR_DURUM_YOK"},
            headers=admin_headers,
        )

        assert cevap.status_code == 422

    def test_olmayan_mesaj_404_doner(self, client: TestClient, admin_headers: dict):
        cevap = client.patch(
            "/api/v1/admin/contact-messages/99999/status",
            json={"status": "READ"},
            headers=admin_headers,
        )

        assert cevap.status_code == 404
