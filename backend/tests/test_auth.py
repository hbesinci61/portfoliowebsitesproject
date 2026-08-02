"""Kimlik doğrulama testleri.

Güvenlik kodunda test, "çalışıyor mu"dan çok "yanlış girişi gerçekten
reddediyor mu" sorusuna cevap verir. Bu yüzden negatif senaryolar ağırlıkta.
"""

from typing import ClassVar

import pytest
from fastapi.testclient import TestClient

from app.common.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from tests.conftest import TEST_PAROLA as PAROLA


class TestParolaHash:
    def test_hash_parolanin_kendisini_icermez(self):
        h = hash_password(PAROLA)

        assert PAROLA not in h

    def test_ayni_parola_her_seferinde_farkli_hash_uretir(self):
        """Argon2 rastgele 'salt' ekler.

        Aynı parolaya sahip iki kullanıcının hash'i farklı olur; böylece
        saldırgan önceden hesaplanmış tablolarla (rainbow table) eşleşme yapamaz.
        """
        assert hash_password(PAROLA) != hash_password(PAROLA)

    def test_dogru_parola_dogrulanir(self):
        assert verify_password(PAROLA, hash_password(PAROLA))

    def test_yanlis_parola_reddedilir(self):
        assert not verify_password("yanlis", hash_password(PAROLA))

    def test_bozuk_hash_cokmeden_reddedilir(self):
        assert not verify_password(PAROLA, "bu-bir-hash-degil")


class TestToken:
    def test_uretilen_token_cozulebilir(self):
        payload = decode_access_token(create_access_token("admin"))

        assert payload is not None
        assert payload["sub"] == "admin"

    def test_kurcalanmis_token_reddedilir(self):
        token = create_access_token("admin")
        bozuk = token[:-3] + ("aaa" if not token.endswith("aaa") else "bbb")

        assert decode_access_token(bozuk) is None

    def test_anlamsiz_metin_reddedilir(self):
        assert decode_access_token("token-degil") is None

    def test_suresi_dolmus_token_reddedilir(self, monkeypatch):
        from app.config import settings

        # Süreyi negatif yaparak "geçmişte sona ermiş" token üretiyoruz.
        monkeypatch.setattr(settings, "jwt_expire_minutes", -1)
        token = create_access_token("admin")

        assert decode_access_token(token) is None


class TestLogin:
    def test_dogru_bilgilerle_token_alinir(self, client: TestClient):
        cevap = client.post("/api/v1/auth/login", json={"username": "admin", "password": PAROLA})

        assert cevap.status_code == 200
        assert cevap.json()["token_type"] == "bearer"
        assert cevap.json()["access_token"]

    @pytest.mark.parametrize(
        ("kullanici", "parola"),
        [
            ("admin", "yanlis-parola"),
            ("yanlis-kullanici", PAROLA),
            ("yanlis-kullanici", "yanlis-parola"),
        ],
    )
    def test_hatali_bilgiler_401_doner(self, client: TestClient, kullanici: str, parola: str):
        cevap = client.post("/api/v1/auth/login", json={"username": kullanici, "password": parola})

        assert cevap.status_code == 401

    def test_hata_mesaji_hangisinin_yanlis_oldugunu_soylemez(self, client: TestClient):
        """Söyleseydik saldırgan önce geçerli kullanıcı adlarını tespit ederdi."""
        yanlis_kullanici = client.post(
            "/api/v1/auth/login", json={"username": "yok", "password": PAROLA}
        ).json()["detail"]
        yanlis_parola = client.post(
            "/api/v1/auth/login", json={"username": "admin", "password": "yok"}
        ).json()["detail"]

        assert yanlis_kullanici == yanlis_parola


class TestMe:
    """GET /api/v1/auth/me — token doğrulama ucu."""

    def test_gecerli_token_kullanici_adini_doner(self, client: TestClient, admin_headers: dict):
        cevap = client.get("/api/v1/auth/me", headers=admin_headers)

        assert cevap.status_code == 200
        assert cevap.json()["username"] == "admin"

    def test_tokensiz_401_doner(self, client: TestClient):
        cevap = client.get("/api/v1/auth/me")

        assert cevap.status_code == 401

    def test_gecersiz_token_401_doner(self, client: TestClient):
        cevap = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer sahte"})

        assert cevap.status_code == 401


class TestKorumaliUclar:
    """Admin uçlarının gerçekten kapalı olduğunun kanıtı."""

    KORUMALI: ClassVar[list[tuple[str, str]]] = [
        ("get", "/api/v1/admin/works?sector=OTELLER"),
        ("post", "/api/v1/admin/works"),
        ("put", "/api/v1/admin/works/1"),
        ("delete", "/api/v1/admin/works/1"),
        ("get", "/api/v1/admin/contact-messages"),
        ("patch", "/api/v1/admin/contact-messages/1/status"),
    ]

    @staticmethod
    def _istek(client: TestClient, metot: str, yol: str, **kwargs):
        """GET ve DELETE gövde kabul etmez; json= sadece yazma metotlarına gider."""
        if metot in ("post", "put", "patch"):
            kwargs["json"] = {}
        return getattr(client, metot)(yol, **kwargs)

    @pytest.mark.parametrize(("metot", "yol"), KORUMALI)
    def test_tokensiz_istek_401_doner(self, client: TestClient, metot: str, yol: str):
        cevap = self._istek(client, metot, yol)

        assert cevap.status_code == 401

    @pytest.mark.parametrize(("metot", "yol"), KORUMALI)
    def test_gecersiz_token_401_doner(self, client: TestClient, metot: str, yol: str):
        cevap = self._istek(client, metot, yol, headers={"Authorization": "Bearer sahte-token"})

        assert cevap.status_code == 401
