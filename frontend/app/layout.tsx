import type { Metadata } from "next";
import {
  Instrument_Serif,
  JetBrains_Mono,
  Schibsted_Grotesk,
} from "next/font/google";

import { Footer } from "@/components/layout/Footer";
import { Navbar } from "@/components/layout/Navbar";
import { PrefsProvider } from "@/lib/prefs";
import { SITE_URL } from "@/lib/site-url";

import "./globals.css";

/**
 * next/font Google Fontlarını BUILD ANINDA indirip kendi sunucumuzdan servis eder.
 *
 * Neden <link href="fonts.googleapis.com"> değil? Üç sebep:
 * 1. Ek DNS + TLS el sıkışması = ilk boyamada gecikme
 * 2. Ziyaretçinin IP'si Google'a gider (gizlilik)
 * 3. display:"swap" ile yazı fontsuz da olsa hemen görünür, font gelince
 *    yerine geçer — boş ekran beklemesi olmaz.
 */
const schibsted = Schibsted_Grotesk({
  // latin-ext: Türkçe ğ, ş, ı, İ karakterleri bu alt kümede.
  // Eklemezsek bu harfler yedek fonttan gelir ve satır görsel olarak bozulur.
  subsets: ["latin", "latin-ext"],
  weight: ["400", "500", "600"],
  variable: "--font-schibsted",
  display: "swap",
});

const instrument = Instrument_Serif({
  subsets: ["latin"],
  weight: "400",
  variable: "--font-instrument",
  display: "swap",
});

const jetbrains = JetBrains_Mono({
  subsets: ["latin"],
  weight: ["400", "500"],
  variable: "--font-jetbrains",
  display: "swap",
});

const ACIKLAMA =
  "Oteller, kafeler ve butik markalar için sakin, hızlı ve iş yapan web siteleri. İstanbul.";

export const metadata: Metadata = {
  // metadataBase OLMADAN göreli görsel yolları (örn. "/og.png") mutlak adrese
  // çevrilemez; sosyal medya paylaşımlarında önizleme görseli boş çıkar.
  // Next.js bunu belirtmezsen build sırasında uyarır.
  metadataBase: new URL(SITE_URL),

  title: {
    default: "Haktan Beşinci — Yerel işletmeler için web tasarım",
    // %s, alt sayfaların kendi başlığıyla dolar.
    template: "%s — Haktan Beşinci",
  },
  description: ACIKLAMA,

  // Arama sonuçlarında ve paylaşımlarda görünen isim
  applicationName: "Haktan Beşinci",
  authors: [{ name: "Haktan Beşinci" }],
  creator: "Haktan Beşinci",

  // Anahtar kelimeler Google için artık bir sıralama sinyali DEĞİL, ama
  // bazı küçük arama motorları ve site içi araçlar hâlâ okur. Zararsız.
  keywords: [
    "web tasarım",
    "otel web sitesi",
    "kafe web sitesi",
    "restoran web sitesi",
    "butik otel",
    "İstanbul web tasarım",
    "frontend",
  ],

  // WhatsApp, LinkedIn, X gibi yerlerde link paylaşıldığında görünen kart.
  // Olmadan önizleme çıplak bir link gibi görünür — profesyonel durmaz.
  openGraph: {
    type: "website",
    locale: "tr_TR",
    url: SITE_URL,
    siteName: "Haktan Beşinci",
    title: "Haktan Beşinci — Yerel işletmeler için web tasarım",
    description: ACIKLAMA,
  },
  twitter: {
    card: "summary_large_image",
    title: "Haktan Beşinci — Yerel işletmeler için web tasarım",
    description: ACIKLAMA,
  },

  robots: {
    index: true,
    follow: true,
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    // suppressHydrationWarning: tema ve dil mount sonrası <html> üzerinde
    // değişiyor. Bu bilinçli bir fark; React'in uyarısı burada yanlış alarm.
    <html
      lang="tr"
      suppressHydrationWarning
      className={`${schibsted.variable} ${instrument.variable} ${jetbrains.variable}`}
    >
      <head>
        {/*
          TEMA TİTREMESİNİ ÖNLEYEN SCRIPT — React'ten ÖNCE çalışır.

          Olmasaydı sıra şöyle olurdu: açık tema HTML gelir → ekrana çizilir →
          React yüklenir → localStorage okunur → koyuya döner. Kullanıcı
          gözle görülür bir beyaz parlama yaşardı.

          Bu script <head> içinde ve senkron olduğu için tarayıcı, gövdeyi
          boyamadan önce çalıştırır. try/catch var çünkü gizli sekmede
          localStorage erişimi istisna fırlatabilir — o durumda varsayılan kalır.

          dangerouslySetInnerHTML burada güvenli: içerik bizim yazdığımız sabit
          metin, dışarıdan gelen veri yok.
        */}
        <script
          dangerouslySetInnerHTML={{
            __html: `
try {
  var t = localStorage.getItem('hb-theme');
  if (t !== 'dark' && t !== 'light') {
    t = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  if (t === 'dark') document.documentElement.setAttribute('data-hb-theme','dark');
  var l = localStorage.getItem('hb-lang');
  if (l === 'tr' || l === 'en') document.documentElement.lang = l;
} catch (e) {}
            `.trim(),
          }}
        />
      </head>
      <body className="antialiased">
        <PrefsProvider>
          <Navbar />
          {/* pt-[66px]: sabit navbar içeriği örtmesin */}
          <main className="min-h-screen pt-[66px]">{children}</main>
          <Footer />
        </PrefsProvider>
      </body>
    </html>
  );
}
