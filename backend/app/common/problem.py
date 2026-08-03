"""RFC 9457 — Problem Details for HTTP APIs.

NEDEN STANDART BİR HATA BİÇİMİ?

Her API kendi hata biçimini uydurursa istemci her servis için ayrı ayrıştırma
yazar. RFC 9457 ortak bir sözleşme tanımlar: `type`, `title`, `status`,
`detail`, `instance`. Araçlar ve kütüphaneler bu biçimi tanır.

`application/problem+json` içerik tipi de standardın parçası — istemci
gövdeyi okumadan bunun bir hata açıklaması olduğunu anlar.

TASARIM NOTU: `detail` alanı HER ZAMAN metin. FastAPI'nin varsayılan
doğrulama hatası burada bir LİSTE döndürür; istemci onu ekrana basmaya
kalkınca "[object Object]" görür. Bu yüzden listeyi okunur bir cümleye
çeviriyoruz.
"""

from http import HTTPStatus
from typing import Any

from fastapi import Request
from fastapi.responses import JSONResponse

MEDIA_TYPE = "application/problem+json"


def status_basligi(status_code: int) -> str:
    """HTTP kodunun standart adı; bilinmeyen kodda genel bir metin.

    NEDEN `try`? `HTTPStatus(599)` **ValueError fırlatır**. Bu çağrı bir
    exception handler'ın içinde yapılıyor — orada oluşan bir istisna
    yakalanamaz ve yanıt sessizce 500'e döner, üstelik asıl hatayı gizleyerek.
    Hata biçimlendiricisinin kendisi yeni bir hata üretmemeli.
    """
    try:
        return HTTPStatus(status_code).phrase
    except ValueError:
        return "Error"


def problem(
    *,
    request: Request,
    status: int,
    title: str,
    detail: str,
    type_: str = "about:blank",
    extra: dict[str, Any] | None = None,
) -> JSONResponse:
    """RFC 9457 biçiminde hata yanıtı üretir.

    `type` varsayılanı "about:blank": standardın "ek bir tip tanımlamıyorum,
    status kodu yeterince açıklayıcı" demenin yolu. Kendi hata tiplerimizi
    belgelersek buraya bir URL konur.

    `instance` hatanın hangi istekte oluştuğunu gösterir — logla yanıtı
    eşleştirmeyi kolaylaştırır.
    """
    govde: dict[str, Any] = {
        "type": type_,
        "title": title,
        "status": status,
        "detail": detail,
        "instance": request.url.path,
    }
    if extra:
        govde.update(extra)

    return JSONResponse(status_code=status, content=govde, media_type=MEDIA_TYPE)


def dogrulama_hatasini_metne_cevir(hatalar: list[dict[str, Any]]) -> str:
    """Pydantic hata listesini tek satırlık okunur bir açıklamaya çevirir.

    Girdi:  [{"loc": ["body", "email"], "msg": "value is not a valid email"}]
    Çıktı:  "email: value is not a valid email"

    "body" / "query" gibi konum önekleri atılıyor — kullanıcı için anlamsızlar.
    """
    parcalar = []
    for h in hatalar:
        loc = [str(p) for p in h.get("loc", []) if p not in ("body", "query", "path")]
        alan = ".".join(loc) if loc else "istek"
        parcalar.append(f"{alan}: {h.get('msg', 'gecersiz')}")

    return "; ".join(parcalar) if parcalar else "Istek dogrulanamadi."
