# 02 — Veritabanı & SQLAlchemy

## Şema Yönetimi: Alembic

`Base.metadata.create_all()` **prod'da kullanılmaz.**

**Neden?** `create_all` sadece olmayan tabloyu yaratır; var olanı asla değiştirmez.
Kolon eklediğinde sessizce hiçbir şey yapmaz ve "neden yeni alanım yok" diye
saatlerce ararsın. Alembic'te her değişiklik numaralı bir dosyadır — okunur,
gözden geçirilir, geri alınabilir.

```bash
uv run alembic revision --autogenerate -m "works tablosu"   # taslak üret
uv run alembic upgrade head                                  # uygula
uv run alembic downgrade -1                                  # bir adım geri
```

**`--autogenerate` çıktısı gözden geçirilmeden uygulanmaz.** Alembic modelle DB'yi
karşılaştırıp tahmin yürütür; index ve constraint'leri sık kaçırır, bazen
kolon silme üretir. Üretilen dosyayı **oku**, sonra çalıştır.

**Kural:** Uygulanmış bir migration dosyası **asla düzenlenmez**. Yeni revision yaz.

## Model Kuralları

- Tablo adları `snake_case` ve **çoğul** (`works`, `contact_messages`).
- SQLAlchemy 2.0 tipli sözdizimi kullanılır (`Mapped[...]` + `mapped_column`),
  eski `Column(...)` biçimi değil — tip denetleyici alanları görebilsin diye.
- ID: `int` + otomatik artan birincil anahtar.
- Para/ondalık gerekirse `Numeric` → `Decimal`; `float` **asla** (kayan nokta hatası).
- Tarih/saat: `DateTime(timezone=True)` ve **UTC**. Naive datetime saklanmaz —
  sunucu saat dilimi değişince veri anlamını yitirir.
- Zaman damgaları elle set edilmez:
  `server_default=func.now()` ve `onupdate=func.now()`.

```python
class Work(Base):
    __tablename__ = "works"

    id: Mapped[int] = mapped_column(primary_key=True)
    sector: Mapped[Sector] = mapped_column(Enum(Sector, native_enum=False))
    title: Mapped[str] = mapped_column(String(120))
    url: Mapped[str] = mapped_column(String(500))
    cover_url: Mapped[str | None] = mapped_column(String(500))
    ...
```

**`native_enum=False` neden?** Postgres'in kendi ENUM tipi kullanılırsa yeni bir
değer eklemek `ALTER TYPE` gerektirir ve bazı sürümlerde transaction içinde
çalışmaz. `VARCHAR + CHECK` olarak saklamak migration'ları basit tutar.

## Kapsam: Neyin DB'ye Girmediği

Tasarım analizinden çıkan bilinçli karar. Aşağıdakiler **veritabanında tutulmaz**,
frontend'de `content/*.ts` içinde statik kalır:

| Veri | Neden DB'de değil |
|---|---|
| 6 sektör (id, num, TR/EN başlık + açıklama) | Sabit liste, pratikte hiç değişmez |
| Arayüz metinleri (`copy.ts`) | Pazarlama metni; git'te versiyonlanması daha değerli |
| İlkeler, süreç adımları | Aynı gerekçe |
| TR/EN çevirileri | Çeviri bir sunum katmanı sorunudur |

**Gerekçe:** Bunları DB'ye koymak her sayfa yüklemesine ağ turu ekler, DB'yi
sitenin tek hata noktası yapar, git geçmişini kaybettirir ve metin düzenlemek için
admin panel yazmayı zorunlu kılar. Karşılığında hiçbir şey kazandırmaz —
çünkü değişmiyorlar. **Kural: değişmeyen veri koda, değişen veri veritabanına.**

## Tablolar

### `works`

Portfolyodaki iş. **Detay sayfası yok** — kart doğrudan canlı siteyi yeni sekmede açar.
Bu yüzden `slug`, `description` gibi alanlar yoktur; olsaydı hiçbir yerde
render edilmezdi.

| Kolon | Tip | Not |
|---|---|---|
| id | int PK | |
| sector | varchar(20) NOT NULL | enum: `OTELLER`, `KAFE_RESTORAN`, `KURUMSAL`, `PANSIYON_VILLA`, `WELLNESS`, `OZEL` |
| title | varchar(120) NOT NULL | özel isim ("Villa Ayana") — çevrilmez |
| url | varchar(500) NOT NULL | canlı site, `target="_blank"` |
| cover_url | varchar(500) NULL | kapak görseli, 16:10, 1600×1000 WebP |
| tag | varchar(20) NULL | enum: `REZERVASYON`, `MENU`, `KURUMSAL`, `RANDEVU`, `ETKINLIK` |
| year | smallint NULL | |
| display_order | int NOT NULL DEFAULT 0 | sektör içi manuel sıralama |
| published | bool NOT NULL DEFAULT false | hazır olmayan iş public API'de görünmez |
| created_at / updated_at | timestamptz NOT NULL | |

**`sector` neden ayrı tablo değil?** 6 değer sabit, kendi başına yönetilen bir varlık
değil ve ek alanı (başlık, açıklama) zaten frontend'de duruyor. Ayrı tabloya çekmek
her sorguya bir JOIN ekler, karşılığında hiçbir esneklik vermez.

**`tag` neden serbest metin değil enum?** Site çift dilli. Serbest metin olsaydı
her etiketi TR ve EN olarak iki kez girmen gerekirdi. Enum kodu tek; çevirisi
frontend'de durur. Backend metin değil **anlam** döner.

**`published` neden var?** Kapak görseli hazırlanmamış bir işi girip sonra
yayınlayabilmen için.

### `contact_messages`

Alanlar tasarımdaki formdan birebir alınmıştır (`_design` → İletişim sayfası):
Ad Soyad · E-posta · İşletme Adı · Mesaj.

| Kolon | Tip | Not |
|---|---|---|
| id | int PK | |
| name | varchar(100) NOT NULL | form: "Ad Soyad" |
| email | varchar(255) NOT NULL | `EmailStr` ile doğrulanır |
| business_name | varchar(150) NULL | form: "İşletme Adı" — opsiyonel |
| message | text NOT NULL | form: "Mesaj" |
| lang | varchar(2) NOT NULL DEFAULT 'tr' | `tr` / `en` |
| status | varchar(20) NOT NULL DEFAULT 'NEW' | enum: NEW / READ / ARCHIVED |
| created_at | timestamptz NOT NULL | |

**`lang` neden saklanıyor?** Mesaja hangi dilde cevap yazacağını bilmen için.
Formu İngilizce doldurana Türkçe dönmek kötü bir izlenim bırakır.

**`updated_at` neden yok?** Mesaj değişmez bir kayıt; sadece `status` güncellenir.

## İndeksler

Migration'da açıkça oluşturulur:
- `works(sector, published, display_order)` — sektör sayfasının tek sorgusu bu
- `contact_messages(created_at DESC)` — admin listesi
- `contact_messages(status)` — okunmamışları süzmek için

## N+1 Sorgu Tuzağı

İlişkili veri çekiliyorsa `selectinload()` veya `joinedload()` kullan.
Aksi halde 1 sorgu + N satır için N sorgu daha atılır.
Geliştirirken `create_engine(..., echo=True)` ile üretilen SQL'i gör.
