"""İletişim mesajı yönetim endpoint'leri — hepsi kimlik doğrulaması ister."""

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.common.auth import require_admin
from app.contact import service
from app.contact.models import MessageStatus
from app.contact.schemas import ContactMessageResponse
from app.database import get_db

router = APIRouter(
    prefix="/api/v1/admin/contact-messages",
    tags=["admin: contact"],
    dependencies=[Depends(require_admin)],
    responses={401: {"description": "Kimlik dogrulama gerekli"}},
)


class StatusUpdate(BaseModel):
    status: MessageStatus


@router.get("", response_model=list[ContactMessageResponse])
def list_messages(
    # le=100 üst sınırı ŞART: istemci size=1000000 gönderirse tüm tablo
    # belleğe çekilir ve sunucu düşer.
    size: int = Query(default=20, ge=1, le=100),
    page: int = Query(default=1, ge=1),
    status: MessageStatus | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[ContactMessageResponse]:
    """Gelen mesajlar — en yeni başta."""
    messages = service.list_all(db, limit=size, offset=(page - 1) * size, status=status)
    return [ContactMessageResponse.model_validate(m) for m in messages]


@router.patch("/{message_id}/status", response_model=ContactMessageResponse)
def update_status(
    message_id: int,
    data: StatusUpdate,
    db: Session = Depends(get_db),
) -> ContactMessageResponse:
    """Mesajı okundu/arşivlendi olarak işaretler.

    PATCH kullanıyoruz çünkü kaydın SADECE bir alanını değiştiriyoruz.
    PUT olsaydı tüm mesajı göndermen ve içeriğini de değiştirebilmen gerekirdi —
    gelen bir mesajın metnini düzenlemek istemediğimiz bir yetki olurdu.
    """
    return ContactMessageResponse.model_validate(service.set_status(db, message_id, data.status))
