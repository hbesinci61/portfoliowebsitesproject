/**
 * Tüm arayüz metinleri. Kaynak: _design/Haktan Besinci Portfolyo.dc.html → COPY
 *
 * VERİTABANINDA TUTULMAZ. Pazarlama metni değişmez sayılır ve git'te
 * versiyonlanması, her istekte ağ turu atmasından daha değerlidir.
 */

import type { Lang } from "@/content/sectors";
import type { WorkTag } from "@/types/work";

export type Copy = (typeof COPY)["tr"];

export const COPY = {
  tr: {
    langLabel: "EN",
    themeTitle: "Koyu / açık tema",
    navHome: "Ana Sayfa",
    navWork: "Portfolyo",
    navAbout: "Hakkımda",
    navContact: "İletişim",

    heroEyebrow: "HER SEKTÖRE ÖZEL MODERN TASARIMLAR",
    heroTitle: "Yerel işletmeler için sakin, hızlı ve iş yapan web siteleri.",
    heroSub:
      "Oteller, kafeler ve butik markalar için; gösterişten uzak, doğru bilgiyi doğru anda veren arayüzler tasarlıyorum.",
    heroCtaPrimary: "İşleri gör",
    heroCtaSecondary: "Proje başlat",
    scrollCue: "Kaydır",

    sectorsLabel: "01 — Sektörler",
    sectorsTitle: "İşletmeniz hangisi?",
    sectorsSub:
      "Her sektörün kendine has bir karar akışı var. Sizinkini seçin, o alanda yaptığım işleri görün.",
    viewWork: "İşleri gör",

    bandTitle:
      "Bir site güzel görünmekle bitmez; misafirin rezervasyona, müşterinin telefonu açmaya gittiği yerdir.",

    ctaTitle: "Sıradaki iş sizin olabilir.",
    ctaSub:
      "Kısa bir konuşma, net bir teklif. İki gün içinde yol haritasını paylaşıyorum.",
    ctaButton: "İletişime geç",

    sectorKicker: "Portfolyo",
    slotHint: "kapak görseli eklenecek",
    emptyNote:
      "Bu sektörün kapak görselleri ve site linkleri hazırlanıyor. Görsel eklendiğinde her kart ilgili siteyi yeni sekmede açacak.",
    backHome: "Ana sayfa",

    aboutLabel: "Hakkımda",
    aboutTitle:
      "Küçük işletmelerin dijitalde eşit şartlarda görünmesi gerektiğine inanıyorum.",
    aboutP1:
      "Adım Haktan Beşinci. İstanbul'da yaşıyorum ve yerel işletmeler için web sitesi tasarlayıp kodluyorum. İşimin büyük kısmı tasarım yapmak değil; neyin gereksiz olduğuna karar vermek.",
    aboutP2:
      "Bir otelin misafirinden, bir kafenin akşam müşterisinden ne beklediğini anlamadan tek satır kod yazmıyorum. Sonrasında ise mümkün olan en az elemanla, en hızlı yüklenen sayfayı kuruyorum: gereksiz eklenti yok, ağır animasyon yok, mobilde bozulan düzen yok.",
    aboutP3:
      "Teslim ettiğim site sizin elinizde kalır. Menüyü, fiyatı, fotoğrafı kendiniz değiştirebilirsiniz; her küçük değişiklik için bana dönmek zorunda kalmazsınız.",
    portraitHint: "portre fotoğrafı",
    processTitle: "Nasıl çalışıyorum",
    aboutCta: "İşletmenizi anlatın; ben sadeleştirmesini yapayım.",

    contactLabel: "İletişim",
    contactTitle: "Projenizi konuşalım.",
    contactSub:
      "Formu doldurun ya da doğrudan yazın. Genelde aynı gün, en geç 24 saat içinde dönüyorum.",
    fName: "Ad Soyad",
    fEmail: "E-posta",
    fBiz: "İşletme Adı",
    fMsg: "Mesaj",
    phName: "Adınız",
    phEmail: "ornek@eposta.com",
    phBiz: "Otel / kafe / marka adı",
    phMsg: "Kısaca işletmenizden ve ihtiyacınızdan bahsedin.",
    send: "Gönder",
    sending: "Gönderiliyor…",
    formHint: "Mesajınız doğrudan bana ulaşır.",
    formSent: "Mesajınız alındı. En geç 24 saat içinde dönüş yapacağım.",
    formError: "Mesaj gönderilemedi. Lütfen tekrar deneyin ya da doğrudan yazın.",
    formTooMany: "Çok fazla mesaj gönderdiniz. Lütfen bir dakika bekleyin.",

    footerRole: "Web Tasarım & Frontend · İstanbul",
    labelEmail: "E-posta",
    labelLocation: "Konum",
    notFoundTitle: "Böyle bir sektör yok.",
    notFoundBack: "Ana sayfaya dön",
  },

  en: {
    langLabel: "TR",
    themeTitle: "Dark / light theme",
    navHome: "Home",
    navWork: "Work",
    navAbout: "About",
    navContact: "Contact",

    heroEyebrow: "MODERN DESIGN, TAILORED TO EVERY SECTOR",
    heroTitle: "Calm, fast websites that earn their keep for local businesses.",
    heroSub:
      "For hotels, cafés and boutique brands: quiet interfaces that give the right information at the right moment.",
    heroCtaPrimary: "See the work",
    heroCtaSecondary: "Start a project",
    scrollCue: "Scroll",

    sectorsLabel: "01 — Sectors",
    sectorsTitle: "Which one are you?",
    sectorsSub:
      "Every sector has its own decision flow. Pick yours and see the work I have done there.",
    viewWork: "See the work",

    bandTitle:
      "A website is not finished when it looks good; it is finished when the guest books and the customer calls.",

    ctaTitle: "The next one could be yours.",
    ctaSub:
      "One short conversation, one clear quote. You get a roadmap within two days.",
    ctaButton: "Get in touch",

    sectorKicker: "Portfolio",
    slotHint: "cover image to be added",
    emptyNote:
      "Cover images and live links for this sector are being prepared. Once added, each card opens the live site in a new tab.",
    backHome: "Home",

    aboutLabel: "About",
    aboutTitle:
      "Small businesses deserve to look just as good online as the big ones.",
    aboutP1:
      "I am Haktan Beşinci. I live in Istanbul and design and build websites for local businesses. Most of my job is not adding design — it is deciding what to leave out.",
    aboutP2:
      "I do not write a line of code before I understand what a hotel guest, or a café's evening customer, actually came for. Then I build the fastest possible page with the fewest possible elements: no bloated plugins, no heavy animation, no layout that falls apart on a phone.",
    aboutP3:
      "The site I hand over stays yours. You can change the menu, the price, the photo yourself — no need to come back to me for every small edit.",
    portraitHint: "portrait photo",
    processTitle: "How I work",
    aboutCta: "Tell me about your business; I will do the simplifying.",

    contactLabel: "Contact",
    contactTitle: "Let's talk about your project.",
    contactSub:
      "Fill in the form or write directly. I usually reply the same day, within 24 hours at the latest.",
    fName: "Full Name",
    fEmail: "Email",
    fBiz: "Business Name",
    fMsg: "Message",
    phName: "Your name",
    phEmail: "you@email.com",
    phBiz: "Hotel / café / brand name",
    phMsg: "Tell me briefly about your business and what you need.",
    send: "Send",
    sending: "Sending…",
    formHint: "Your message reaches me directly.",
    formSent: "Message received. I will get back to you within 24 hours.",
    formError: "Could not send the message. Please try again or write directly.",
    formTooMany: "Too many messages sent. Please wait a minute.",

    footerRole: "Web Design & Frontend · Istanbul",
    labelEmail: "Email",
    labelLocation: "Location",
    notFoundTitle: "No such sector.",
    notFoundBack: "Back to home",
  },
} satisfies Record<Lang, Record<string, string>>;

/** Süreç adımları — Hakkımda sayfası */
export const STEPS = {
  tr: [
    {
      num: "01",
      title: "Konuşma",
      body: "30 dakika. İşletmeyi, misafir profilini ve sitenin yapması gereken tek işi netleştiriyoruz.",
    },
    {
      num: "02",
      title: "Yapı",
      body: "Sayfa sıralaması ve her sayfadaki hiyerarşi. Tasarımdan önce metin ve sıra oturur.",
    },
    {
      num: "03",
      title: "Tasarım",
      body: "Tek bir görsel dil, iki font, nötr palet. Mobil önce; masaüstü onun üzerine kurulur.",
    },
    {
      num: "04",
      title: "Kod & Teslim",
      body: "Temiz HTML, hızlı yükleme, temel SEO. Kısa bir kullanım videosu ile teslim.",
    },
  ],
  en: [
    {
      num: "01",
      title: "Conversation",
      body: "Thirty minutes. We clarify the business, the guest, and the one job the site has to do.",
    },
    {
      num: "02",
      title: "Structure",
      body: "Page order and hierarchy inside each page. Copy and sequence settle before design.",
    },
    {
      num: "03",
      title: "Design",
      body: "One visual language, two typefaces, a neutral palette. Mobile first, desktop built on top.",
    },
    {
      num: "04",
      title: "Build & Handover",
      body: "Clean HTML, fast loading, foundational SEO — handed over with a short walkthrough video.",
    },
  ],
} as const;

/** İlkeler — ana sayfadaki koyu bant */
export const PRINCIPLES = {
  tr: [
    {
      num: "01",
      title: "Hız bir tasarım kararıdır",
      body: "Ağır galeriler ve gereksiz eklentiler yerine optimize görsel ve sade kod. Sayfa iki saniyede açılır.",
    },
    {
      num: "02",
      title: "Tek bir eylem",
      body: "Her sayfanın tek bir amacı olur: rezervasyon, arama ya da yol tarifi. Gerisi dikkat dağıtır.",
    },
    {
      num: "03",
      title: "Kendiniz yönetin",
      body: "Fiyat, menü ve fotoğrafları değiştirmek için kimseye ihtiyacınız olmaz.",
    },
  ],
  en: [
    {
      num: "01",
      title: "Speed is a design decision",
      body: "Optimised imagery and lean code instead of heavy galleries and plugins. The page opens in two seconds.",
    },
    {
      num: "02",
      title: "One action per page",
      body: "Each page has a single purpose: book, call, or get directions. Everything else is a distraction.",
    },
    {
      num: "03",
      title: "You stay in control",
      body: "Changing a price, a menu item or a photo never requires waiting on me.",
    },
  ],
} as const;

/**
 * Backend enum kodlarının insan okunur karşılığı.
 *
 * Backend "REZERVASYON" döner, çeviri BURADA yapılır. Böylece etiket metnini
 * değiştirmek backend deploy'u gerektirmez.
 */
export const TAG_LABELS: Record<Lang, Record<WorkTag, string>> = {
  tr: {
    REZERVASYON: "Rezervasyon",
    MENU: "Menü",
    KURUMSAL: "Kurumsal",
    RANDEVU: "Randevu",
    ETKINLIK: "Etkinlik",
  },
  en: {
    REZERVASYON: "Booking",
    MENU: "Menu",
    KURUMSAL: "Corporate",
    RANDEVU: "Appointment",
    ETKINLIK: "Event",
  },
};
