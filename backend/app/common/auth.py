"""Admin kimlik doğrulama — giriş ve korumalı endpoint bağımlılığı."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from app.common.security import (
    create_access_token,
    decode_access_token,
    verify_password,
)
from app.config import settings

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

# auto_error=False: başlık yoksa kendi 401'imizi döndürelim diye.
# True olsaydı FastAPI 403 döndürürdü ve bu semantik olarak yanlış olurdu
# (403 = "kimsin biliyorum ama yetkin yok", 401 = "kim olduğunu bilmiyorum").
_bearer = HTTPBearer(auto_error=False)


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest) -> TokenResponse:
    """Kullanıcı adı + parola karşılığında token verir.

    HATA MESAJI KASITLI OLARAK BELİRSİZ: kullanıcı adı mı yanlış, parola mı —
    söylemiyoruz. Söyleseydik saldırgan önce geçerli kullanıcı adlarını
    tespit eder, sonra sadece onlara parola denerdi (user enumeration).
    """
    if not settings.auth_configured:
        # Eksik yapılandırmayla çalışmaktansa kapalı kalmak güvenlidir.
        #
        # Mesaj kasıtlı olarak AYRINTILI: bu bir sunucu yapılandırma hatası,
        # kullanıcının parolasıyla ilgisi yok. Belirsiz bir mesaj yöneticiyi
        # boş yere parola denemeye iter. (Saldırgana bir şey vermiyoruz —
        # burada sızacak kullanıcı bilgisi zaten yok.)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Yonetici girisi yapilandirilmamis: " + "; ".join(settings.auth_config_problems),
        )

    kullanici_dogru = data.username == settings.admin_username
    parola_dogru = verify_password(data.password, settings.admin_password_hash)

    # İki kontrolü de HER ZAMAN çalıştırıyoruz (kısa devre yapmıyoruz).
    # `if kullanici_dogru and verify_password(...)` yazsaydık, yanlış kullanıcı
    # adında hash doğrulama hiç çalışmaz, yanıt belirgin şekilde hızlı gelirdi —
    # bu da kullanıcı adının yanlış olduğunu ele verirdi.
    if not (kullanici_dogru and parola_dogru):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kullanici adi veya parola hatali.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return TokenResponse(
        access_token=create_access_token(subject=data.username),
        expires_in=settings.jwt_expire_minutes * 60,
    )


def require_admin(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> str:
    """Korumalı endpoint'lerin bağımlılığı.

    Kullanımı:
        @router.post("", dependencies=[Depends(require_admin)])

    Token geçerliyse kullanıcı adını döner, değilse 401 fırlatır.
    Endpoint'in içine tek satır kontrol yazmana gerek kalmaz — unutma riski biter.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Kimlik dogrulama gerekli.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_access_token(credentials.credentials)
    if payload is None or not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Gecersiz veya suresi dolmus token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return str(payload["sub"])


class MeResponse(BaseModel):
    username: str


# require_admin'den SONRA tanımlı olmalı — Python dosyayı yukarıdan aşağı okur,
# bağımlılık olarak kullanılan fonksiyon o satırda tanımlanmış olmalıdır.
@router.get("/me", response_model=MeResponse)
def me(username: Annotated[str, Depends(require_admin)]) -> MeResponse:
    """Token geçerli mi? Geçerliyse kimin olduğunu söyler.

    Kullanım yeri: frontend'in `/api/revalidate` route handler'ı, kendisine
    gelen isteğin gerçekten yöneticiden geldiğini doğrulamak için buraya sorar.
    Panel de token'ın süresi dolmuşsa erkenden anlayabilir.

    Kendi başına hiçbir iş yapmaz; tek görevi "bu token geçerli mi" sorusuna
    ucuz bir cevap vermek.
    """
    return MeResponse(username=username)
