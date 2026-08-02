"""İletişim formu endpoint'i (public)."""

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.common.rate_limit import LIMIT, WINDOW_SECONDS, client_ip, hash_ip
from app.contact import service
from app.contact.schemas import ContactMessageCreate
from app.database import get_db

router = APIRouter(prefix="/api/v1/contact-messages", tags=["contact"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses={429: {"description": f"{WINDOW_SECONDS} saniyede {LIMIT} istek sınırı aşıldı"}},
)
def submit_message(
    data: ContactMessageCreate,
    request: Request,
    db: Session = Depends(get_db),
) -> Response:
    """İletişim formundan gelen mesajı kaydeder.

    GÖVDESİZ 201 dönüyoruz. Neden kaydın kendisini döndürmüyoruz?
    Gönderen zaten ne yazdığını biliyor ve id'yi bilmesinin ona faydası yok.
    Döndürseydik, mesaj içeriğini geri yansıtmış olurduk — gereksiz veri sızıntısı.

    Router'ın buradaki tek işi HTTP'ye özgü olanı çıkarmak (istemci IP'si) ve
    service'e vermek. Sınır kuralının kendisi service'te.
    """
    service.submit(db, data, ip_hash=hash_ip(client_ip(request)))
    return Response(status_code=status.HTTP_201_CREATED)
