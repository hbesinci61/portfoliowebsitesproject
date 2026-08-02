"""İletişim mesajı şemaları.

Bu form tasarımda `mailto:` ile çalışıyordu — yani kullanıcının e-posta
istemcisini açıyor, mesaj hiçbir yere kaydedilmiyordu. Kurulu mail istemcisi
olmayan ziyaretçide hiçbir şey olmuyordu. Bu endpoint o akışın yerini alıyor.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field
from pydantic.alias_generators import to_camel

from app.contact.models import MessageStatus


class ContactMessageCreate(BaseModel):
    """POST /api/v1/contact-messages gövdesi.

    Doğrulama burada yapılır, modelde değil. Sebep: doğrulama bir GİRİŞ
    kuralıdır; veri sisteme girerken, kaynağa en yakın yerde uygulanmalı.
    DB constraint'ine bırakırsan hata commit anında patlar ve mesajı
    kullanıcıya gösterilemeyecek kadar tekniktir.
    """

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    name: str = Field(min_length=1, max_length=100)

    # EmailStr sadece "@ var mı" bakmaz; RFC'ye uygun ayrıştırma yapar.
    # Geçersizse FastAPI otomatik 422 döner, sen tek satır yazmazsın.
    email: EmailStr = Field(max_length=255)

    business_name: str | None = Field(default=None, max_length=150)
    message: str = Field(min_length=1, max_length=5000)

    # Literal = sadece bu iki değer kabul edilir. Enum yapmaya değmeyecek
    # kadar küçük ve dile ait bir kavram.
    lang: Literal["tr", "en"] = "tr"


class ContactMessageResponse(BaseModel):
    """Admin listesi için. Public tarafta KULLANILMAZ —
    mesajlar dışarıya hiçbir zaman gösterilmez.
    """

    model_config = ConfigDict(from_attributes=True, alias_generator=to_camel, populate_by_name=True)

    id: int
    name: str
    email: str
    business_name: str | None
    message: str
    lang: str
    status: MessageStatus
    created_at: datetime
