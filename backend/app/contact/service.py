"""İletişim mesajı iş kuralları."""

from sqlalchemy.orm import Session

from app.common.errors import NotFoundError
from app.contact import repository
from app.contact.models import ContactMessage, MessageStatus
from app.contact.schemas import ContactMessageCreate


def submit(db: Session, data: ContactMessageCreate) -> ContactMessage:
    """Formdan gelen mesajı kaydeder.

    COMMIT BURADA. Repository'de değil — çünkü bir iş operasyonu birden fazla
    repository çağrısı içerebilir (ileride "bildirim e-postası gönder" eklenirse
    gibi) ve hepsinin aynı transaction'da olması gerekir. Repository commit
    etseydi ilki yazılır, ikincisi patlar, veri tutarsız kalırdı.

    `strip()` neden burada? Kullanıcı "  Ahmet  " yazabilir. Bu bir temizlik
    kuralıdır ve şemada değil burada durur — şema "geçerli mi" sorusuna,
    service "nasıl saklanmalı" sorusuna cevap verir.
    """
    message = ContactMessage(
        name=data.name.strip(),
        email=data.email.strip().lower(),
        business_name=data.business_name.strip() if data.business_name else None,
        message=data.message.strip(),
        lang=data.lang,
    )

    repository.create(db, message)
    db.commit()

    return message


def list_all(
    db: Session,
    *,
    limit: int = 20,
    offset: int = 0,
    status: MessageStatus | None = None,
) -> list[ContactMessage]:
    return repository.list_all(db, limit=limit, offset=offset, status=status)


def get(db: Session, message_id: int) -> ContactMessage:
    message = repository.find_by_id(db, message_id)
    if message is None:
        raise NotFoundError("ContactMessage", message_id)
    return message


def set_status(db: Session, message_id: int, status: MessageStatus) -> ContactMessage:
    """Mesajın durumunu değiştirir (okundu / arşivlendi).

    Mesajın İÇERİĞİ hiçbir zaman değiştirilemez — gelen kutusundaki bir maili
    düzenlemek gibi olurdu. Sadece durum güncellenir; bu yüzden modelde
    updated_at kolonu da yok.
    """
    message = get(db, message_id)
    message.status = status
    db.commit()
    db.refresh(message)
    return message
