# Panelden Kapak Yükleme — Uygulama Planı

> **Ajanlar için:** Bu plan görev görev uygulanır. Adımlar `- [ ]` kutucuk
> biçiminde; her görev bağımsız olarak doğrulanabilir bir çıktı üretir.

**Hedef:** Yönetim panelinden görsel veya video seçip kaydedince kapağın
sitede görünmesi.

**Mimari:** Dosya tarayıcıdan **doğrudan** Vercel Blob'a yüklenir. Next.js
route handler yalnızca yetki doğrulayıp tek kullanımlık, tip ve boyut sınırlı
bir yükleme jetonu üretir. Dönen kalıcı adres forma yazılır ve mevcut
kaydetme akışıyla `works.cover_url` alanına gider.

**Teknoloji:** Next.js 16 (App Router), `@vercel/blob`, mevcut FastAPI
backend'i (`/api/v1/auth/me`) yetki kaynağı olarak.

**Tasarım dokümanı:** `docs/superpowers/specs/2026-08-04-kapak-yukleme-design.md`

## Global Kısıtlar

- **Backend'e ve veritabanına dokunulmaz.** Yeni uç, yeni şema, migration yok.
  `works.cover_url` zaten adres tutuyor.
- **Frontend'de test koşucusu yok** ve bu iş için kurulmuyor (spec kararı).
  Her görevin doğrulaması: `npx tsc --noEmit` + `npx eslint .` + belirtilen
  elle kontrol. "Test geçti" denmez, komut çalıştırılır ve çıktısı gösterilir.
- Yorumlar ve arayüz metinleri **Türkçe**, kod tanımlayıcıları mevcut dosyaların
  karışık düzenini izler (`gorselHatali`, `coverUrl` gibi).
- İzinli tipler: görsel `image/jpeg`, `image/png`, `image/webp` — en fazla
  **5 MB**; video `video/mp4`, `video/webm` — en fazla **20 MB**.
- Sınırlar **sunucuda** zorlanır. Tarayıcıdaki `accept` yalnızca kolaylıktır.
- Blob deposu **Public**, istemci çağrısında `access: "public"`.
- Ruff/ESLint uyarısı bırakılmaz; `npm run build` hatasız geçmelidir.

---

### Görev 1: `videoMu()` yardımcısı ve paket kurulumu

**Dosyalar:**
- Oluştur: `frontend/lib/medya.ts`
- Değiştir: `frontend/package.json` (bağımlılık eklenir)

**Arayüzler:**
- Üretir: `videoMu(url: string | null | undefined): boolean` — sonraki
  görevlerde hem route handler hem `WorkCard` bunu kullanır.

- [ ] **Adım 1: Paketi kur**

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\frontend"
npm install @vercel/blob
```

- [ ] **Adım 2: Yardımcı dosyayı oluştur**

`frontend/lib/medya.ts`:

```ts
/**
 * Kapak dosyası görsel mi video mu?
 *
 * Ayrımı UZANTIDAN yapıyoruz, veritabanında ayrı bir kolon tutmuyoruz.
 * Tek bir bilgi için migration + Pydantic şeması + frontend tipi + panel
 * alanı güncellemek gerekirdi; uzantıya bakmak bunun çok altında bir maliyet
 * ve geri dönüşü ucuz — gerekirse sonra kolona çevrilir.
 *
 * Vercel Blob adresleri dosya adını (dolayısıyla uzantıyı) koruduğu için bu
 * güvenli. Elle girilen dış adreslerde uzantı yoksa görsel varsayılır; kart
 * zaten yükleme hatasında yer tutucuya düşüyor.
 */
const VIDEO_UZANTILARI = [".mp4", ".webm"];

export function videoMu(url: string | null | undefined): boolean {
  if (!url) return false;

  // Sorgu ve çapa kısmı atılır: ".mp4?v=2" da video sayılmalı.
  const yol = url.split("?")[0].split("#")[0].toLowerCase();

  return VIDEO_UZANTILARI.some((uzanti) => yol.endsWith(uzanti));
}
```

- [ ] **Adım 3: Tip kontrolü ve lint**

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\frontend"
npx tsc --noEmit && npx eslint .
```

Beklenen: ikisi de çıktı vermeden biter (çıkış kodu 0).

- [ ] **Adım 4: Doğrulamanın nerede yapılacağını not et**

Bu fonksiyonun **çalışma zamanı doğrulaması burada yapılmıyor**, çünkü
frontend'de test koşucusu yok (spec kararı) ve tek bir saf fonksiyon için
koşucu kurmak kapsam dışı.

Davranışı Görev 6'daki uçtan uca kontrol kanıtlıyor: `.webp` yüklenince kart
`<img>`, `.mp4` yüklenince `<video>` basıyor. İkisi de görülmeden bu iş
"çalışıyor" sayılmaz.

Şimdilik tek doğrulama tip kontrolü (Adım 3).

- [ ] **Adım 5: Commit**

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios"
git add frontend/lib/medya.ts frontend/package.json frontend/package-lock.json
git commit -m "Kapak yukleme 1/5: videoMu yardimcisi ve @vercel/blob paketi"
```

---

### Görev 2: Blob deposu ve yükleme jetonu ucu

**Dosyalar:**
- Oluştur: `frontend/app/api/kapak-yukle/route.ts`

**Arayüzler:**
- Tüketir: `videoMu()` (Görev 1)
- Üretir: `POST /api/kapak-yukle` — `@vercel/blob/client` içindeki `upload()`
  fonksiyonunun `handleUploadUrl` olarak çağıracağı uç. Yönetici jetonu
  `clientPayload` içinde düz metin olarak gelir.

- [ ] **Adım 1: Vercel'de Blob deposu oluştur** (kullanıcı yapar)

1. Şu adresi aç: https://vercel.com/hbesinci6161-8434s-projects/frontend/stores
2. **Create Database**'e bas.
3. **Blob**'u seç, **Continue**'ya bas.
4. Erişim olarak **Public**'i seç.
5. Depo adına `kapaklar` yaz.
6. **Create a new Blob store**'a bas.
7. Ortam listesinde **Production**, **Preview** ve **Development** üçünün de
   işaretli olduğundan emin ol, kaydet.

Depo **frontend** projesine bağlanır, çünkü yükleme ucu Next.js tarafında.
`Development` işaretlenmezse bir sonraki adımdaki `vercel env pull` jetonu
çekemez.

- [ ] **Adım 2: Jetonu yerele çek** (kullanıcı yapar)

```powershell
Set-Location "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\frontend"
npx vercel env pull
```

Beklenen: `.env.local` dosyasına `BLOB_READ_WRITE_TOKEN` satırı eklenir.
Kontrol:

```powershell
Select-String -Path "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\frontend\.env.local" -Pattern "BLOB_READ_WRITE_TOKEN" -SimpleMatch | ForEach-Object { "BLOB_READ_WRITE_TOKEN bulundu" }
```

- [ ] **Adım 3: Route handler'ı yaz**

`frontend/app/api/kapak-yukle/route.ts`:

```ts
import { handleUpload, type HandleUploadBody } from "@vercel/blob/client";
import { NextResponse } from "next/server";

import { videoMu } from "@/lib/medya";

/**
 * Kapak yükleme jetonu üretir.
 *
 * DOSYA BURADAN GEÇMEZ. Tarayıcı dosyayı doğrudan Vercel Blob'a yükler; bu uç
 * yalnızca "bu kişi yönetici mi" sorusuna bakıp tek kullanımlık bir jeton
 * verir. Sebebi teknik: Vercel'de sunucudan geçen isteğin gövde sınırı
 * ~4.5 MB, yani video bu yoldan geçemezdi.
 *
 * YETKİ KONTROLÜ ŞART. Atlanırsa bu uç herkese açık bir yükleme kapısı olur
 * ve depoyu isteyen doldurur. Kimliği kendimiz doğrulamıyoruz: elimizdeki
 * jetonu backend'in /auth/me ucuna sorup cevabına bakıyoruz — kimlik mantığı
 * tek yerde kalsın diye.
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

const GORSEL_TIPLERI = ["image/jpeg", "image/png", "image/webp"];
const VIDEO_TIPLERI = ["video/mp4", "video/webm"];

const GORSEL_SINIRI = 5 * 1024 * 1024; // 5 MB
const VIDEO_SINIRI = 20 * 1024 * 1024; // 20 MB

async function yoneticiMi(token: string): Promise<boolean> {
  if (!token) return false;

  try {
    const cevap = await fetch(`${API_URL}/api/v1/auth/me`, {
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store",
    });
    return cevap.ok;
  } catch {
    // Backend'e ulaşılamıyorsa yüklemeye izin VERMİYORUZ. Şüphede kalınca
    // kapıyı açık bırakmak, kapalı bırakmaktan çok daha pahalıya patlar.
    return false;
  }
}

export async function POST(request: Request): Promise<NextResponse> {
  const body = (await request.json()) as HandleUploadBody;

  try {
    const cevap = await handleUpload({
      body,
      request,
      onBeforeGenerateToken: async (pathname, clientPayload) => {
        if (!(await yoneticiMi(clientPayload ?? ""))) {
          throw new Error("Bu islem icin yonetici girisi gerekiyor.");
        }

        // Sınır dosya adının uzantısına göre seçilir: video daha büyük
        // olabilir ama görselin 20 MB olmasına gerek yok.
        const video = videoMu(pathname);

        return {
          allowedContentTypes: video ? VIDEO_TIPLERI : GORSEL_TIPLERI,
          maximumSizeInBytes: video ? VIDEO_SINIRI : GORSEL_SINIRI,
          // Aynı adla ikinci dosya yüklendiğinde öncekini ezmemesi için.
          addRandomSuffix: true,
        };
      },
      onUploadCompleted: async () => {
        // Kullanılmıyor: adresi zaten tarayıcı alıyor ve formla kaydediyoruz.
        // Kullansaydık yerelde hiç çalışmazdı — Vercel localhost'a istek atamaz,
        // tünel (ngrok) kurmak gerekirdi.
      },
    });

    return NextResponse.json(cevap);
  } catch (error) {
    return NextResponse.json(
      { error: (error as Error).message },
      { status: 400 },
    );
  }
}
```

- [ ] **Adım 4: Tip kontrolü ve lint**

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\frontend"
npx tsc --noEmit && npx eslint .
```

Beklenen: ikisi de temiz.

- [ ] **Adım 5: Ucun yetkisiz isteği reddettiğini doğrula**

Bir terminalde sunucuyu başlat:

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\frontend"
npm run dev
```

Başka bir terminalde:

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST http://localhost:3000/api/kapak-yukle \
  -H "Content-Type: application/json" -d '{}'
```

Beklenen: **400**. (200 dönerse uç herkese açık demektir — devam etme.)

- [ ] **Adım 6: Commit**

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios"
git add frontend/app/api/kapak-yukle/route.ts
git commit -m "Kapak yukleme 2/5: yetki kontrollu yukleme jetonu ucu"
```

---

### Görev 3: Yükleme bileşeni

**Dosyalar:**
- Oluştur: `frontend/components/admin/KapakYukle.tsx`

**Arayüzler:**
- Tüketir: `videoMu()` (Görev 1), `POST /api/kapak-yukle` (Görev 2),
  `getToken()` (`lib/adminApi.ts`, mevcut)
- Üretir: `<KapakYukle deger={string | null} onDegisti={(url: string | null) => void} />`

- [ ] **Adım 1: Bileşeni yaz**

`frontend/components/admin/KapakYukle.tsx`:

```tsx
"use client";

import { upload } from "@vercel/blob/client";
import { useRef, useState } from "react";

import { getToken } from "@/lib/adminApi";
import { videoMu } from "@/lib/medya";

/**
 * Kapak dosyası seçme ve yükleme alanı.
 *
 * Dosya sunucudan GEÇMEZ, doğrudan Vercel Blob'a gider (bkz.
 * app/api/kapak-yukle/route.ts). Buradaki tek iş: dosyayı seçtirmek,
 * ilerlemeyi göstermek ve dönen adresi forma bildirmek.
 *
 * Yönetici jetonu `clientPayload` ile gönderiliyor. Tarayıcıda tuttuğumuz
 * jeton sessionStorage'da; çerez olmadığı için istek kendiliğinden kimlik
 * taşımıyor, açıkça göndermek gerekiyor.
 */

const IZINLI = "image/jpeg,image/png,image/webp,video/mp4,video/webm";

const LABEL =
  "mb-1.5 block font-mono text-[10px] uppercase tracking-[0.14em] text-ink4";

export function KapakYukle({
  deger,
  onDegisti,
}: {
  deger: string | null;
  onDegisti: (url: string | null) => void;
}) {
  const girdiRef = useRef<HTMLInputElement>(null);
  const [yuzde, setYuzde] = useState<number | null>(null);
  const [hata, setHata] = useState<string | null>(null);

  async function dosyaSecildi(e: React.ChangeEvent<HTMLInputElement>) {
    const dosya = e.target.files?.[0];
    if (!dosya) return;

    setHata(null);
    setYuzde(0);

    try {
      const blob = await upload(dosya.name, dosya, {
        access: "public",
        handleUploadUrl: "/api/kapak-yukle",
        clientPayload: getToken() ?? "",
        onUploadProgress: ({ percentage }) => setYuzde(percentage),
      });

      onDegisti(blob.url);
    } catch (error) {
      setHata(error instanceof Error ? error.message : "Yüklenemedi.");
    } finally {
      setYuzde(null);
      // Aynı dosyayı ikinci kez seçebilmek için: değer aynı kalırsa
      // change olayı hiç tetiklenmez.
      if (girdiRef.current) girdiRef.current.value = "";
    }
  }

  const yukleniyor = yuzde !== null;

  return (
    <div className="sm:col-span-2">
      <span className={LABEL}>Kapak (görsel veya video)</span>

      <div className="flex flex-wrap items-center gap-4">
        <input
          ref={girdiRef}
          type="file"
          accept={IZINLI}
          disabled={yukleniyor}
          onChange={dosyaSecildi}
          className="max-w-full text-[13px] file:mr-3 file:cursor-pointer file:rounded-full file:border file:border-line3 file:bg-transparent file:px-4 file:py-2 file:text-[13px] hover:file:border-ink"
        />

        {yukleniyor && (
          <span aria-live="polite" className="font-mono text-[11px] text-ink4">
            Yükleniyor… %{yuzde}
          </span>
        )}

        {deger && !yukleniyor && (
          <button
            type="button"
            onClick={() => onDegisti(null)}
            className="cursor-pointer font-mono text-[11px] text-ink4 underline hover:text-ink"
          >
            kapağı kaldır
          </button>
        )}
      </div>

      {hata && (
        <p aria-live="polite" className="mt-2 font-mono text-[11px] text-accent">
          {hata}
        </p>
      )}

      {deger && (
        <div className="mt-3 w-[220px] overflow-hidden border border-line">
          {videoMu(deger) ? (
            <video
              src={deger}
              muted
              playsInline
              loop
              autoPlay
              className="block aspect-[16/10] w-full object-cover"
            />
          ) : (
            // eslint-disable-next-line @next/next/no-img-element
            <img
              src={deger}
              alt="Kapak önizlemesi"
              className="block aspect-[16/10] w-full object-cover"
            />
          )}
        </div>
      )}
    </div>
  );
}
```

- [ ] **Adım 2: Tip kontrolü ve lint**

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\frontend"
npx tsc --noEmit && npx eslint .
```

Beklenen: ikisi de temiz. (Bileşen henüz hiçbir yerde kullanılmıyor; bu
adımda yalnızca derlendiğini doğruluyoruz.)

- [ ] **Adım 3: Commit**

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios"
git add frontend/components/admin/KapakYukle.tsx
git commit -m "Kapak yukleme 3/5: dosya secme ve yukleme bileseni"
```

---

### Görev 4: Formu yükleyiciye bağla

**Dosyalar:**
- Değiştir: `frontend/components/admin/WorkForm.tsx` (kapak alanı,
  "Kapak görseli yolu" etiketli `<label>` bloğu)

**Arayüzler:**
- Tüketir: `<KapakYukle />` (Görev 3)

- [ ] **Adım 1: Import ekle**

`frontend/components/admin/WorkForm.tsx` dosyasının import bloğuna:

```tsx
import { KapakYukle } from "@/components/admin/KapakYukle";
```

- [ ] **Adım 2: Kapak alanını değiştir**

Şu blok:

```tsx
      <label>
        <span className={LABEL}>Kapak görseli yolu</span>
        <input
          value={form.coverUrl ?? ""}
          onChange={(e) =>
            setForm({ ...form, coverUrl: e.target.value || null })
          }
          placeholder="/work/oteller-01.webp"
          className={INPUT}
        />
      </label>
```

şununla değiştirilir:

```tsx
      <KapakYukle
        deger={form.coverUrl}
        onDegisti={(url) => setForm({ ...form, coverUrl: url })}
      />

      <label className="sm:col-span-2">
        <span className={LABEL}>…veya adresi elle gir</span>
        <input
          value={form.coverUrl ?? ""}
          onChange={(e) =>
            setForm({ ...form, coverUrl: e.target.value || null })
          }
          placeholder="https://… veya /work/oteller-01.webp"
          className={INPUT}
        />
        {/* Elle giriş KALIYOR: dosyası elde olmayan, başka bir yerde barınan
            bir kapak kullanmak isteyebilirsin. Yükleyici asıl yol, bu kaçış
            yolu — ikisi de aynı alana yazıyor. */}
      </label>
```

- [ ] **Adım 3: Tip kontrolü, lint ve derleme**

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\frontend"
npx tsc --noEmit && npx eslint . && npm run build
```

Beklenen: üçü de hatasız.

- [ ] **Adım 4: Panelde elle doğrula**

1. `npm run dev` çalışır durumda olsun.
2. Tarayıcıda aç: `http://localhost:3000/admin/giris`
3. Giriş yap.
4. **İşler** sekmesinde **Yeni iş**'e bas.
5. Kapak alanında **Dosya Seç**'e basıp 5 MB altı bir `.webp` seç.
6. Beklenen: "Yükleniyor… %N" görünür, sonra altta önizleme belirir ve
   "…veya adresi elle gir" kutusuna `https://...blob.vercel-storage.com/...`
   adresi düşer.

- [ ] **Adım 5: Commit**

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios"
git add frontend/components/admin/WorkForm.tsx
git commit -m "Kapak yukleme 4/5: formda dosya yukleyici"
```

---

### Görev 5: Kartta video desteği

**Dosyalar:**
- Değiştir: `frontend/components/work/WorkCard.tsx:45-56` (görsel basan blok)

**Arayüzler:**
- Tüketir: `videoMu()` (Görev 1)

- [ ] **Adım 1: Import ekle**

`frontend/components/work/WorkCard.tsx` import bloğuna:

```tsx
import { videoMu } from "@/lib/medya";
```

- [ ] **Adım 2: Görsel/video dalını yaz**

`const gorselVar = ...` satırının hemen altına:

```tsx
  const video = videoMu(work.coverUrl);
```

Sonra şu blok:

```tsx
        {gorselVar ? (
          // next/image yerine <img>: kapak görselleri backend'den gelen serbest
          // URL'ler. next/image için her alan adının next.config.ts'te izinli
          // olması gerekir; hangi alan adlarının kullanılacağı henüz belli değil.
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={work.coverUrl ?? ""}
            alt={`${work.title} — web sitesi`}
            loading="lazy"
            onError={() => setGorselHatali(true)}
            className="size-full object-cover transition-transform duration-[900ms] ease-[cubic-bezier(.2,.7,.2,1)] group-hover:scale-[1.03]"
          />
        ) : (
```

şununla değiştirilir:

```tsx
        {gorselVar && video ? (
          // Sessiz + satır içi oynatma ZORUNLU: tarayıcılar sesli otomatik
          // oynatmayı zaten engelliyor, engellenince kart boş kalırdı.
          // preload="metadata": tüm videoyu peşinen indirmez — otomatik oynayan
          // kapak her ziyaretçide yeniden iniyor, trafik hızla birikiyor.
          <video
            src={work.coverUrl ?? ""}
            muted
            playsInline
            loop
            autoPlay
            preload="metadata"
            aria-label={`${work.title} — web sitesi`}
            onError={() => setGorselHatali(true)}
            className="size-full object-cover transition-transform duration-[900ms] ease-[cubic-bezier(.2,.7,.2,1)] group-hover:scale-[1.03]"
            ref={(el) => {
              // prefers-reduced-motion: oynatmayı CSS ile durduramayız
              // (animation-play-state videoyu etkilemez), JS ile kesmek
              // gerekiyor. Hareket hassasiyeti olan ziyaretçi için bu bir
              // erişilebilirlik gereği, tercih değil.
              if (
                el &&
                window.matchMedia("(prefers-reduced-motion: reduce)").matches
              ) {
                el.autoplay = false;
                el.pause();
              }
            }}
          />
        ) : gorselVar ? (
          // next/image yerine <img>: kapak görselleri backend'den gelen serbest
          // URL'ler. next/image için her alan adının next.config.ts'te izinli
          // olması gerekir; hangi alan adlarının kullanılacağı henüz belli değil.
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={work.coverUrl ?? ""}
            alt={`${work.title} — web sitesi`}
            loading="lazy"
            onError={() => setGorselHatali(true)}
            className="size-full object-cover transition-transform duration-[900ms] ease-[cubic-bezier(.2,.7,.2,1)] group-hover:scale-[1.03]"
          />
        ) : (
```

- [ ] **Adım 3: Tip kontrolü, lint ve derleme**

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\frontend"
npx tsc --noEmit && npx eslint . && npm run build
```

Beklenen: üçü de hatasız.

- [ ] **Adım 4: Commit**

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios"
git add frontend/components/work/WorkCard.tsx
git commit -m "Kapak yukleme 5/5: kartta video destegi"
```

---

### Görev 6: Uçtan uca doğrulama ve yayın

**Dosyalar:** yok (doğrulama ve deploy)

- [ ] **Adım 1: Yerelde tam akışı geç**

Backend ve frontend çalışır durumda olsun:

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\backend"
docker compose up -d db
uv run uvicorn app.main:app --reload
```

Ayrı terminalde:

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\frontend"
npm run dev
```

Sırayla:

1. `http://localhost:3000/admin/giris` → giriş yap.
2. Yeni iş: başlık, adres, sektör doldur; **5 MB altı bir görsel** yükle.
3. **Sitede yayınla** kutusunu işaretle, **Ekle**'ye bas.
4. `http://localhost:3000/portfolyo/oteller` (girdiğin sektör) → kart
   görselle görünmeli.
5. İşi düzenle, bu kez bir **`.mp4`** yükle, güncelle.
6. Sektör sayfasını yenile → kart sessiz ve döngülü oynamalı.
7. Sınırı aşan bir dosya dene (>5 MB görsel) → yükleme reddedilmeli, hata
   formda görünmeli, kayıt oluşmamalı.

- [ ] **Adım 2: Yetkisiz yükleme reddini tekrar doğrula**

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST http://localhost:3000/api/kapak-yukle \
  -H "Content-Type: application/json" -d '{}'
```

Beklenen: **400**.

- [ ] **Adım 3: Backend testlerinin hâlâ geçtiğini doğrula**

Backend'e dokunmadık, ama kanıtsız "bozulmadı" denmez:

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\backend"
uv run pytest -q
```

Beklenen: `136 passed`.

- [ ] **Adım 4: Yayına al**

```bash
cd "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios"
git push
```

Otomatik deploy çalışmazsa:

```powershell
Set-Location "C:\Users\hakta\OneDrive\Masaüstü\projeler\websiteporfolios\frontend"
npx vercel --prod
```

- [ ] **Adım 5: Canlıda doğrula**

1. `https://haktanwebportfolio.vercel.app/admin/giris` → giriş yap.
2. Bir iş ekle, kapak yükle, yayınla.
3. İlgili sektör sayfasında kartın göründüğünü doğrula.

---

## Plan Sonrası Notlar

- **Öksüz dosyalar:** İş silindiğinde ya da kapağı değiştiğinde eski dosya
  Blob'da kalır. Bilinçli kapsam dışı (spec). Gerekirse Vercel panelindeki
  depo **Browser** bölümünden elle silinir.
- **Video trafiği:** Otomatik oynayan kapak her ziyaretçide yeniden iner.
  Video kapağı her işe değil, öne çıkarmak istediğin birkaç işe koy. Kota
  sıkışırsa sıra: videoyu küçült → `preload="none"` + poster → yalnızca
  masaüstünde oynat.
- **Kota:** Uygulamaya başlamadan Vercel panelinden Blob kotası teyit edilecek.
