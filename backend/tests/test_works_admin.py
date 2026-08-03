"""Work yönetim endpoint'leri testleri."""

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.works.enums import Sector
from app.works.models import Work

YENI_IS = {
    "sector": "OTELLER",
    "title": "Villa Ayana",
    "url": "https://villaayana.com",
    "coverUrl": "/work/oteller-01.webp",
    "tag": "REZERVASYON",
    "year": 2026,
    "displayOrder": 10,
}


class TestCreate:
    def test_yeni_is_olusturulur(self, client: TestClient, db: Session, admin_headers: dict):
        cevap = client.post("/api/v1/admin/works", json=YENI_IS, headers=admin_headers)

        assert cevap.status_code == 201
        assert db.execute(select(Work)).scalars().one().title == "Villa Ayana"

    def test_varsayilan_olarak_taslak_girer(self, client: TestClient, admin_headers: dict):
        """published belirtilmezse False olmalı — yarım kayıt siteye düşmesin."""
        cevap = client.post("/api/v1/admin/works", json=YENI_IS, headers=admin_headers)

        assert cevap.json()["published"] is False

    def test_location_basligi_doner(self, client: TestClient, admin_headers: dict):
        cevap = client.post("/api/v1/admin/works", json=YENI_IS, headers=admin_headers)

        yeni_id = cevap.json()["id"]
        assert cevap.headers["Location"] == f"/api/v1/admin/works/{yeni_id}"

    def test_semasiz_url_reddedilir(self, client: TestClient, admin_headers: dict):
        """'villaayana.com' tarayıcıda göreli yol sayılır, kart yanlış yere gider."""
        cevap = client.post(
            "/api/v1/admin/works",
            json={**YENI_IS, "url": "villaayana.com"},
            headers=admin_headers,
        )

        assert cevap.status_code == 422

    def test_gecersiz_yil_reddedilir(self, client: TestClient, admin_headers: dict):
        cevap = client.post(
            "/api/v1/admin/works", json={**YENI_IS, "year": 190}, headers=admin_headers
        )

        assert cevap.status_code == 422


class TestList:
    def test_taslaklar_admin_listesinde_gorunur(
        self, client: TestClient, db: Session, admin_headers: dict
    ):
        db.add(Work(sector=Sector.OTELLER, title="Taslak", url="https://a.com"))
        db.add(
            Work(
                sector=Sector.OTELLER,
                title="Yayinda",
                url="https://b.com",
                published=True,
            )
        )
        db.flush()

        cevap = client.get("/api/v1/admin/works?sector=OTELLER", headers=admin_headers)

        assert {w["title"] for w in cevap.json()} == {"Taslak", "Yayinda"}

    def test_public_liste_ayni_veriden_taslagi_gizler(self, client: TestClient, db: Session):
        """Aynı veri, iki farklı görünüm — yetkiye göre."""
        db.add(Work(sector=Sector.OTELLER, title="Taslak", url="https://a.com"))
        db.flush()

        cevap = client.get("/api/v1/works?sector=OTELLER")

        assert cevap.json() == []


class TestUpdate:
    def test_is_guncellenir(self, client: TestClient, db: Session, admin_headers: dict):
        work = Work(sector=Sector.OTELLER, title="Eski", url="https://a.com")
        db.add(work)
        db.flush()

        cevap = client.put(
            f"/api/v1/admin/works/{work.id}",
            json={**YENI_IS, "title": "Yeni Ad", "published": True},
            headers=admin_headers,
        )

        assert cevap.status_code == 200
        assert cevap.json()["title"] == "Yeni Ad"
        assert cevap.json()["published"] is True

    def test_olmayan_is_404_doner(self, client: TestClient, admin_headers: dict):
        cevap = client.put("/api/v1/admin/works/99999", json=YENI_IS, headers=admin_headers)

        assert cevap.status_code == 404


class TestAyniUrlCakismasi:
    """Ayni adres ikinci kez eklenemez.

    Kural dosyasi (03-rest-api.md) bunu 409 olarak tanimliyor. `ConflictError`
    ve handler'i vardi ama HICBIR YERDE firlatilmiyordu - kural yaziliydi,
    kod uygulamiyordu. Sonuc: ayni is iki kez girilince sektor sayfasinda
    ayni kart iki kez cikiyordu ve hangisinin silinecegi belirsizdi.
    """

    def test_ayni_url_ikinci_kez_409_doner(self, client: TestClient, admin_headers: dict):
        client.post("/api/v1/admin/works", json=YENI_IS, headers=admin_headers)

        cevap = client.post("/api/v1/admin/works", json=YENI_IS, headers=admin_headers)

        assert cevap.status_code == 409

    def test_farkli_url_kabul_edilir(self, client: TestClient, admin_headers: dict):
        client.post("/api/v1/admin/works", json=YENI_IS, headers=admin_headers)

        cevap = client.post(
            "/api/v1/admin/works",
            json={**YENI_IS, "url": "https://baska-site.com"},
            headers=admin_headers,
        )

        assert cevap.status_code == 201

    def test_guncellemede_baska_kaydin_urlsi_409_doner(
        self, client: TestClient, db: Session, admin_headers: dict
    ):
        digeri = Work(sector=Sector.OTELLER, title="Digeri", url="https://dolu-adres.com/")
        hedef = Work(sector=Sector.OTELLER, title="Hedef", url="https://bos-adres.com/")
        db.add_all([digeri, hedef])
        db.flush()

        cevap = client.put(
            f"/api/v1/admin/works/{hedef.id}",
            json={**YENI_IS, "url": "https://dolu-adres.com"},
            headers=admin_headers,
        )

        assert cevap.status_code == 409

    def test_kaydi_kendi_urlsiyle_guncellemek_serbesttir(
        self, client: TestClient, db: Session, admin_headers: dict
    ):
        """Yalnizca BASLIGI degistirirken url ayni kalir - kayit kendisiyle carpismamali.

        Bu kontrol atlanirsa hicbir isin basligi duzeltilemez hale gelir.
        """
        work = Work(sector=Sector.OTELLER, title="Eski Ad", url="https://villaayana.com/")
        db.add(work)
        db.flush()

        cevap = client.put(
            f"/api/v1/admin/works/{work.id}",
            json={**YENI_IS, "title": "Yeni Ad"},
            headers=admin_headers,
        )

        assert cevap.status_code == 200
        assert cevap.json()["title"] == "Yeni Ad"


class TestDelete:
    def test_is_silinir(self, client: TestClient, db: Session, admin_headers: dict):
        work = Work(sector=Sector.OTELLER, title="Silinecek", url="https://a.com")
        db.add(work)
        db.flush()

        cevap = client.delete(f"/api/v1/admin/works/{work.id}", headers=admin_headers)

        assert cevap.status_code == 204
        assert db.execute(select(Work)).scalars().all() == []

    def test_olmayan_is_404_doner(self, client: TestClient, admin_headers: dict):
        cevap = client.delete("/api/v1/admin/works/99999", headers=admin_headers)

        assert cevap.status_code == 404
