"""Work sorguları.

Bu katman SADECE veri getirir/yazar. "Yayınlanmamış iş gösterilmeli mi?" gibi
bir soruya burada karar verilmez — o bir iş kuralıdır ve service'e aittir.

Neden ayrı bir katman? Sorguları tek yerde toplamak, aynı sorgunun projede
üç farklı yerde biraz farklı yazılmasını engeller. Ayrıca service'i test
ederken burayı sahtelemek (mock) kolaylaşır.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.works.enums import Sector
from app.works.models import Work


def find_by_sector(db: Session, sector: Sector, *, published_only: bool) -> list[Work]:
    """Bir sektörün işlerini sıralı biçimde getirir.

    `published_only` bir PARAMETRE, sabit değil — çünkü aynı sorguyu admin
    tarafı taslakları da görmek için kullanacak. Karar çağıranındır.

    `*` işareti sonrasındaki argümanlar isimle verilmek ZORUNDA:
    find_by_sector(db, sector, True) yazılamaz, published_only=True yazılır.
    Neden? `True` tek başına hiçbir şey anlatmaz; okuyan kişi ne olduğunu bilemez.
    """
    stmt = select(Work).where(Work.sector == sector)

    if published_only:
        stmt = stmt.where(Work.published.is_(True))

    # Sıralama: önce elle verilen sıra, sonra en yeni. İkinci kriter olmasa
    # display_order eşit olan kayıtların sırası veritabanının keyfine kalırdı
    # ve sayfa her yenilendiğinde değişebilirdi.
    stmt = stmt.order_by(Work.display_order.asc(), Work.created_at.desc())

    return list(db.execute(stmt).scalars().all())


def find_by_url(db: Session, url: str) -> Work | None:
    """Bu adres zaten kayıtlı mı?

    Karşılaştırma tam eşleşme. Adresler şemadan geçerken Pydantic'in `HttpUrl`
    tipi tarafından normalleştirildiği için (küçük harfe çevrilmiş alan adı,
    sondaki `/`) iki taraf da aynı biçimde gelir — "aynı adres farklı yazım"
    sorunu burada doğmaz.
    """
    return db.execute(select(Work).where(Work.url == url)).scalars().first()


def find_by_id(db: Session, work_id: int) -> Work | None:
    """Tek kayıt. Bulunamazsa None döner — istisna FIRLATMAZ.

    Neden? "Bulunamadı" bir veri gerçeğidir, hata değil. Bunun 404 mü yoksa
    "yeni oluştur" mu anlamına geldiğine service karar verir.
    """
    return db.get(Work, work_id)
