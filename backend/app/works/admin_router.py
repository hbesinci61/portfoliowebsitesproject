"""Work yönetim endpoint'leri — hepsi kimlik doğrulaması ister."""

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.common.auth import require_admin
from app.database import get_db
from app.works import service
from app.works.enums import Sector
from app.works.schemas import WorkAdminResponse, WorkCreate, WorkUpdate

# dependencies router SEVİYESİNDE tanımlı: buraya eklenen her yeni endpoint
# otomatik korunur. Tek tek endpoint'lere yazsaydık birini unutmak an meselesiydi
# ve unutulan endpoint sessizce herkese açık kalırdı.
router = APIRouter(
    prefix="/api/v1/admin/works",
    tags=["admin: works"],
    dependencies=[Depends(require_admin)],
    responses={401: {"description": "Kimlik dogrulama gerekli"}},
)


@router.get("", response_model=list[WorkAdminResponse])
def list_works(
    sector: Sector,
    db: Session = Depends(get_db),
) -> list[WorkAdminResponse]:
    """Bir sektörün TÜM işleri — taslaklar dahil."""
    return [WorkAdminResponse.model_validate(w) for w in service.list_all(db, sector)]


@router.post("", response_model=WorkAdminResponse, status_code=status.HTTP_201_CREATED)
def create_work(
    data: WorkCreate,
    response: Response,
    db: Session = Depends(get_db),
) -> WorkAdminResponse:
    """Yeni iş ekler. Varsayılan olarak TASLAK (published=false) girer."""
    work = service.create(db, data)

    # Location başlığı: 201 yanıtlarında oluşan kaynağın adresini bildirmek
    # HTTP standardıdır. İstemci kaydı nerede bulacağını tahmin etmek zorunda kalmaz.
    response.headers["Location"] = f"/api/v1/admin/works/{work.id}"

    return WorkAdminResponse.model_validate(work)


@router.put("/{work_id}", response_model=WorkAdminResponse)
def update_work(
    work_id: int,
    data: WorkUpdate,
    db: Session = Depends(get_db),
) -> WorkAdminResponse:
    """İşi tamamen değiştirir. Gövdede olmayan alan varsayılanına döner."""
    return WorkAdminResponse.model_validate(service.update(db, work_id, data))


@router.delete("/{work_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_work(work_id: int, db: Session = Depends(get_db)) -> Response:
    """İşi siler."""
    service.delete(db, work_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
