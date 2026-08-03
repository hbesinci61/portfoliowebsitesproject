# Portfolio Backend

Next.js portfolyo sitesine veri sağlayan FastAPI REST API.
Repo yapısı: `websiteporfolios/{frontend,backend}` — burası `backend/`.

## 🔴 Talimat Biçimi (repo sahibinin açık isteği — her şeyden önce gelir)

Repo sahibi soyut anlatım istemiyor. Kullanıcının **kendi eliyle** yapacağı
her iş, birebir uygulanabilir mekanik adımlar hâlinde yazılır:

1. Adımlar numaralanır. Her adımda **tek bir eylem** olur:
   "şunu kopyala", "şuraya yapıştır", "şu düğmeye bas", "şunu bekle".
2. Tıklanacak yer **tam** yazılır: hangi adres (mümkünse doğrudan link),
   hangi sekme, hangi menü, hangi düğmenin adı.
3. Komutlar tek parça kod bloğunda, **olduğu gibi yapıştırılabilir** halde
   verilir. Dizin varsayılmaz — komut kendi dizinine kendisi geçer.
4. Bir çıktıdan bir şey kullanılacaksa hangi kısım olduğu açıkça söylenir.

**Yasak:** "şunu yapman gerekiyor" deyip nasıl yapılacağını atlamak; adımın
içine gerekçe serpiştirmek; kullanıcının hangi dizinde/sayfada olduğunu
varsaymak; birden fazla işi tek maddeye tıkmak.

Gerekçe gerekiyorsa **adımların altında, ayrı bir satırda, en fazla bir-iki
cümle**. `00-calisma-sekli.md`'deki öğretme modu geçerliliğini korur ama
sıralaması değişir: **önce uygulanabilir adımlar, sonra kısa açıklama.**

## ⚠️ Mevcut Durum

**Backend API + frontend + yönetim paneli çalışıyor** (136 backend testi geçiyor).
Yönetim paneli: `http://localhost:3000/admin` (giriş: `/admin/giris`).

**Canlıda (Vercel):** frontend `haktanwebportfolio.vercel.app`, backend
`backend-ten-psi-76.vercel.app`, veritabanı Neon'da. Deploy adımları kök
`README.md`'de.

Kalan bilinen eksik **tek şey içerik**: prod veritabanında hiç iş kaydı yok,
bu yüzden sektör sayfaları yer tutucu gösteriyor. Gerçek işler kapak
görselleriyle birlikte panelden girilecek.

PostgreSQL Docker'da çalışır; başlatmadan önce **Docker Desktop açık olmalı.**
DB'ye bağlanan hiçbir komutun çalıştığını varsayma, önce doğrula.

**Kimlik doğrulama:** Tek yöneticili. Kullanıcı tablosu yok; bilgiler `.env`'de
(`ADMIN_USERNAME`, `ADMIN_PASSWORD_HASH`, `JWT_SECRET`). `ADMIN_PASSWORD_HASH`
veya `JWT_SECRET` boşsa `/auth/login` **503 döner** — yani admin uçları
yapılandırılmadan açılmaz. Geliştirme parolası `.env` içinde yorumda yazılı.

**Not:** Proje başlangıçta Spring Boot ile kuruldu, sonra Python'a geçildi
(gerekçe: repo sahibi Python'da ilerliyor, proje ölçeği Java'nın avantajlarını
devreye sokmuyor). Java artıkları temizlendi.

## Stack

| Katman | Seçim | Gerekçe |
|---|---|---|
| Dil | Python 3.13 | — |
| Framework | FastAPI 0.141 | Tip ipuçlarından otomatik doğrulama + OpenAPI dokümanı üretir |
| ORM | SQLAlchemy 2.0 (**sync**) | Aşağıdaki nota bak |
| Şema/DTO | Pydantic v2 | FastAPI ile aynı tip sistemini paylaşır |
| DB | PostgreSQL 16 + psycopg 3 | — |
| Migration | Alembic | Şema versiyonlu ve geri alınabilir olsun diye |
| Paket yöneticisi | uv | pip'ten hızlı, kilit dosyası (`uv.lock`) üretir |
| Test | pytest + testcontainers | Gerçek Postgres'e karşı test |
| Lint/format | ruff | flake8 + black + isort'un tek araçta karşılığı |

**Neden async değil sync SQLAlchemy?** Async, eşzamanlı çok sayıda I/O beklemesi
olan sistemlerde kazandırır. Bu API günde birkaç yüz istek alacak — kazancı sıfır,
maliyeti gerçek: async session yönetimi, `greenlet` hataları, senkron kütüphane
çağırınca sessizce bloklama. FastAPI senkron endpoint'leri zaten thread havuzunda
çalıştırır. Trafik büyürse geçilir; şimdi gereksiz karmaşıklık.

## Komutlar

```bash
uv run uvicorn app.main:app --reload    # sunucuyu başlat (http://localhost:8000)
uv run pytest                            # tüm testler
uv run pytest tests/test_works.py -v     # tek dosya
uv run ruff check . && uv run ruff format .   # lint + format
uv run alembic upgrade head              # migration'ları uygula
uv run alembic revision -m "aciklama"    # yeni migration dosyası
docker compose up -d db                  # sadece PostgreSQL

uv run python -m app.cli hash-password   # admin parola hash'i üret
uv run python -m app.cli secret          # JWT imzalama anahtarı üret
```

`uv run` öneki sanal ortamı otomatik bulur — `activate` etmene gerek yok.

## API Dokümanı

FastAPI otomatik üretir, elle yazılmaz:
- `http://localhost:8000/docs` — Swagger UI, endpoint'leri tarayıcıdan deneyebilirsin
- `http://localhost:8000/openapi.json` — makine okunur sözleşme

## Domain

Kaynak: `../frontend/_design/` (Claude Design handoff — okundu ve analiz edildi).

İki bağımsız kaynak var, aralarında ilişki **yok** (kasıtlı):

- **Work** — portfolyodaki iş. Detay sayfası **yoktur**; kart tıklanınca canlı siteye
  yeni sekmede gider. Public'e `GET`, yazma korumalı.
- **ContactMessage** — iletişim formundan gelen mesaj. Public'e `POST`, okuma korumalı.

**Veritabanına girmeyenler** (bilinçli karar): sektörler, arayüz metinleri,
TR/EN çevirileri. Bunlar frontend'de `content/*.ts` içinde statik durur.

Alan detayları: `@.claude/rules/02-veritabani.md`

## Kurallar

Aşağıdaki dosyalar bu projenin bağlayıcı sözleşmesidir. Çelişki durumunda
daha spesifik olan kazanır (örn. 03-rest-api, 01-mimari'yi ezer).

@.claude/rules/00-calisma-sekli.md
@.claude/rules/01-mimari.md
@.claude/rules/02-veritabani.md
@.claude/rules/03-rest-api.md
@.claude/rules/04-test.md

## Bu Projeye Özgü Tuzaklar

- **Git deposunun kökü bir üst dizin.** Repo `websiteporfolios/`, burası değil —
  `git` komutları frontend'i de kapsar, `git status` çıktısında iki proje birden görünür.
- **`.claude/skills/` dizinine dokunma.** Orası `ui-ux-pro-max` paketine ait (frontend
  tasarımı için), backend ile ilgisi yok, elle düzenlenmemeli.
- **Tasarım kaynağı `../frontend/_design/`.** Prototip; `<x-dc>`/`sc-for` kendi runtime'ı,
  Next.js kodu değil. `support.js` üretilmiş runtime — okuma, düzenleme.
  API sözleşmesi tartışmalıysa `_design/NEXTJS-YAPISI.md` hakemdir.
- **Site TR/EN çift dilli.** Çeviri frontend'in işi; backend tek dilli veri döner
  (etiketler enum kodu olarak, metin olarak değil).
- **Frontend'deki `types/work.ts` bu API'nin aynası.** Buradaki şema değişirse
  o dosya da güncellenmeli, yoksa TypeScript yalan söyler.
- **Windows ortamı.** Kabuk komutları PowerShell ve Git Bash arasında farklılık gösterir.
