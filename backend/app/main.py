"""FastAPI uygulamasının giriş noktası.

Çalıştırmak için:  uv run uvicorn app.main:app --reload
                                  ^^^^^^^^ ^^^
                                  modül    değişken adı
"""

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.common.auth import router as auth_router
from app.common.errors import ConflictError, NotFoundError, RateLimitExceeded
from app.common.problem import (
    dogrulama_hatasini_metne_cevir,
    problem,
    status_basligi,
)
from app.config import settings
from app.contact.admin_router import router as contact_admin_router
from app.contact.router import router as contact_router
from app.works.admin_router import router as works_admin_router
from app.works.router import router as works_router


def dokuman_adresleri(debug: bool) -> dict[str, str | None]:
    """Otomatik dokümantasyon adresleri — prod'da kapalı.

    NEDEN KAPATIYORUZ? `/docs` ve `/openapi.json` tüm uçları, gövde şemalarını
    ve alan adlarını tek sayfada listeler. Uçlar zaten korumalı, yani bu bir
    güvenlik SINIRI değil; ama saldırgana hazır bir harita vermemek ucuz bir
    önlem. Geliştirirken açık kalır, çünkü orada işe yarayan asıl araç bu.

    Fonksiyon olarak ayrıldı ki iki dal da test edilebilsin: `app` nesnesi
    import anında bir kez kurulduğu için, bu mantık orada gömülü kalsaydı
    "prod'da gerçekten kapanıyor mu" sorusu test edilemezdi.
    """
    if debug:
        return {"docs_url": "/docs", "redoc_url": "/redoc", "openapi_url": "/openapi.json"}
    return {"docs_url": None, "redoc_url": None, "openapi_url": None}


app = FastAPI(
    title="Portfolio API",
    description="Haktan Beşinci portfolyo sitesinin backend'i",
    # Sürüm elle yükseltilir ve `/openapi.json` üzerinden dışarıdan okunabilir.
    # Bu sayede "canlıdaki kod hangi sürüm" sorusu tahminle değil tek istekle
    # cevaplanır — bir deploy'un gerçekten yayına geçip geçmediğini anlamanın
    # başka güvenilir yolu yoktu.
    version="0.2.0",
    **dokuman_adresleri(settings.debug),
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
    return problem(
        request=request,
        status=status.HTTP_404_NOT_FOUND,
        title="Kayit bulunamadi",
        detail=str(exc),
    )


@app.exception_handler(ConflictError)
def _conflict(request: Request, exc: ConflictError) -> JSONResponse:
    return problem(
        request=request,
        status=status.HTTP_409_CONFLICT,
        title="Cakisma",
        detail=str(exc),
    )


@app.exception_handler(RateLimitExceeded)
def _rate_limited(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    yanit = problem(
        request=request,
        status=status.HTTP_429_TOO_MANY_REQUESTS,
        title="Cok fazla istek",
        detail=str(exc),
    )
    # Retry-After: istemciye ne kadar bekleyeceğini söyler — HTTP standardı.
    yanit.headers["Retry-After"] = str(exc.retry_after_seconds)
    return yanit


@app.exception_handler(RequestValidationError)
def _validation(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Doğrulama hatalarını (422) da aynı biçime sokar.

    FastAPI'nin varsayılanı `detail`i bir LİSTE olarak döner; istemci onu
    ekrana basmaya kalkınca "[object Object]" görür. Burada okunur bir
    cümleye çeviriyoruz. Ham liste `errors` alanında duruyor — RFC 9457
    ek alanlara izin verir ve hata ayıklarken işe yarar.
    """
    return problem(
        request=request,
        status=status.HTTP_422_UNPROCESSABLE_CONTENT,
        title="Dogrulama hatasi",
        detail=dogrulama_hatasini_metne_cevir(exc.errors()),
        extra={"errors": jsonable_encoder(exc.errors())},
    )


@app.exception_handler(StarletteHTTPException)
def _http_exception(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """FastAPI'nin kendi `HTTPException`'larını da biçime sokar.

    Bunlar router'larda elle fırlatılanlar (401, 429) ve framework'ün
    ürettikleri (404 rota yok, 405 yanlış metot). Bu handler olmadan API'nin
    yarısı RFC biçiminde, yarısı `{"detail": ...}` biçiminde cevap verirdi —
    istemci iki ayrı ayrıştırma yazmak zorunda kalırdı.

    Orijinal `headers` korunuyor: WWW-Authenticate ve Retry-After gibi
    başlıklar kaybolursa istemci ne yapacağını bilemez.
    """
    detay = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
    yanit = problem(
        request=request,
        status=exc.status_code,
        title=status_basligi(exc.status_code),
        detail=detay,
    )
    for k, v in (exc.headers or {}).items():
        yanit.headers[k] = v
    return yanit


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
