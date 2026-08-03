"""Kimlik doğrulama testleri.

Güvenlik kodunda test, "çalışıyor mu"dan çok "yanlış girişi gerçekten
reddediyor mu" sorusuna cevap verir. Bu yüzden negatif senaryolar ağırlıkta.
"""

from typing import ClassVar

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common import login_guard
from app.common.models import LoginAttempt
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


class TestGirisDenemeSiniri:
    """Kaba kuvvete karsi: ayni kaynaktan art arda basarisiz giris engellenir.

    Iletisim formu sinirliydi ama GIRIS ucu sinirsizdi - oysa saldirganin asil
    hedefi burasi. Argon2'nin yavasligi (~100ms) tek basina yeterli degil;
    paralel istekle asilir.
    """

    YANLIS: ClassVar[dict[str, str]] = {"username": "admin", "password": "yanlis-parola"}

    @staticmethod
    def _limiti_doldur(client: TestClient) -> None:
        for _ in range(login_guard.LIMIT):
            client.post("/api/v1/auth/login", json=TestGirisDenemeSiniri.YANLIS)

    def test_limit_asilinca_429_doner(self, client: TestClient):
        self._limiti_doldur(client)

        cevap = client.post("/api/v1/auth/login", json=self.YANLIS)

        assert cevap.status_code == 429

    def test_limit_altinda_hala_401_doner(self, client: TestClient):
        """Sinir, yanlis parolanin cevabini degistirmemeli - sadece sayiyi sinirlar."""
        cevap = client.post("/api/v1/auth/login", json=self.YANLIS)

        assert cevap.status_code == 401

    def test_limit_asilinca_DOGRU_parola_da_beklemeli(self, client: TestClient):
        """Aksi halde sinir hicbir ise yaramazdi: saldirgan denemeye devam ederdi."""
        self._limiti_doldur(client)

        cevap = client.post("/api/v1/auth/login", json={"username": "admin", "password": PAROLA})

        assert cevap.status_code == 429

    def test_basarili_girisler_sayaci_doldurmaz(self, client: TestClient):
        """Yalnizca BASARISIZ denemeler sayilir.

        Basarililari da saysaydik yoneticiyi kendi paneline girdigi icin
        kilitlemis olurduk.
        """
        dogru = {"username": "admin", "password": PAROLA}
        for _ in range(login_guard.LIMIT + 2):
            cevap = client.post("/api/v1/auth/login", json=dogru)

        assert cevap.status_code == 200

    def test_retry_after_basligi_ne_kadar_bekleyecegini_soyler(self, client: TestClient):
        self._limiti_doldur(client)

        cevap = client.post("/api/v1/auth/login", json=self.YANLIS)

        assert cevap.headers["Retry-After"] == str(login_guard.WINDOW_SECONDS)

    def test_basarisiz_deneme_veritabanina_yazilir(self, client: TestClient, db: Session):
        """Sayac BELLEKTE tutulamaz: serverless'ta her cagri ayri surecte
        calisabilir ve bellekteki sayac her seferinde sifirlanir."""
        client.post("/api/v1/auth/login", json=self.YANLIS)

        assert db.execute(select(LoginAttempt)).scalars().all() != []

    def test_ham_ip_saklanmaz(self, client: TestClient, db: Session):
        """Taniyabilmek yeterli, bilmek gerekmiyor - gereksiz kisisel veri tutmuyoruz."""
        client.post("/api/v1/auth/login", json=self.YANLIS)

        kayit = db.execute(select(LoginAttempt)).scalars().first()
        assert kayit is not None
        assert kayit.ip_hash != "testclient"
        assert len(kayit.ip_hash or "") == 64  # SHA-256 onaltilik gosterimi


class TestBozukHashileGiris:
    """Bozuk hash 401 DEGIL 503 dondurmeli.

    401 "parolan yanlis" demektir ve yoneticiyi parolasini degistirmeye iter.
    Bozuk hash ise bir YAPILANDIRMA hatasidir; parola degistirmek cozmez.
    Bu ayrim yapilmadigi icin bu projede bir oturum boyunca yanlis yerde
    arandi — testi o yuzden var.
    """

    @staticmethod
    def _bozuk_hash() -> str:
        """Gercek bir hash'ten ortadan bir karakter dusur.

        Sonuc onek kontrolunu de uzunluk kontrolunu de gecer; yani eski kod
        bunu "gecerli yapilandirma" sayip 401 donerdi.
        """
        saglam = hash_password("bu-parola-hicbir-yerde-kullanilmiyor")
        return saglam[:40] + saglam[41:]

    def test_bozuk_hash_503_doner(self, client: TestClient, monkeypatch):
        from app.config import settings

        monkeypatch.setattr(settings, "admin_password_hash", self._bozuk_hash())

        cevap = client.post("/api/v1/auth/login", json={"username": "admin", "password": PAROLA})

        assert cevap.status_code == 503

    def test_mesaj_sorunun_yapilandirmada_oldugunu_soyler(self, client: TestClient, monkeypatch):
        from app.config import settings

        monkeypatch.setattr(settings, "admin_password_hash", self._bozuk_hash())

        cevap = client.post("/api/v1/auth/login", json={"username": "admin", "password": PAROLA})

        assert "cozulemiyor" in cevap.json()["detail"]

    def test_saglam_hash_ile_giris_calismaya_devam_eder(self, client: TestClient):
        """Kontrol fazla hassas olsaydi giris hic acilmazdi."""
        cevap = client.post("/api/v1/auth/login", json={"username": "admin", "password": PAROLA})

        assert cevap.status_code == 200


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
