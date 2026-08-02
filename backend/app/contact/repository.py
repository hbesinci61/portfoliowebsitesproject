"""ContactMessage sorguları."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.contact.models import ContactMessage, MessageStatus


def create(db: Session, message: ContactMessage) -> ContactMessage:
    """Mesajı kaydeder.

    `flush()` var ama `commit()` YOK — commit service'in işidir.
    flush, INSERT'i veritabanına gönderir ve oluşan id'yi geri okur;
    ama transaction'ı kapatmaz. Böylece service, sonrasında bir adım daha
    atıp hata alırsa her şey birlikte geri alınabilir.
    """
    db.add(message)
    db.flush()
    return message


def list_all(
    db: Session,
    *,
    limit: int,
    offset: int,
    status: MessageStatus | None = None,
) -> list[ContactMessage]:
    """Admin listesi — en yeni mesaj başta, isteğe bağlı durum süzgeciyle."""
    stmt = select(ContactMessage)

    if status is not None:
        stmt = stmt.where(ContactMessage.status == status)

    stmt = stmt.order_by(ContactMessage.created_at.desc()).limit(limit).offset(offset)
    return list(db.execute(stmt).scalars().all())


def find_by_id(db: Session, message_id: int) -> ContactMessage | None:
    return db.get(ContactMessage, message_id)
