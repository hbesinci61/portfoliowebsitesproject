"""FastAPI uygulamasının giriş noktası.

Çalıştırmak için:  uv run uvicorn app.main:app --reload
                                  ^^^^^^^^ ^^^
                                  modül    değişken adı
"""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.common.auth import router as auth_router
from app.common.errors import ConflictError, NotFoundError, RateLimitExceeded
from app.config import settings
from app.contact.admin_router import router as contact_admin_router
from app.contact.router import router as contact_router
from app.works.admin_router import router as works_admin_router
from app.works.router import router as works_router

app = FastAPI(
    title="Portfolio API",
    description="Haktan Beşinci portfolyo sitesinin backend'i",
    version="0.1.0",
    # Prod'da otomatik dokümanı kapatmak istersen: docs_url=None
)

# CORS: tarayıcı, bir sayfanın kendi adresinden BAŞKA bir adrese istek atmasını
# varsayılan olarak engeller (Same-Origin Policy). Next.js :3000'de, API :8000'de
# olduğu için bu engel devreye girer. Aşağıdaki middleware "şu adreslere izin ver"
# başlığını yanıtlara ekler.
#
# allow_origins=["*"] KULLANILMIYOR: kimlik doğrulama eklendiğinde herhangi bir
# sitenin kullanıcının oturumuyla API'ye istek atmasına izin verirdi.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- İstisna çevirileri -------------------------------------------------
# Service katmanı HTTP bilmez, kendi istisnalarını fırlatır. Bunları HTTP
# yanıtına çeviren tek yer burasıdır. Her endpoint'te try/except yazsaydık
# birini unutmak kaçınılmazdı ve o endpoint 500 dönerdi.


@app.exception_handler(NotFoundError)
def _not_found(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc)},
    )


@app.exception_handler(ConflictError)
def _conflict(request: Request, exc: ConflictError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": str(exc)},
    )


@app.exception_handler(RateLimitExceeded)
def _rate_limited(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={"detail": str(exc)},
        # Retry-After: istemciye ne kadar bekleyeceğini söyler — HTTP standardı.
        headers={"Retry-After": str(exc.retry_after_seconds)},
    )


# --- Router'lar ---------------------------------------------------------
app.include_router(auth_router)
app.include_router(works_router)
app.include_router(contact_router)
app.include_router(works_admin_router)
app.include_router(contact_admin_router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    """Uygulamanın ayakta olduğunu bildirir.

    Deploy sonrası ve izleme araçları için. Kasıtlı olarak veritabanına
    DOKUNMAZ — DB yavaşladığında bu endpoint de yavaşlarsa izleme sistemi
    uygulamayı ölü sanıp gereksiz yere yeniden başlatır.
    """
    return {"status": "ok"}
