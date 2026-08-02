"""Work ile ilgili sabit değer kümeleri.

`StrEnum` (Python 3.11+) üyeleri hem Enum hem string'dir. Böylece JSON'a
"OTELLER" olarak yazılır. Eski `class X(str, Enum)` biçimi de çalışır ama
`str()` çağrısında "Sector.OTELLER" döndürür — log ve hata mesajlarında
kafa karıştırır. StrEnum'da böyle bir sürpriz yok.

Bu değerler frontend'deki `types/work.ts` ve `content/sectors.ts` ile
BİREBİR eşleşmek zorundadır. Ayrışırsa sektör sayfaları sessizce boş döner.
"""

from enum import StrEnum


class Sector(StrEnum):
    """6 sabit sektör. Frontend'deki URL slug'ının büyük harfli, tireleri
    alt çizgi olmuş hali: "kafe-restoran" -> KAFE_RESTORAN
    """

    OTELLER = "OTELLER"
    KAFE_RESTORAN = "KAFE_RESTORAN"
    KURUMSAL = "KURUMSAL"
    PANSIYON_VILLA = "PANSIYON_VILLA"
    WELLNESS = "WELLNESS"
    OZEL = "OZEL"


class WorkTag(StrEnum):
    """Kartın sağ üstünde görünen etiket.

    Neden serbest metin değil? Site TR/EN çift dilli. Metin olsaydı her etiketi
    iki dilde girmen gerekirdi. Burada anlamı saklıyoruz, çevirisini frontend yapıyor.
    """

    REZERVASYON = "REZERVASYON"
    MENU = "MENU"
    KURUMSAL = "KURUMSAL"
    RANDEVU = "RANDEVU"
    ETKINLIK = "ETKINLIK"
