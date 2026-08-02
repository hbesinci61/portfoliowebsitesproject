# 01 — Mimari

## Paket Yapısı: özellik bazlı

```
backend/
├── app/
│   ├── main.py                  # FastAPI uygulaması, router'ları bağlar
│   ├── config.py                # Ayarlar (pydantic-settings, .env okur)
│   ├── database.py              # Engine, SessionLocal, Base, get_db()
│   ├── common/
│   │   ├── errors.py            # Uygulama istisnaları + handler'lar
│   │   └── pagination.py
│   ├── works/
│   │   ├── models.py            # SQLAlchemy tablosu (Work)
│   │   ├── enums.py             # Sector, WorkTag
│   │   ├── schemas.py           # Pydantic (WorkCreate, WorkResponse)
│   │   ├── repository.py        # Sorgular
│   │   ├── service.py           # İş kuralları
│   │   └── router.py            # HTTP endpoint'leri
│   └── contact/
│       ├── models.py
│       ├── schemas.py
│       ├── repository.py
│       ├── service.py
│       └── router.py
├── alembic/
│   └── versions/                # migration dosyaları
├── tests/
├── pyproject.toml
└── docker-compose.yml
```

**Neden özellik bazlı, `models/`, `routers/`, `services/` şeklinde değil?**
Bir özelliği değiştirirken tek klasörde kalırsın. Katman bazlı yapı küçük projelerde
masum görünür; büyüdükçe her değişiklik projenin dört bir yanına dağılır.

## Katman Sözleşmesi

Bağımlılık yönü **tek yönlü**, asla ters akmaz:

```
router  →  service  →  repository  →  DB
```

| Katman | Sorumluluğu | ASLA yapmaz |
|---|---|---|
| router | HTTP giriş/çıkış, status kodu, şema dönüşümü | İş kuralı barındırmaz, repository'ye dokunmaz |
| service | İş kuralları, transaction sınırı | HTTP tipi (`Request`, `HTTPException`) görmez |
| repository | Sorgu | İş kuralı içermez |

**Neden bu katı?** Service HTTP bilmezse aynı mantığı bir CLI komutundan, zamanlanmış
görevden veya testten çağırabilirsin. Router'a iş kuralı sızarsa o mantık sadece
HTTP üzerinden erişilebilir hale gelir ve test etmesi zorlaşır.

**Pratik kural:** `HTTPException` yalnızca `router.py` içinde geçer. Service kendi
istisnasını fırlatır (`WorkNotFound`), router onu HTTP'ye çevirir.

## Bağımlılık Enjeksiyonu

FastAPI'nin `Depends()` mekanizması kullanılır:

```python
@router.get("/works")
def list_works(sector: Sector, db: Session = Depends(get_db)):
    ...
```

**Neden global session değil?** `get_db()` her istek için yeni session açar ve
istek bitince kapatır. Global session kullanırsan istekler birbirinin
transaction'ını görür ve eşzamanlı isteklerde veri karışır.

## Transaction Sınırı

`commit()` **service katmanında** çağrılır — repository'de değil.

**Neden?** Bir iş operasyonu birden fazla repository çağrısı içerebilir; hepsinin
aynı transaction'da olması gerekir. Repository commit ederse "ya hepsi ya hiçbiri"
garantisi kırılır: ilki yazılır, ikincisi patlar, veri tutarsız kalır.

## Model Asla Dışarı Çıkmaz

Router **hiçbir zaman** SQLAlchemy `Work` nesnesini doğrudan döndürmez.
Pydantic şeması döner (`response_model=WorkResponse`).

**Neden?** Üç sebep:
1. Tabloya kolon eklediğinde API sözleşmen habersiz değişir — frontend kırılır.
2. Lazy-loading alanları serialize edilirken beklenmedik sorgu patlar
   (`DetachedInstanceError`).
3. Gizli alanlar (dahili not, IP adresi) yanlışlıkla public olur.

FastAPI'de `response_model` belirtmek bunu **zorunlu** kılar — belirt.

## Tip İpuçları Zorunlu

Her fonksiyon parametresi ve dönüş değeri tiplenir. FastAPI bunları sadece
dokümantasyon için değil, **çalışma zamanı doğrulaması** için kullanır:
`sector: Sector` yazarsan geçersiz değer gönderen istek otomatik 422 alır,
sen tek satır kontrol yazmadan.
