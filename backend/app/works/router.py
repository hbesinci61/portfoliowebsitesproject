"""Work HTTP endpoint'leri (public).

Router'ın işi ince olmalı: isteği al, service'i çağır, sonucu döndür.
İş kuralı buraya sızarsa o kural sadece HTTP üzerinden erişilebilir hale gelir.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.works import service
from app.works.enums import Sector
from app.works.schemas import WorkResponse

router = APIRouter(prefix="/api/v1/works", tags=["works"])


@router.get("", response_model=list[WorkResponse])
def list_works(
    # sector: Sector -> FastAPI bunu OTOMATİK doğrular. Geçersiz bir değer
    # gelirse (örn. ?sector=FALAN) sen tek satır kontrol yazmadan 422 döner
    # ve hata mesajında geçerli seçenekler listelenir.
    sector: Sector = Query(description="Sektör kodu, örn. OTELLER"),
    db: Session = Depends(get_db),
) -> list[WorkResponse]:
    """Bir sektörün yayınlanmış işleri.

    Sayfalama YOK: bir sektörde en fazla birkaç düzine iş olacak ve sayfa
    hepsini tek ekranda gösteriyor. Kullanılmayan karmaşıklık eklemiyoruz.
    """
    works = service.list_public(db, sector)

    # response_model=list[WorkResponse] sayesinde FastAPI dönüşümü kendi yapar,
    # ama açıkça yazmak tip denetleyiciyi de memnun eder.
    return [WorkResponse.model_validate(w) for w in works]
