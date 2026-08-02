"""Veritabanı bağlantısı ve session yönetimi.

Üç kavram var, karıştırılması kolay:

- **Engine**: Bağlantı havuzu. Uygulama ömrü boyunca TEK tane olur. Pahalıdır
  (TCP bağlantıları açar), o yüzden modül seviyesinde bir kez kurulur.
- **Session**: Tek bir iş biriminin (genelde tek HTTP isteğinin) veritabanıyla
  konuşması. Ucuzdur, her istekte yenisi açılır.
- **Base**: Tüm tablo sınıflarının miras alacağı ortak ata. Alembic
  "hangi tablolar var" sorusunu buna sorar.
"""

import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.config import settings

# Vercel bu değişkeni kendisi tanımlar; serverless'ta mıyız buradan anlıyoruz.
SERVERLESS = bool(os.getenv("VERCEL"))

# --- Neden serverless'ta bağlantı havuzu KAPATILIYOR? ---------------------
#
# Normal bir sunucuda tek süreç uzun süre yaşar; havuz açtığı bağlantıları
# tekrar kullanır ve bu kazançtır.
#
# Serverless'ta her fonksiyon örneği kendi havuzunu açar ve kısa süre sonra
# ölür. Onlarca örnek × havuz başına 5-15 bağlantı = veritabanının bağlantı
# limitine çarpmak. Üstelik ölen örneğin bağlantıları bir süre asılı kalır.
#
# Çözüm: uygulamada havuzlama yapma (NullPool), bunu veritabanı tarafındaki
# havuzlayıcıya bırak. Neon'un "pooled" bağlantı adresi (içinde `-pooler`
# geçen) tam olarak bunun içindir — DATABASE_URL olarak ONU kullan.
_engine_kwargs: dict = {"echo": settings.debug}

if SERVERLESS:
    _engine_kwargs["poolclass"] = NullPool
    # PgBouncer "transaction" kipinde prepared statement'lar bozulur:
    # ifadeyi hazırlayan bağlantı ile çalıştıran bağlantı aynı olmayabilir.
    # psycopg'ye hiç hazırlamamasını söylüyoruz.
    _engine_kwargs["connect_args"] = {"prepare_threshold": None}
else:
    # Havuzdaki bağlantıyı kullanmadan önce canlı mı diye kontrol eder.
    # Olmadan: DB yeniden başladığında ilk istek "connection closed" ile patlar.
    _engine_kwargs["pool_pre_ping"] = True

engine = create_engine(settings.database_url, **_engine_kwargs)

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
