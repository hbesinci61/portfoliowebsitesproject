"""Testlerin ortak kurulumu.

pytest `conftest.py` dosyasını otomatik bulur ve içindeki fixture'ları
aynı klasördeki tüm testlere sunar — import etmene gerek yok.

FIXTURE NEDİR? Testin ihtiyaç duyduğu hazırlığı yapan fonksiyon. Test,
parametre olarak fixture adını yazar; pytest onu çalıştırıp sonucu verir.
"""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from testcontainers.community.postgres import PostgresContainer

from app.database import Base, get_db
from app.main import app

TEST_PAROLA = "test-parolasi-123"


@pytest.fixture(scope="session", autouse=True)
def _auth_ayarla():
    """Testler için bilinen bir admin parolası kurar.

    .env'deki geliştirme parolasına bağlı kalsaydık, biri onu değiştirdiğinde
    testler kırılırdı. Testler kendi ortamlarını kurar.

    scope="session": Argon2 hash'lemek KASITLI olarak yavaştır (~100ms).
    Her testte yapsaydık test paketi gereksiz yere uzardı.
    """
    from app.common.security import hash_password
    from app.config import settings

    settings.admin_username = "admin"
    settings.admin_password_hash = hash_password(TEST_PAROLA)
    settings.jwt_secret = "test-imzalama-anahtari-sadece-testlerde"
    settings.jwt_expire_minutes = 60


@pytest.fixture
def admin_headers(client: TestClient) -> dict[str, str]:
    """Giriş yapıp Authorization başlığını hazırlar.

    Admin endpoint'i test eden her testin 4 satır giriş kodu yazmasını önler.
    """
    token = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": TEST_PAROLA},
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="session")
def postgres_container() -> Generator[PostgresContainer]:
    """Testler için gerçek bir PostgreSQL kaldırır.

    scope="session" = tüm test oturumu boyunca TEK konteyner. Her test için
    yeniden kaldırmak 10 saniye × test sayısı ederdi.

    Neden SQLite değil? SQLite farklı bir SQL lehçesi konuşur; timestamptz,
    ILIKE, enum davranışı farklıdır. Test yeşil yanar, prod kırılır.

    NOT: Docker daemon çalışmıyorsa bu fixture hata verir. Bu testler
    Docker olmadan çalışmaz — atlanan testi "geçti" sayma.
    """
    with PostgresContainer("postgres:16-alpine") as container:
        yield container


@pytest.fixture(scope="session")
def engine(postgres_container: PostgresContainer):
    """Test veritabanına bağlanan engine ve şemanın kurulumu."""
    url = postgres_container.get_connection_url().replace(
        "postgresql+psycopg2://", "postgresql+psycopg://"
    )
    eng = create_engine(url)

    # Testte Alembic yerine create_all kullanıyoruz: test DB'si her seferinde
    # sıfırdan doğuyor, migration geçmişini tekrar oynatmanın faydası yok ve
    # yavaş. Prod'da ASLA create_all kullanılmaz (bkz. 02-veritabani.md).
    import app.models  # noqa: F401  — modellerin Base'e kaydolması için

    Base.metadata.create_all(eng)
    yield eng
    eng.dispose()


@pytest.fixture
def db(engine) -> Generator[Session]:
    """Her test için temiz bir session.

    Test bitince transaction geri alınır (rollback) — böylece testler
    birbirinin verisini görmez ve sıraya bağlı hale gelmez.
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = sessionmaker(bind=connection)()

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db: Session) -> Generator[TestClient]:
    """HTTP katmanından geçen testler için istemci.

    dependency_overrides = FastAPI'nin resmi test mekanizması. Uygulamanın
    get_db bağımlılığını test session'ıyla değiştirir; uygulama kodunda
    test'e özel hiçbir dal açmaya gerek kalmaz.
    """
    app.dependency_overrides[get_db] = lambda: db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
