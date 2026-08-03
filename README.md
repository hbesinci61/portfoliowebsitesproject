# Portfolyo Sitesi

Yerel işletmeler (oteller, kafeler, butik konaklamalar) için web tasarımı yapan
bir serbest çalışanın portfolyo sitesi. Sektöre göre ayrılmış iş listesi,
iki dilli arayüz ve mesajları veritabanına kaydeden bir iletişim formu.

Tek depoda iki uygulama: **FastAPI** backend ve **Next.js** frontend.

```
websiteporfolios/
├── backend/    FastAPI + PostgreSQL  (REST API, yönetim uçları)
└── frontend/   Next.js + Tailwind    (public site + yönetim paneli)
```

---

## Neler var

**Public**
- Ana sayfa, 6 sektör sayfası, hakkımda, iletişim
- TR / EN dil geçişi, açık / koyu tema (tercih tarayıcıda saklanır)
- İletişim formu — mesaj veritabanına yazılır, IP başına dakikada 5 istek sınırı
- SEO: `sitemap.xml`, `robots.txt` ve paylaşım görseli otomatik üretilir.
  Site adresi koda gömülü değil; kendi alan adını bağladığında üçü de
  kendiliğinden güncellenir (`lib/site-url.ts`).

**Yönetim paneli** (`/admin`)
- JWT ile giriş; parola Argon2 ile hash'lenir
- İş ekleme / düzenleme / silme, taslak–yayında durumu
- Gelen mesajlar: duruma göre süzme, okundu / arşivlendi işaretleme

---

## Teknolojiler

| Katman | Seçim |
|---|---|
| Backend | Python 3.13, FastAPI, SQLAlchemy 2.0 (sync), Pydantic v2 |
| Veritabanı | PostgreSQL 16, Alembic ile migration |
| Frontend | Next.js 16 (App Router), React 19, Tailwind CSS v4 |
| Kimlik doğrulama | JWT (PyJWT) + Argon2 (pwdlib) |
| Test | pytest + Testcontainers (gerçek PostgreSQL'e karşı) |
| Araçlar | uv (paket yönetimi), Ruff (lint + format), ESLint |

---

## Tasarım kararları

Bu bölüm "neden böyle" sorularının cevabı. Kodun kendisi *ne* yaptığını
söyler; burada *niçin* öyle olduğu yazılı.

### Değişmeyen veri kodda, değişen veri veritabanında

6 sektör, tüm arayüz metinleri ve TR/EN çeviriler **veritabanında tutulmaz**;
`frontend/content/*.ts` içinde statik dururlar. Bunlar pratikte hiç değişmiyor.
Veritabanına koymak her sayfa yüklemesine bir ağ turu ekler, veritabanını
sitenin tek hata noktası yapar, git geçmişini kaybettirir ve metin düzenlemek
için admin panel yazmayı zorunlu kılar — karşılığında hiçbir şey kazandırmaz.

Veritabanında yalnızca gerçekten değişen iki şey var: **Work** (portfolyo işleri)
ve **ContactMessage** (form mesajları).

### Katmanlı mimari, tek yönlü bağımlılık

```
router  →  service  →  repository  →  veritabanı
```

`service` katmanı HTTP bilmez — içinde `HTTPException` geçmez. Böylece aynı iş
mantığı bir CLI komutundan, zamanlanmış görevden ya da testten çağrılabilir.
HTTP'ye çeviriyi yalnızca `router` yapar.

`commit()` service katmanındadır, repository'de değil: bir iş operasyonu birden
fazla repository çağrısı içerebilir ve hepsinin aynı transaction'da olması gerekir.

### Model asla dışarı çıkmaz

Router hiçbir zaman SQLAlchemy nesnesi döndürmez, Pydantic şeması döner. Aksi
halde tabloya kolon eklemek API sözleşmesini habersiz değiştirir, lazy-loading
alanları serialize edilirken beklenmedik sorgu patlar ve gizli alanlar
yanlışlıkla public olur.

Python `snake_case`, JavaScript `camelCase` kullanır; köprüyü Pydantic'in
alias mekanizması kurar — her iki taraf da kendi geleneğine sadık kalır.

### Etiketler metin değil, kod

Site iki dilli. Backend `"REZERVASYON"` gibi bir **enum kodu** döner, çevrilmiş
metin değil. Çeviri frontend'de `content/copy.ts` içinde yapılır. Böylece bir
etiketin yazımını değiştirmek backend deploy'u gerektirmez.

### Şema yönetimi Alembic ile, `create_all` ile değil

`Base.metadata.create_all()` yalnızca olmayan tabloyu yaratır; var olanı asla
değiştirmez. Kolon eklediğinde sessizce hiçbir şey yapmaz. Alembic'te her
değişiklik numaralı bir dosyadır — okunur, gözden geçirilir, geri alınabilir.

### Testler gerçek PostgreSQL'e karşı

SQLite ile PostgreSQL testi yapılmaz. SQLite farklı bir SQL lehçesi konuşur;
`timestamptz`, `ILIKE` ve enum davranışı farklıdır. Test yeşil yanar, prod
kırılır — en kötü senaryo. Testcontainers her oturumda Docker'da gerçek bir
PostgreSQL kaldırır.

### Sektör sayfaları önbelleğe alınmaz

Başlangıçta `revalidate: 300` ile önbelleğe alınıyorlardı. Sonuç: panelden
eklenen iş siteye 5 dakikaya kadar düşmüyordu ve "site bozuk" hissi veriyordu.
Bu ölçekte (indeksli tek bir `SELECT`, günde birkaç yüz istek) önbellek ölçülebilir
bir hız kazandırmıyordu. Kaldırıldı — erken optimizasyondu.

---

## Kurulum

**Gereksinimler:** Python 3.13+, Node.js 20+, Docker, [uv](https://docs.astral.sh/uv/)

### 1. Veritabanı

```bash
cd backend
docker compose up -d db          # PostgreSQL 16, port 5432
```

### 2. Backend

```bash
cd backend
cp .env.example .env

# Yönetici parolası ve token anahtarı üret, çıktıları .env'e yapıştır
uv run python -m app.cli hash-password
uv run python -m app.cli secret

uv run alembic upgrade head      # tabloları oluştur
uv run uvicorn app.main:app --reload
```

API: `http://localhost:8000` · Otomatik dokümantasyon: `http://localhost:8000/docs`

### 3. Frontend

```bash
cd frontend
cp .env.local.example .env.local
npm install
npm run dev
```

Site: `http://localhost:3000` · Panel: `http://localhost:3000/admin`

---

## Komutlar

**Backend**

```bash
uv run pytest                          # tüm testler
uv run pytest tests/test_works.py -v   # tek dosya
uv run ruff check . && uv run ruff format .
uv run alembic revision --autogenerate -m "aciklama"
uv run alembic upgrade head
```

> `--autogenerate` çıktısı gözden geçirilmeden uygulanmaz. Alembic modelle
> veritabanını karşılaştırıp tahmin yürütür; index ve constraint'leri kaçırabilir.

**Frontend**

```bash
npm run dev
npm run build
npx tsc --noEmit                       # tip kontrolü
npx eslint .
```

---

## Proje yapısı

```
backend/
├── app/
│   ├── main.py            FastAPI uygulaması, CORS, istisna çevirileri
│   ├── config.py          ayarlar (.env'den okunur)
│   ├── database.py        engine, session, get_db()
│   ├── common/            auth, security, rate limit, hatalar
│   ├── works/             model · şema · repository · service · router
│   └── contact/           model · şema · repository · service · router
├── alembic/versions/      migration dosyaları
└── tests/                 136 test

frontend/
├── app/                   sayfalar (App Router)
├── components/            layout · home · work · about · contact · admin · ui
├── content/               sektörler, metinler, site sabitleri (statik veri)
├── lib/                   API istemcisi, dil/tema tercihi
└── _design/               kaynak tasarım prototipi (referans)
```

---

## API

**Public**

| Metot | Yol |
|---|---|
| `GET` | `/api/v1/works?sector=OTELLER` |
| `POST` | `/api/v1/contact-messages` |
| `GET` | `/health` |

**Korumalı** — `Authorization: Bearer <token>`

| Metot | Yol |
|---|---|
| `POST` | `/api/v1/auth/login` |
| `GET` | `/api/v1/auth/me` |
| `GET` `POST` `PUT` `DELETE` | `/api/v1/admin/works` |
| `GET` `PATCH` | `/api/v1/admin/contact-messages` |

Tam ve güncel sözleşme `/docs` adresinde (FastAPI otomatik üretir).

---

## Güvenlik notları

- Parola düz metin saklanmaz; Argon2 ile hash'lenir. Hızlı algoritmalar
  (SHA-256 vb.) parola için uygun değildir — hız saldırganın işine yarar.
- Giriş hatası hangi alanın yanlış olduğunu söylemez; söylerse saldırgan önce
  geçerli kullanıcı adlarını tespit eder.
- Admin koruması router seviyesinde tanımlıdır, tek tek endpoint'lerde değil —
  yeni bir uç eklendiğinde korumasız kalması imkânsız olsun diye.
- `.env` commit edilmez. `ADMIN_PASSWORD_HASH` veya `JWT_SECRET` boşsa giriş
  ucu 503 döner, yani yapılandırılmadan admin açılmaz.
- Giriş ucu kaba kuvvete karşı sınırlıdır: IP başına 5 dakikada 5 **başarısız**
  deneme. Argon2'nin yavaşlığı tek başına yeterli değil — saldırgan paralel
  istekle onu aşar. Yalnızca başarısızlar sayılır, yoksa yönetici kendi
  paneline girdiği için kilitlenirdi.
- Aynı adres ikinci kez eklenemez (409). Engellenmeseydi sektör sayfasında
  aynı kart iki kez çıkardı.
- Otomatik dokümantasyon (`/docs`) yalnızca `DEBUG=true` iken açıktır. Bu bir
  güvenlik sınırı değil — uçlar zaten korumalı — ama saldırgana hazır bir
  API haritası vermemek ucuz bir önlem.
- Rate limiter sayacı **veritabanında** tutulur, bellekte değil. İlk sürüm
  bir Python sözlüğü kullanıyordu; serverless'ta her çağrı ayrı süreçte
  çalışabildiği için sayaç her seferinde sıfırlanıyor, yani sınır hiç
  uygulanmıyordu.
- IP adresi **ham hâliyle saklanmaz**, tuzlanmış SHA-256 hash'i saklanır.
  Rate limiting için IP'yi tanımak yeterli, bilmek gerekmiyor.
- `x-forwarded-for` başlığı istemci tarafından taklit edilebilir; sınır
  kararlı bir saldırganı değil, gürültüyü engellemek içindir.

---

## Deploy (Vercel + Neon)

Frontend ve backend ayrı iki Vercel projesi olarak **aynı depodan** yayınlanır;
veritabanı Neon'da durur. Her üçünün de ücretsiz katmanı bu proje için yeterli.

> Sıralama önemli: veritabanı → backend → frontend → CORS güncellemesi.
> Backend'in frontend adresini, frontend'in de backend adresini bilmesi
> gerekiyor; bu yüzden son adımda geri dönüp CORS'u güncelliyoruz.

### 1. Veritabanı — Neon

1. [neon.tech](https://neon.tech) üzerinde proje oluştur.
2. **Pooled** bağlantı adresini kopyala (içinde `-pooler` geçen).
   Havuzlanmamış adres serverless'ta bağlantı limitini doldurur.
3. Öneki `postgresql://` → `postgresql+psycopg://` olarak değiştir.

### 2. Şemayı oluştur

Migration'lar deploy sırasında otomatik çalışmaz — bilerek. Serverless'ta
aynı anda birden fazla örnek ayağa kalkabilir ve hepsi migration çalıştırmaya
kalkarsa yarışırlar. Şema değişiklikleri elle, kontrollü uygulanır:

```bash
cd backend
DATABASE_URL="postgresql+psycopg://...neon..." uv run alembic upgrade head
```

### 3. Backend — Vercel

Yeni proje → depoyu içe aktar → **Root Directory: `backend`**

Ortam değişkenleri:

| Anahtar | Değer |
|---|---|
| `DATABASE_URL` | Neon pooled adresi |
| `DEBUG` | `false` |
| `ADMIN_USERNAME` | seçtiğin kullanıcı adı |
| `ADMIN_PASSWORD_HASH` | `uv run python -m app.cli hash-password` çıktısı |
| `JWT_SECRET` | `uv run python -m app.cli secret` çıktısı |
| `CORS_ORIGINS` | şimdilik boş bırak, 5. adımda dolduracaksın |

> Geliştirme parolasını ve anahtarını prod'a taşıma; yenilerini üret.

Deploy sonrası `https://<backend>.vercel.app/health` adresi
`{"status":"ok"}` dönmeli.

### 4. Frontend — Vercel

Yeni proje → **aynı depo** → **Root Directory: `frontend`**

| Anahtar | Değer |
|---|---|
| `NEXT_PUBLIC_API_URL` | 3. adımdaki backend adresi |

`NEXT_PUBLIC_` öneki bu değerin tarayıcıya gönderileceği anlamına gelir —
buraya asla gizli anahtar yazma.

### 5. CORS'u kapat

Backend projesinde `CORS_ORIGINS` değerini frontend adresine ayarla
(`https://<frontend>.vercel.app`) ve backend'i yeniden deploy et.
Bu adım atlanırsa tarayıcı tüm API isteklerini engeller.

### Doğrulama

- `/health` → `{"status":"ok"}`
- Sektör sayfasında işler görünüyor
- `/admin` girişi çalışıyor
- İletişim formu 201 dönüyor, mesaj panelde beliriyor

---

## Lisans

Kişisel portfolyo projesi.
