"""Work listeleme testleri.

Her test TEK bir davranış doğrular ve Arrange-Act-Assert düzenini korur.
"""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.works import service
from app.works.enums import Sector, WorkTag
from app.works.models import Work


def _work(**overrides) -> Work:
    """Test verisi üreteci — sadece ilgilendiğin alanı override edersin.

    Neden yardımcı fonksiyon? Her testte 8 alan yazmak, testin ASIL konusunu
    gürültü içinde kaybettirir.
    """
    defaults = {
        "sector": Sector.OTELLER,
        "title": "Test Otel",
        "url": "https://ornek.com",
        "published": True,
        "display_order": 0,
    }
    return Work(**{**defaults, **overrides})


class TestListPublic:
    """service.list_public() — public listeleme iş kuralları."""

    def test_yayinlanmamis_is_listede_gorunmez(self, db: Session):
        db.add(_work(title="Yayinda", published=True))
        db.add(_work(title="Taslak", published=False))
        db.flush()

        sonuc = service.list_public(db, Sector.OTELLER)

        assert [w.title for w in sonuc] == ["Yayinda"]

    def test_baska_sektorun_isi_listede_gorunmez(self, db: Session):
        db.add(_work(title="Otel isi", sector=Sector.OTELLER))
        db.add(_work(title="Kafe isi", sector=Sector.KAFE_RESTORAN))
        db.flush()

        sonuc = service.list_public(db, Sector.OTELLER)

        assert [w.title for w in sonuc] == ["Otel isi"]

    def test_display_order_siralamasi_uygulanir(self, db: Session):
        db.add(_work(title="Ucuncu", display_order=30))
        db.add(_work(title="Birinci", display_order=10))
        db.add(_work(title="Ikinci", display_order=20))
        db.flush()

        sonuc = service.list_public(db, Sector.OTELLER)

        assert [w.title for w in sonuc] == ["Birinci", "Ikinci", "Ucuncu"]

    def test_is_yoksa_bos_liste_doner(self, db: Session):
        sonuc = service.list_public(db, Sector.WELLNESS)

        assert sonuc == []


class TestListAll:
    """service.list_all() — admin listeleme."""

    def test_taslaklar_dahil_edilir(self, db: Session):
        db.add(_work(title="Yayinda", published=True))
        db.add(_work(title="Taslak", published=False))
        db.flush()

        sonuc = service.list_all(db, Sector.OTELLER)

        assert len(sonuc) == 2


class TestWorksEndpoint:
    """GET /api/v1/works — HTTP katmanı."""

    def test_yayinlanmis_isleri_doner(self, client: TestClient, db: Session):
        db.add(_work(title="Villa Ayana", tag=WorkTag.REZERVASYON, year=2026))
        db.flush()

        cevap = client.get("/api/v1/works", params={"sector": "OTELLER"})

        assert cevap.status_code == 200
        assert len(cevap.json()) == 1

    def test_json_camelcase_alan_adi_kullanir(self, client: TestClient, db: Session):
        """Frontend types/work.ts `coverUrl` bekliyor, `cover_url` değil."""
        db.add(_work(cover_url="/work/otel-01.webp"))
        db.flush()

        kayit = client.get("/api/v1/works", params={"sector": "OTELLER"}).json()[0]

        assert kayit["coverUrl"] == "/work/otel-01.webp"
        assert "cover_url" not in kayit

    def test_gecersiz_sektor_422_doner(self, client: TestClient):
        cevap = client.get("/api/v1/works", params={"sector": "BOYLE_BIR_SEY_YOK"})

        assert cevap.status_code == 422

    def test_sector_parametresi_zorunludur(self, client: TestClient):
        cevap = client.get("/api/v1/works")

        assert cevap.status_code == 422
