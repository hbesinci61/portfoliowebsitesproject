"""Veritabanı bağlantısı ve session yönetimi.

Üç kavram var, karıştırılması kolay:

- **Engine**: Bağlantı havuzu. Uygulama ömrü boyunca TEK tane olur. Pahalıdır
  (TCP bağlantıları açar), o yüzden modül seviyesinde bir kez kurulur.
- **Session**: Tek bir iş biriminin (genelde tek HTTP isteğinin) veritabanıyla
  konuşması. Ucuzdur, her istekte yenisi açılır.
- **Base**: Tüm tablo sınıflarının miras alacağı ortak ata. Alembic
  "hangi tablolar var" sorusunu buna sorar.
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

engine = create_engine(
    settings.database_url,
    # Havuzdaki bağlantıyı kullanmadan önce canlı mı diye kontrol eder.
    # Olmadan: DB yeniden başladığında ilk istek "connection closed" ile patlar.
    pool_pre_ping=True,
    # DEBUG=true iken üretilen SQL'i loglar. N+1 sorgu avlarken hayat kurtarır.
    echo=settings.debug,
)

SessionLocal = sessionmaker(
    bind=engine,
    # Commit sonrası nesneleri "bayat" işaretlemez. Bu olmadan commit'ten sonra
    # work.id okumak DB'ye yeni bir SELECT atar.
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Tüm modellerin atası."""


def get_db() -> Generator[Session]:
    """Her HTTP isteği için bir session açar, istek bitince kapatır.

    FastAPI'de `db: Session = Depends(get_db)` şeklinde kullanılır.

    `yield` kullanmamızın sebebi: FastAPI yield'e kadar olan kısmı istek
    BAŞLARKEN, finally bloğunu istek BİTERKEN çalıştırır. Yani hata olsa bile
    bağlantı havuza geri döner. Global tek session kullansaydık eşzamanlı
    istekler birbirinin transaction'ını görürdü.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
