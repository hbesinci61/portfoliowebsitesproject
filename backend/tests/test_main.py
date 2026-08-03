"""Uygulama kurulumu testleri."""

from fastapi.testclient import TestClient


class TestSaglikUcu:
    def test_health_veritabanina_dokunmadan_cevap_verir(self, client: TestClient):
        """DB yavasladiginda bu uc da yavaslarsa izleme sistemi uygulamayi
        olu sanip gereksiz yere yeniden baslatir."""
        cevap = client.get("/health")

        assert cevap.status_code == 200
        assert cevap.json() == {"status": "ok"}


class TestOtomatikDokuman:
    """`/docs` ve `/openapi.json` prod'da kapali olmali.

    Bu bir guvenlik SINIRI degil - uclar zaten korumali. Amac saldirgana tum
    uclari, govde semalarini ve alan adlarini listeleyen hazir bir harita
    vermemek. Gelistirirken acik kalir.
    """

    def test_prod_kapatir(self):
        from app.main import dokuman_adresleri

        assert dokuman_adresleri(debug=False) == {
            "docs_url": None,
            "redoc_url": None,
            "openapi_url": None,
        }

    def test_gelistirmede_acik_kalir(self):
        from app.main import dokuman_adresleri

        assert dokuman_adresleri(debug=True)["docs_url"] == "/docs"
        assert dokuman_adresleri(debug=True)["openapi_url"] == "/openapi.json"
