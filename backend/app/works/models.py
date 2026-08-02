"""Work tablosu.

SQLAlchemy 2.0 sözdizimi: `Mapped[tip]` + `mapped_column(...)`.
Eski `Column(String)` biçimi hâlâ çalışır ama tip denetleyici alanları göremez —
`work.titel` yazsan uyarı almazsın. Yeni biçimde IDE hatayı anında gösterir.
"""

from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum,
    Index,
    Integer,
    SmallInteger,
    String,
    false,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.works.enums import Sector, WorkTag


class Work(Base):
    __tablename__ = "works"

    id: Mapped[int] = mapped_column(primary_key=True)

    # native_enum=False -> Postgres'in kendi ENUM tipi yerine VARCHAR + CHECK.
    # Neden? Native enum'a yeni değer eklemek ALTER TYPE gerektirir ve bu bazı
    # durumlarda transaction içinde çalışmaz; migration'ları gereksiz zorlaştırır.
    sector: Mapped[Sector] = mapped_column(
        Enum(Sector, native_enum=False, length=20), nullable=False
    )

    title: Mapped[str] = mapped_column(String(120), nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)

    # `str | None` = SQL'de NULL kabul eder. Tip ipucu ile şema aynı şeyi söyler.
    cover_url: Mapped[str | None] = mapped_column(String(500))
    tag: Mapped[WorkTag | None] = mapped_column(Enum(WorkTag, native_enum=False, length=20))
    year: Mapped[int | None] = mapped_column(SmallInteger)

    # default= (Python tarafı) ile server_default= (DB tarafı) farklıdır:
    # default sadece ORM üzerinden eklerken çalışır, server_default ise ham SQL
    # INSERT'lerinde de geçerlidir. İkisi birlikte yazılır ki her yol güvenli olsun.
    display_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0")
    )

    # Kapak görseli hazır olmayan işi girip sonra yayınlayabilmek için.
    published: Mapped[bool] = mapped_column(nullable=False, default=False, server_default=false())

    # server_default=func.now() -> varsayılanı VERİTABANI üretir, Python değil.
    # Neden önemli? Kayıt SQL ile elle eklenirse de zaman damgası dolu gelir.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
        # Sektör sayfasının attığı tek sorgu tam olarak bu üç kolonu kullanır:
        # WHERE sector = ? AND published = true ORDER BY display_order
        # Bileşik indeksin kolon sırası önemlidir — eşitlik kontrolleri önce,
        # sıralama kolonu sonra gelir.
        Index("ix_works_sector_published_order", "sector", "published", "display_order"),
    )

    def __repr__(self) -> str:
        return f"<Work id={self.id} title={self.title!r} sector={self.sector}>"
