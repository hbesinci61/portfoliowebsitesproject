"""Work iş kuralları.

Bu katmanın altın kuralı: HTTP'den haberi YOKTUR.
Burada `HTTPException`, `Request`, status kodu geçmez. Sebep: aynı mantığı
yarın bir CLI komutundan, zamanlanmış görevden veya testten çağırabilmek.
HTTP'ye çeviriyi router yapar.
"""

from sqlalchemy.orm import Session

from app.common.errors import ConflictError, NotFoundError
from app.works import repository
from app.works.enums import Sector
from app.works.models import Work
from app.works.schemas import WorkCreate, WorkUpdate


def list_public(db: Session, sector: Sector) -> list[Work]:
    """Sitede görünecek işler.

    İŞ KURALI: Yayınlanmamış (published=False) iş public listede GÖRÜNMEZ.
    Bu karar burada alınır, repository'de değil — çünkü "public" kavramı bir
    iş kuralıdır; repository sadece "şu filtreyle getir" der.
    """
    return repository.find_by_sector(db, sector, published_only=True)


def list_all(db: Session, sector: Sector) -> list[Work]:
    """Admin için: taslaklar dahil hepsi."""
    return repository.find_by_sector(db, sector, published_only=False)


def get(db: Session, work_id: int) -> Work:
    """Tek kayıt; yoksa NotFoundError.

    Repository None döner, burada istisnaya çeviriyoruz. Neden burada?
    "Bulunamadı" bir veri gerçeğidir; onun HATA sayılıp sayılmayacağı
    bir iş kararıdır ve bu katmana aittir.
    """
    work = repository.find_by_id(db, work_id)
    if work is None:
        raise NotFoundError("Work", work_id)
    return work


def _url_cakismasi_var_mi(db: Session, url: str, *, haric_tutulan_id: int | None = None) -> bool:
    """Bu adres başka bir kayıtta kullanılıyor mu?

    `haric_tutulan_id` GÜNCELLEME için: kaydın kendi adresi kendisiyle
    çakışmamalı. Olmasaydı bir işin sadece başlığını düzeltmek imkânsız
    hale gelirdi — kendi URL'sine takılırdı.
    """
    mevcut = repository.find_by_url(db, url)
    return mevcut is not None and mevcut.id != haric_tutulan_id


def create(db: Session, data: WorkCreate) -> Work:
    """Yeni iş ekler.

    AYNI ADRES İKİNCİ KEZ EKLENEMEZ. Kural `03-rest-api.md`'de 409 olarak
    tanımlı. Engellenmezse sektör sayfasında aynı kart iki kez çıkar ve
    hangisinin silineceği belirsizleşir.
    """
    if _url_cakismasi_var_mi(db, str(data.url)):
        raise ConflictError(f"Bu adres zaten kayitli: {data.url}")

    work = Work(
        sector=data.sector,
        title=data.title.strip(),
        # HttpUrl bir nesnedir, kolona yazmadan önce str'e çevrilir.
        url=str(data.url),
        cover_url=data.cover_url,
        tag=data.tag,
        year=data.year,
        display_order=data.display_order,
        published=data.published,
    )
    db.add(work)
    db.commit()
    db.refresh(work)
    return work


def update(db: Session, work_id: int, data: WorkUpdate) -> Work:
    """Tam değiştirme (PUT). Kayıt yoksa NotFoundError."""
    work = get(db, work_id)

    if _url_cakismasi_var_mi(db, str(data.url), haric_tutulan_id=work_id):
        raise ConflictError(f"Bu adres zaten kayitli: {data.url}")

    work.sector = data.sector
    work.title = data.title.strip()
    work.url = str(data.url)
    work.cover_url = data.cover_url
    work.tag = data.tag
    work.year = data.year
    work.display_order = data.display_order
    work.published = data.published

    db.commit()
    db.refresh(work)
    return work


def delete(db: Session, work_id: int) -> None:
    """Kaydı siler. Yoksa NotFoundError.

    Yok olan kaydı silmeyi sessizce başarılı saymıyoruz — çağıran, yanlış id
    gönderdiğini bilmeli. (Bazı API'ler DELETE'i idempotent tutmak için 204
    döner; burada geri bildirim daha değerli çünkü tek kullanıcılı bir panel.)
    """
    work = get(db, work_id)
    db.delete(work)
    db.commit()
