# Haktan Beşinci — Portfolyo Sitesi · Next.js Yapısı & Bileşen Dökümü

Çalışan tasarım: `Haktan Besinci Portfolyo.dc.html` (4 sayfa + TR/EN geçişi, tek dosya).
Bu doküman aynı siteyi **Next.js 15 (App Router) + Tailwind CSS v4** ile kurmak için dosya yapısını ve bileşen sınırlarını tanımlar.

---

## 1. Dosya yapısı

```
haktanbesinci.com/
├─ app/
│  ├─ layout.tsx                 # <html>, fontlar, Navbar + Footer, metadata
│  ├─ page.tsx                    # ANA SAYFA  (Hero + SectorGrid + PrinciplesBand + CtaStrip)
│  ├─ globals.css                 # @import "tailwindcss" + @theme + keyframes
│  ├─ portfolyo/
│  │  └─ [sector]/
│  │     ├─ page.tsx              # SEKTÖR PORTFOLYO SAYFASI (dinamik)
│  │     └─ not-found.tsx
│  ├─ hakkimda/
│  │  └─ page.tsx                 # HAKKIMDA
│  ├─ iletisim/
│  │  └─ page.tsx                 # İLETİŞİM
│  ├─ sitemap.ts
│  └─ robots.ts
│
├─ components/
│  ├─ layout/
│  │  ├─ Navbar.tsx               # "use client" — scroll durumu + dil butonu
│  │  ├─ Footer.tsx
│  │  └─ LangToggle.tsx           # "use client"
│  ├─ home/
│  │  ├─ Hero.tsx                 # gradient sahne / video slotu
│  │  ├─ SectorCard.tsx
│  │  ├─ SectorGrid.tsx
│  │  ├─ PrinciplesBand.tsx       # koyu bant
│  │  └─ CtaStrip.tsx
│  ├─ work/
│  │  ├─ WorkCard.tsx             # <a target="_blank"> + kapak görseli
│  │  ├─ WorkGrid.tsx
│  │  ├─ SectorHeader.tsx
│  │  └─ SectorPills.tsx          # diğer sektörlere geçiş
│  ├─ about/
│  │  ├─ AboutIntro.tsx
│  │  └─ ProcessList.tsx
│  ├─ contact/
│  │  ├─ ContactForm.tsx          # "use client" — mailto: ile gönderim
│  │  └─ ChannelList.tsx
│  └─ ui/
│     ├─ Container.tsx            # max-w-[1280px] mx-auto px-5 md:px-12
│     ├─ Button.tsx               # variant: solid | outline | light
│     ├─ Eyebrow.tsx              # mono, tracking-[.2em], uppercase
│     ├─ SectionHeading.tsx
│     ├─ Reveal.tsx               # "use client" — IntersectionObserver sarmalayıcı
│     └─ ImagePlaceholder.tsx     # çizgili yer tutucu (görsel gelmeden önce)
│
├─ content/
│  ├─ sectors.ts                  # 6 sektör: id, num, tr/en başlık + açıklama
│  ├─ works.ts                    # PORTFOLYO VERİSİ — buraya ekleme yapılacak
│  ├─ copy.ts                     # tr/en tüm arayüz metinleri
│  └─ site.ts                     # e-posta, linkedin, github, şehir
│
├─ lib/
│  ├─ i18n.ts                     # useLang() + t() yardımcıları
│  └─ mailto.ts                   # form verisinden mailto linki üretir
│
├─ public/
│  ├─ work/                       # kapak ekran görüntüleri (oteller-01.jpg ...)
│  ├─ video/hero.mp4              # (opsiyonel) hero videosu
│  └─ portre.jpg
│
├─ tailwind.config.ts             # (v4'te opsiyonel — @theme yeterli)
├─ next.config.ts
└─ package.json
```

---

## 2. Tasarım token'ları (`globals.css`)

```css
@import "tailwindcss";

@theme {
  --color-paper:  #FAF9F7;   /* ana zemin */
  --color-paper2: #F6F4F0;   /* hero & footer zemini */
  --color-ink:    #14120F;   /* metin / koyu bant */
  --color-ink2:   #5E5A54;   /* ikincil metin */
  --color-line:   #E7E3DC;   /* hairline */
  --color-accent: #9E5A33;   /* tek vurgu rengi (kil) */

  --font-sans:    "Schibsted Grotesk", Helvetica, Arial, sans-serif;
  --font-display: "Instrument Serif", Georgia, serif;
  --font-mono:    "JetBrains Mono", monospace;
}

@keyframes driftA { 0%,100%{transform:translate3d(-6%,-4%,0) scale(1)} 50%{transform:translate3d(8%,6%,0) scale(1.18)} }
@keyframes driftB { 0%,100%{transform:translate3d(6%,8%,0) scale(1.1)}  50%{transform:translate3d(-8%,-6%,0) scale(1)} }
@keyframes up     { from{opacity:0;transform:translateY(20px)} to{opacity:1;transform:none} }
```

Tipografi kuralları: başlıklar `font-display font-normal tracking-[-.024em] leading-[1.05]`,
gövde `text-[15.5px]/[1.7] text-ink2`, etiketler `font-mono text-[11px] tracking-[.2em] uppercase`.
Vurgu rengi **yalnızca** numaralar, etiketler ve hover çizgilerinde kullanılır — buton zemininde değil.

---

## 3. Sayfa → bileşen eşlemesi

| Sayfa | Route | Bileşenler |
|---|---|---|
| Ana Sayfa | `/` | `Hero` · `SectorGrid`(`SectorCard`×6) · `PrinciplesBand` · `CtaStrip` |
| Portfolyo | `/portfolyo/[sector]` | `SectorHeader` · `SectorPills` · `WorkGrid`(`WorkCard`×n) |
| Hakkımda | `/hakkimda` | `AboutIntro` · `ImagePlaceholder` · `ProcessList` · `CtaStrip` |
| İletişim | `/iletisim` | `ChannelList` · `ContactForm` |

Sektör slug'ları: `oteller`, `kafe-restoran`, `kurumsal`, `pansiyon-villa`, `wellness`, `ozel`.

---

## 4. Veri şemaları (`content/`)

```ts
// content/sectors.ts
export type Lang = "tr" | "en";
export type Sector = {
  id: string; num: string;
  tr: { title: string; desc: string; long: string };
  en: { title: string; desc: string; long: string };
};
export const SECTORS: Sector[] = [ /* 6 kayıt — tasarım dosyasındaki metinler */ ];

// content/works.ts  →  YENİ İŞ EKLERKEN SADECE BURAYI DÜZENLE
export type Work = {
  id: string;
  sector: string;      // Sector.id
  title: string;       // "Villa Ayana"
  url: string;         // "https://villaayana.com"
  cover: string;       // "/work/pansiyon-villa-01.jpg"  (1600×1000, WebP önerilir)
  year?: string;
  tag?: string;        // "Rezervasyon", "Menü", "Kurumsal"
};
export const WORKS: Work[] = [];   // şu an boş → WorkGrid yer tutucu gösterir
```

---

## 5. Kritik bileşenler

### `components/work/WorkCard.tsx` — yeni sekmede açılan kapak
```tsx
import Image from "next/image";

export function WorkCard({ work }: { work: Work }) {
  return (
    <a href={work.url} target="_blank" rel="noreferrer noopener" className="group block">
      <div className="relative aspect-[16/10] overflow-hidden border border-line bg-paper2">
        <Image
          src={work.cover} alt={`${work.title} — web sitesi`} fill
          sizes="(max-width:768px) 100vw, 33vw"
          className="object-cover transition-transform duration-[900ms] ease-[cubic-bezier(.2,.7,.2,1)] group-hover:scale-[1.03]"
        />
        <span className="absolute inset-x-0 bottom-0 h-[2px] origin-left scale-x-0 bg-accent transition-transform duration-500 group-hover:scale-x-100" />
      </div>
      <div className="mt-3.5 flex items-baseline justify-between gap-4">
        <h3 className="text-[15.5px] font-medium tracking-[-.014em]">{work.title}</h3>
        <span className="font-mono text-[10px] uppercase tracking-[.1em] text-ink2/70">{work.tag ?? work.year}</span>
      </div>
    </a>
  );
}
```

### `components/work/WorkGrid.tsx` — boş durum
```tsx
export function WorkGrid({ works, sectorId }: { works: Work[]; sectorId: string }) {
  if (!works.length) {
    return (
      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {Array.from({ length: 6 }, (_, i) => (
          <ImagePlaceholder key={i} label={`${sectorId}-0${i + 1}.jpg`} ratio="16/10" />
        ))}
      </div>
    );
  }
  return (
    <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
      {works.map((w) => <WorkCard key={w.id} work={w} />)}
    </div>
  );
}
```

### `app/portfolyo/[sector]/page.tsx` — statik üretim
```tsx
export const dynamicParams = false;
export function generateStaticParams() { return SECTORS.map((s) => ({ sector: s.id })); }

export async function generateMetadata({ params }) {
  const s = SECTORS.find((x) => x.id === (await params).sector);
  return { title: `${s?.tr.title} için web tasarım — Haktan Beşinci`, description: s?.tr.long };
}

export default async function Page({ params }) {
  const { sector } = await params;
  const s = SECTORS.find((x) => x.id === sector);
  if (!s) notFound();
  return (
    <Container className="pt-16 pb-28">
      <SectorHeader sector={s} />
      <SectorPills current={s.id} />
      <WorkGrid works={WORKS.filter((w) => w.sector === s.id)} sectorId={s.id} />
    </Container>
  );
}
```

### `components/home/Hero.tsx` — gradient sahne **veya** video
Şu anki tasarım gradient sahne kullanıyor. Videoya geçmek istediğinde iki `<div>` yerine:
```tsx
<video
  autoPlay muted loop playsInline preload="metadata"
  poster="/video/hero-poster.jpg"
  className="absolute inset-0 h-full w-full object-cover"
>
  <source src="/video/hero.mp4" type="video/mp4" />
</video>
<div className="absolute inset-0 bg-ink/45" />          {/* okunabilirlik overlay'i */}
<div className="absolute inset-0 bg-gradient-to-t from-ink/60 via-transparent" />
```
Videoyu koyduğunda hero metinlerini `text-paper` yap, altındaki bölümler nötr kalsın.
Video: ≤ 8 sn döngü, 1920×1080, ≤ 2.5 MB, H.264 + WebM alternatifi, `prefers-reduced-motion` için poster'a düş.

### `components/contact/ContactForm.tsx` — mailto gönderim
```tsx
"use client";
export function ContactForm() {
  const [f, set] = useState({ name: "", email: "", biz: "", msg: "" });
  const [sent, setSent] = useState(false);
  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    window.location.href = buildMailto(SITE.email, f);   // lib/mailto.ts
    setSent(true);
  };
  /* alan sınıfı: border-0 border-b border-line bg-transparent py-2 text-base outline-none focus:border-ink */
}
```
Formspree'ye geçmek istersen: `<form action="https://formspree.io/f/XXXX" method="POST">` yeter, alan `name`'leri aynı kalır.

### `components/ui/Reveal.tsx` — hafif giriş animasyonu
```tsx
"use client";
export function Reveal({ children, delay = 0 }: { children: ReactNode; delay?: number }) {
  const ref = useRef<HTMLDivElement>(null);
  const [on, setOn] = useState(false);
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return setOn(true);
    const io = new IntersectionObserver(([e]) => e.isIntersecting && (setOn(true), io.disconnect()), { rootMargin: "0px 0px -8% 0px" });
    if (ref.current) io.observe(ref.current);
    return () => io.disconnect();
  }, []);
  return (
    <div ref={ref} style={{ transitionDelay: `${delay}ms` }}
      className={`transition-[opacity,transform] duration-[900ms] ease-[cubic-bezier(.2,.7,.2,1)] ${on ? "opacity-100 translate-y-0" : "opacity-0 translate-y-[18px]"}`}>
      {children}
    </div>
  );
}
```

---

## 6. Dil geçişi (TR/EN)

Basit yol (mevcut tasarımdaki gibi): `lib/i18n.ts` içinde `LangContext` + `localStorage`, tek route seti.
SEO'lu yol (önerilen, sonradan geçilebilir): `app/[lang]/...` segmenti + `middleware.ts` ile `/tr` yönlendirmesi,
`generateStaticParams` içinde `["tr","en"]`, `layout.tsx`'te `<html lang={lang}>` ve `alternates.languages` metadata.

---

## 7. Kurulum & yapılacaklar

```bash
npx create-next-app@latest haktanbesinci --ts --tailwind --app --eslint
cd haktanbesinci && npm run dev
```

- [ ] `content/works.ts` içine gerçek işleri ekle (kapak: 1600×1000 WebP, `public/work/`)
- [ ] `public/portre.jpg` ekle
- [ ] `content/site.ts` içindeki e-posta / LinkedIn / GitHub'ı doğrula
- [ ] `app/sitemap.ts` + `robots.ts`, her sayfaya `metadata` (title ≤ 60 karakter)
- [ ] OG görselleri: `app/opengraph-image.tsx` ile dinamik üretim
- [ ] Lighthouse: hedef LCP < 1.8 sn — hero'da `priority` görsel, font `display: swap`
- [ ] `next/font` ile Google Fontları self-host et (Instrument Serif, Schibsted Grotesk, JetBrains Mono)
