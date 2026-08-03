"""RFC 9457 hata biçimi testleri.

Kural dosyası (.claude/rules/03-rest-api.md) tüm hataların bu biçimde
dönmesini şart koşuyor. Bu testler kuralın gerçekten uygulandığını doğrular —
bir süre kural ile kod çelişkili kalmıştı.
"""

import pytest
from fastapi.testclient import TestClient

ZORUNLU_ALANLAR = {"type", "title", "status", "detail", "instance"}


class TestBicim:
    @pytest.mark.parametrize(
        ("yol", "beklenen_kod"),
        [
            ("/api/v1/works?sector=GECERSIZ", 422),  # dogrulama
            ("/api/v1/works", 422),  # eksik parametre
            ("/api/v1/admin/works?sector=OTELLER", 401),  # kimlik yok
            ("/boyle-bir-yol-yok", 404),  # rota yok
        ],
    )
    def test_hata_yanitlari_rfc9457_alanlarini_tasir(
        self, client: TestClient, yol: str, beklenen_kod: int
    ):
        cevap = client.get(yol)

        assert cevap.status_code == beklenen_kod
        assert set(cevap.json().keys()) >= ZORUNLU_ALANLAR

    def test_icerik_tipi_problem_json(self, client: TestClient):
        """`application/problem+json` standardın parçası: istemci gövdeyi
        okumadan bunun bir hata açıklaması olduğunu anlar."""
        cevap = client.get("/api/v1/works?sector=GECERSIZ")

        assert cevap.headers["content-type"].startswith("application/problem+json")

    def test_status_alani_http_koduyla_ayni(self, client: TestClient):
        cevap = client.get("/api/v1/admin/works?sector=OTELLER")

        assert cevap.json()["status"] == cevap.status_code == 401

    def test_instance_istek_yolunu_gosterir(self, client: TestClient):
        cevap = client.get("/api/v1/admin/works?sector=OTELLER")

        assert cevap.json()["instance"] == "/api/v1/admin/works"


class TestDogrulamaHatasi:
    def test_detail_METIN_olmali_liste_degil(self, client: TestClient):
        """FastAPI varsayilani burada bir LISTE doner; istemci onu ekrana
        basmaya kalkinca "[object Object]" gorur."""
        cevap = client.post("/api/v1/contact-messages", json={"name": "Ali"})

        assert cevap.status_code == 422
        assert isinstance(cevap.json()["detail"], str)

    def test_detail_hangi_alanin_hatali_oldugunu_soyler(self, client: TestClient):
        cevap = client.post(
            "/api/v1/contact-messages",
            json={"name": "Ali", "email": "gecersiz", "message": "merhaba"},
        )

        assert "email" in cevap.json()["detail"]

    def test_ham_hata_listesi_errors_alaninda_korunur(self, client: TestClient):
        """RFC 9457 ek alanlara izin verir; ham liste hata ayiklarken ise yarar."""
        cevap = client.post("/api/v1/contact-messages", json={"name": "Ali"})

        assert isinstance(cevap.json()["errors"], list)


class TestBasliklarKorunuyor:
    def test_401_www_authenticate_basligini_kaybetmez(self, client: TestClient):
        """Bu baslik kaybolursa istemci nasil kimlik dogrulayacagini bilemez."""
        cevap = client.get("/api/v1/admin/works?sector=OTELLER")

        assert cevap.headers.get("WWW-Authenticate") == "Bearer"

    def test_429_retry_after_basligini_kaybetmez(self, client: TestClient):
        gecerli = {
            "name": "Bot",
            "email": "bot@ornek.com",
            "message": "spam denemesi",
        }
        for _ in range(5):
            client.post("/api/v1/contact-messages", json=gecerli)

        cevap = client.post("/api/v1/contact-messages", json=gecerli)

        assert cevap.status_code == 429
        assert cevap.headers["Retry-After"] == "60"


class TestStandartDisiStatusKodu:
    """`HTTPStatus(599)` ValueError firlatir.

    Handler icinde yakalanmadigi icin, standart disi bir kod ureten herhangi
    bir bilesen (ucuncu taraf middleware, vekil) yanitin sessizce 500'e
    donusmesine yol acardi - ustelik ASIL hatayi gizleyerek. Hata biciminin
    gorevi hatayi anlasilir kilmak; kendisi yeni bir hata uretmemeli.
    """

    def test_bilinmeyen_kod_coke_yol_acmaz(self):
        from app.common.problem import status_basligi

        assert status_basligi(599) == "Error"

    def test_bilinen_kod_standart_adini_verir(self):
        from app.common.problem import status_basligi

        assert status_basligi(404) == "Not Found"


class TestGuvenlik:
    def test_hata_govdesi_sql_ya_da_traceback_sizdirmaz(self, client: TestClient):
        cevap = client.get("/api/v1/works?sector=GECERSIZ")
        govde = cevap.text.lower()

        for sizinti in ("traceback", "select ", "sqlalchemy", 'file "/'):
            assert sizinti not in govde
