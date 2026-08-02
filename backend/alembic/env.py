"""Alembic ortam yapılandırması.

Varsayılan haline göre iki değişiklik yapıldı:

1. **Bağlantı adresi `alembic.ini`'den değil `.env`'den okunuyor.**
   Varsayılan davranışta şifreyi `alembic.ini` içine yazman gerekirdi ve o dosya
   commit edilir — şifre git geçmişine kalıcı olarak girerdi.

2. **`target_metadata` modellerimize bağlandı.**
   `--autogenerate` bunu kullanarak "modellerde ne var, DB'de ne var" farkını
   çıkarır. `None` bırakılsaydı hep boş migration üretirdi.
"""

from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

# Modelleri import etmek ŞART: bir model sınıfı, dosyası import edilmediği
# sürece kendini Base.metadata'ya kaydetmez. app.models hepsini toplar.
import app.models  # noqa: F401
from alembic import context
from app.config import settings
from app.database import Base

config = context.config

# Şifreyi .ini'ye yazmamak için adresi çalışma zamanında enjekte ediyoruz.
# %-işareti Alembic'te değişken sözdizimidir; şifrede % varsa kaçırılmalı.
config.set_main_option("sqlalchemy.url", settings.database_url.replace("%", "%%"))

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """SQL'i çalıştırmadan dosyaya basar (DBA'ya göndermek için)."""
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Gerçek veritabanına bağlanıp migration'ları uygular."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            # Kolon TİPİ değişikliklerini de fark et (VARCHAR(100) -> VARCHAR(150)).
            # Varsayılanı False'tur ve bu değişiklikleri sessizce kaçırır.
            compare_type=True,
            # Server default değişikliklerini de karşılaştır.
            compare_server_default=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
