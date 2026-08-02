"""Work için Pydantic şemaları — API'nin dış yüzü.

Model (SQLAlchemy) ile şema (Pydantic) neden ayrı?
Model veritabanı tablosunu temsil eder, şema ise API sözleşmesini. Ayırmazsan
tabloya kolon eklediğin anda API'n habersiz değişir ve frontend kırılır.

İSİMLENDİRME KÖPRÜSÜ
Python'da kolon adı `cover_url` (snake_case), JavaScript'te ise `coverUrl`
(camelCase) beklenir. İki dünyanın da kendi geleneğine uyması için Pydantic'in
alias mekanizmasıyla çeviri yapıyoruz: Python tarafı snake_case kalır,
JSON çıktısı camelCase olur. Frontend'deki types/work.ts bunu bekliyor.
"""

from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from pydantic.alias_generators import to_camel

from app.works.enums import Sector, WorkTag


class WorkResponse(BaseModel):
    """GET /api/v1/works yanıtındaki tek kayıt."""

    model_config = ConfigDict(
        # SQLAlchemy nesnesinden doğrudan üretilebilsin diye
        # (work.id yerine work["id"] aramasın).
        from_attributes=True,
        # JSON'a yazarken cover_url -> coverUrl
        alias_generator=to_camel,
        # Hem "coverUrl" hem "cover_url" ile nesne kurulabilsin (testlerde işe yarar).
        populate_by_name=True,
    )

    id: int
    sector: Sector
    title: str
    url: str
    cover_url: str | None
    tag: WorkTag | None
    year: int | None


class WorkAdminResponse(WorkResponse):
    """Admin listesi — public alanların üstüne yönetim alanlarını ekler.

    Kalıtım kullanıyoruz çünkü admin görünümü public görünümün ÜST KÜMESİ.
    İki şemayı ayrı ayrı yazsaydık biri değişince diğerini güncellemeyi
    unutmak kaçınılmaz olurdu.
    """

    display_order: int
    published: bool


class WorkCreate(BaseModel):
    """POST /api/v1/admin/works gövdesi."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    sector: Sector
    title: str = Field(min_length=1, max_length=120)

    # HttpUrl sadece "boş değil" demez; şema (http/https) ve biçim doğrular.
    # "villaayana.com" reddedilir — tarayıcı onu göreli yol sanar ve
    # kart tıklandığında yanlış adrese gider.
    url: HttpUrl

    cover_url: str | None = Field(default=None, max_length=500)
    tag: WorkTag | None = None

    # 1990 alt sınırı: yanlışlıkla 190 yazılmasını yakalar.
    year: int | None = Field(default=None, ge=1990, le=2100)

    display_order: int = Field(default=0, ge=0)

    # Varsayılan False: yeni iş taslak olarak girer, sen hazır olunca yayınlarsın.
    # Varsayılan True olsaydı yarım kayıt anında siteye düşerdi.
    published: bool = False


class WorkUpdate(WorkCreate):
    """PUT /api/v1/admin/works/{id} gövdesi.

    PUT tam değiştirme demektir: gövdede olmayan alan varsayılanına döner.
    Bu yüzden WorkCreate ile aynı alanları taşır. Kısmi güncelleme isteseydik
    PATCH ve tüm alanları opsiyonel olan ayrı bir şema gerekirdi.
    """
