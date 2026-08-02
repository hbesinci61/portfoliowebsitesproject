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
