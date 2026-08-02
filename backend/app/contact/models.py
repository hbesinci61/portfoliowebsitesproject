"""ContactMessage tablosu.

Alanlar tasarımdaki formdan birebir alınmıştır:
Ad Soyad · E-posta · İşletme Adı · Mesaj.

Tasarımın prototipi bu formu `mailto:` ile açıyordu — yani mesaj hiçbir yere
kaydedilmiyordu. Bu tablo o akışın yerini alıyor.
"""

from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, Index, String, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class MessageStatus(StrEnum):
    NEW = "NEW"
    READ = "READ"
    ARCHIVED = "ARCHIVED"


class ContactMessage(Base):
    __tablename__ = "contact_messages"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    business_name: Mapped[str | None] = mapped_column(String(150))

    # Text = uzunluk sınırı yok. Uzunluk kontrolü Pydantic şemasında yapılır
    # (5000 karakter); DB tarafında sınır koymak ileride esnekliği kısıtlardı.
    message: Mapped[str] = mapped_column(Text, nullable=False)

    # Mesaja hangi dilde cevap yazacağını bilmek için. Formu İngilizce dolduran
    # birine Türkçe dönmek kötü bir izlenim bırakır.
    lang: Mapped[str] = mapped_column(
        String(2), nullable=False, default="tr", server_default=text("'tr'")
    )

    status: Mapped[MessageStatus] = mapped_column(
        Enum(MessageStatus, native_enum=False, length=20),
        nullable=False,
        default=MessageStatus.NEW,
        server_default=text("'NEW'"),
    )

    # Gönderenin IP'sinin HASH'i — ham IP değil.
    #
    # Neden hash? Rate limiting için IP'yi TANIMAK yeterli, BİLMEK gerekmiyor.
    # Ham IP kişisel veridir; hash'lenmiş hali aynı işi görür ama veritabanı
    # sızsa bile kimsenin adresi açığa çıkmaz.
    #
    # Nullable: eski kayıtlarda yok ve proxy arkasında IP okunamayabilir.
    ip_hash: Mapped[str | None] = mapped_column(String(64))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    # updated_at YOK: mesaj değişmez bir kayıt (immutable event), sadece
    # status güncellenir. Gerekirse sonra eklenir.

    __table_args__ = (
        Index("ix_contact_messages_created_at", created_at.desc()),
        Index("ix_contact_messages_status", "status"),
        # Rate limit sorgusu tam bu iki kolonu kullanır:
        # WHERE ip_hash = ? AND created_at > ?
        Index("ix_contact_messages_ip_hash_created_at", "ip_hash", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<ContactMessage id={self.id} email={self.email!r} status={self.status}>"
