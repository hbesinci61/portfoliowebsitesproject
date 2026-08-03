# 03 — REST API Sözleşmesi

## Adresleme

- Taban yol: `/api/v1`
- Kaynak adları **çoğul ve isim**: `/api/v1/works` — fiil kullanılmaz
  (`/getWorks` ❌). Fiili HTTP metodu taşır.

## Endpoint Listesi

### Public (kimlik doğrulama yok)
| Metot | Yol | Döner |
|---|---|---|
| GET | `/api/v1/works?sector=OTELLER` | `list[WorkResponse]` — sadece `published=true` |
| POST | `/api/v1/contact-messages` | `201 Created`, gövde yok |
| GET | `/health` | `{"status": "ok"}` — izleme için |

### Kimlik doğrulama
| Metot | Yol | Döner |
|---|---|---|
| POST | `/api/v1/auth/login` | `TokenResponse` — 401 hatalı bilgide, 503 yapılandırılmamışsa |

### Admin (korumalı — `Authorization: Bearer <token>`)
| Metot | Yol | Döner |
|---|---|---|
| GET | `/api/v1/admin/works?sector=` | `list[WorkAdminResponse]` — taslaklar dahil |
| POST | `/api/v1/admin/works` | `201` + `Location` header |
| PUT | `/api/v1/admin/works/{id}` | `200` |
| DELETE | `/api/v1/admin/works/{id}` | `204 No Content` |
| GET | `/api/v1/admin/contact-messages` | `list[ContactMessageResponse]` |
| PATCH | `/api/v1/admin/contact-messages/{id}/status` | `200` |

**Koruma nasıl uygulanır?** `Depends(require_admin)` **router seviyesinde**
tanımlanır, tek tek endpoint'lerde değil:

```python
router = APIRouter(prefix="...", dependencies=[Depends(require_admin)])
```

**Neden?** Bu router'a eklenen her yeni endpoint otomatik korunur. Tek tek
yazsaydık birini unutmak an meselesiydi ve unutulan uç sessizce herkese
açık kalırdı — fark edilmesi çok zor bir güvenlik açığı.

**İş listelerinde neden sayfalama yok?** Ne public'te ne admin'de var — ikisi de
sektör sektör listeliyor ve bir sektörde en fazla birkaç düzine iş olacak.
Sayfalama burada kullanılmayan karmaşıklık olurdu.

Sayfalama **yalnızca mesaj listesinde** var (`/admin/contact-messages`): mesajlar
tek bir yığın halinde birikir ve sayıları sınırsızdır.

**Neden `GET /works/{id}` yok?** Tasarımda iş detay sayfası yok — kart doğrudan
canlı siteye gidiyor. Kullanılmayan endpoint yazılmaz.

## Status Kodları

| Durum | Kod |
|---|---|
| Başarılı okuma | 200 |
| Kayıt oluşturuldu | 201 + `Location` header |
| Başarılı, gövde yok | 204 |
| Doğrulama hatası (FastAPI otomatik) | 422 |
| İş kuralı ihlali | 400 |
| Kimlik yok/geçersiz | 401 |
| Yetki yok | 403 |
| Kayıt yok | 404 |
| Çakışma (aynı URL ikinci kez) | 409 |
| Beklenmeyen hata | 500 |

**En sık hata:** her şeye 200 dönüp gövdede `{"success": false}` yazmak.
Bunu yapma — istemci, proxy ve izleme araçları status koduna bakar.

**422 neden 400 değil?** FastAPI, Pydantic doğrulaması başarısız olunca otomatik
422 döner. Bu FastAPI'nin varsayılanıdır, değiştirmeye çalışma; frontend
`lib/api.ts` bu kodu bilir.

## Şema Kuralları

- Request ve Response **ayrı** sınıflardır. Tek şema paylaşılmaz —
  istemcinin `id`/`created_at` göndermesini istemezsin.
- Response şemalarında `model_config = ConfigDict(from_attributes=True)` bulunur,
  böylece SQLAlchemy nesnesinden doğrudan üretilebilir.
- Router'da `response_model=` **her zaman** belirtilir.

```python
class WorkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sector: Sector
    title: str
    url: str
    cover_url: str | None
    tag: WorkTag | None
    year: int | None
```

**Enum'lar JSON'a ne olarak gider?** Kod olarak (`"REZERVASYON"`), çevrilmiş metin
olarak değil. Frontend `copy.ts` üzerinden TR/EN karşılığını basar.
Backend'in dil bilmesi gerekmez — bilseydi her metin değişikliği backend
deploy'u gerektirirdi.

## Doğrulama

Pydantic alan kısıtlarıyla yapılır; elle `if` yazılmaz:

```python
class ContactMessageCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    business_name: str | None = Field(default=None, max_length=150)
    message: str = Field(min_length=1, max_length=5000)
    lang: Literal["tr", "en"] = "tr"
```

**Neden modelde değil şemada?** Doğrulama bir *giriş* kuralıdır; veri sisteme
girerken, kaynağa en yakın yerde uygulanmalı. DB constraint'ine bıraktığında hata
commit anında patlar ve mesajı kullanıcıya gösterilemeyecek kadar teknik olur.

> `EmailStr` için `email-validator` paketi gerekir: `uv add "pydantic[email]"`

## Hata Formatı

Tüm hatalar tek noktadan, **RFC 9457 Problem Details** biçiminde döner.
`app/common/errors.py` içinde exception handler'lar tanımlıdır.

```json
{
  "type": "about:blank",
  "title": "Validation failed",
  "status": 422,
  "detail": "email: geçerli bir e-posta adresi olmalı",
  "instance": "/api/v1/contact-messages"
}
```

**Kural:** İstisna mesajı asla ham traceback veya SQL içermez — bilgi sızdırır.
Detayı logla, istemciye özet dön. Prod'da `debug=False`.

## Sayfalama

Sadece **mesaj listesinde** (`GET /api/v1/admin/contact-messages`): `?page=1&size=20`
Varsayılan `size` **20**, üst sınır **100** (`Query(default=20, le=100)`).

**Neden sınır?** `size=1000000` gönderen bir istemci tüm tabloyu belleğe çeker.

**İş listelerinde neden yok?** Hem public hem admin tarafı sektöre göre
listeliyor; bir sektörde en fazla birkaç düzine iş olacak. Sayfalama orada
kullanılmayan karmaşıklık olurdu — mesajlar ise sınırsız birikir, fark bu.

## CORS

Next.js farklı porttan (`localhost:3000`) çağırır, tarayıcı bunu engeller.
İzinli origin listesi ayarlardan okunur — kodda sabit yazılmaz, `*` **kullanılmaz**.

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,   # .env'den
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**`allow_origins=["*"]` neden yasak?** Kimlik doğrulama eklendiğinde herhangi bir
sitenin kullanıcının oturumuyla API'ne istek atmasına izin verir.

## Genel Güvenlik Notları

- İletişim formu **rate-limit**'lenir (spam): IP başına dakikada 5 mesaj.
  Sayaç **veritabanında** tutulur — bellekte tutulamaz, çünkü serverless'ta
  her çağrı ayrı süreçte çalışabilir ve sayaç sıfırlanır.
- **Giriş ucu da rate-limit'lenir** (kaba kuvvet): IP başına 5 dakikada 5
  **başarısız** deneme (`login_guard.py`, `login_attempts` tablosu). Argon2'nin
  yavaşlığı tek başına yeterli değildir; saldırgan paralel istekle onu aşar.
  Yalnızca başarısızlar sayılır — başarılıları da saymak yöneticiyi kendi
  paneline girdiği için kilitlerdi. Sınır kontrolü parola doğrulamasından
  **önce** yapılır, yoksa sınırın engellemek istediği yükü sınırın kendisi üretir.
- **Aynı URL ikinci kez eklenemez** → 409 (`ConflictError`). Engellenmezse
  sektör sayfasında aynı kart iki kez çıkar.
- IP **ham saklanmaz**, tuzlanmış hash'i saklanır (`ip_hash`). Rate limiting
  için tanımak yeterli, bilmek gerekmiyor — gereksiz kişisel veri tutma.
- Gelen `message` içeriği HTML olarak render edilecekse frontend'te escape edilir;
  backend ham metni saklar.
- Gizli değerler (`DATABASE_URL`, anahtarlar) `.env` dosyasında durur ve `.env`
  **asla** commit edilmez — `.env.example` commit edilir.
- Parola **asla düz metin saklanmaz**; Argon2 ile hash'lenir. Hash için SHA-256
  gibi hızlı algoritmalar kullanılmaz — hızlı olmaları saldırganın saniyede
  milyarlarca deneme yapmasını sağlar.
- Giriş hatası mesajı **hangi alanın yanlış olduğunu söylemez**. Söylerse
  saldırgan önce geçerli kullanıcı adlarını tespit eder (user enumeration).
- JWT **şifreli değil, imzalıdır** — içeriğini herkes okuyabilir. Token'a
  gizli bilgi konmaz.
- Yeni bir admin endpoint'i eklerken korumanın router seviyesinde olduğunu
  doğrula; `tests/test_auth.py::TestKorumaliUclar` listesine de ekle.
