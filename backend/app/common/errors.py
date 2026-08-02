"""Uygulama istisnaları.

Bunlar HTTP bilmez — service katmanı bunları fırlatır, router HTTP'ye çevirir.
Neden ayrım? Service'i bir CLI komutundan çağırdığında `HTTPException`
anlamsız olurdu.
"""


class NotFoundError(Exception):
    """İstenen kayıt yok."""

    def __init__(self, kind: str, identifier: object) -> None:
        self.kind = kind
        self.identifier = identifier
        super().__init__(f"{kind} bulunamadi: {identifier}")


class ConflictError(Exception):
    """İstek, mevcut veriyle çelişiyor (örn. aynı URL ikinci kez)."""


class RateLimitExceeded(Exception):
    """Aynı kaynaktan çok fazla istek geldi.

    Service katmanı bunu fırlatır, router 429'a çevirir. Böylece sınır kuralı
    HTTP'den bağımsız kalır ve test edilirken FastAPI'ye ihtiyaç duyulmaz.
    """

    def __init__(self, retry_after_seconds: int) -> None:
        self.retry_after_seconds = retry_after_seconds
        super().__init__(f"Cok fazla istek. {retry_after_seconds} saniye sonra tekrar deneyin.")
