"""İletişim formu endpoint'i (public)."""

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.common.rate_limit import RateLimiter
from app.contact import service
from app.contact.schemas import ContactMessageCreate
from app.database import get_db

router = APIRouter(prefix="/api/v1/contact-messages", tags=["contact"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    # Dakikada 5 mesaj: gerçek bir insanın formu doldurma hızının çok üstünde,
    # bot için ise anlamlı bir engel.
    dependencies=[Depends(RateLimiter(limit=5, window_seconds=60))],
    responses={429: {"description": "Çok fazla istek"}},
)
def submit_message(
    data: ContactMessageCreate,
    db: Session = Depends(get_db),
) -> Response:
    """İletişim formundan gelen mesajı kaydeder.

    GÖVDESİZ 201 dönüyoruz. Neden kaydın kendisini döndürmüyoruz?
    Gönderen zaten ne yazdığını biliyor ve id'yi bilmesinin ona faydası yok.
    Döndürseydik, mesaj içeriğini geri yansıtmış olurduk — gereksiz veri sızıntısı.
    """
    service.submit(db, data)
    return Response(status_code=status.HTTP_201_CREATED)
