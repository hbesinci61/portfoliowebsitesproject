/**
 * 6 sabit sektör. Kaynak: _design/Haktan Besinci Portfolyo.dc.html → SECTORS
 *
 * Bu veri VERİTABANINDA TUTULMAZ. Değişmiyor, çift dilli ve pazarlama metni —
 * git'te versiyonlanması, her istekte ağ turu atmasından daha değerli.
 *
 * `id` alanı backend'deki Sector enum'una karşılık gelir:
 *   "kafe-restoran"  ->  KAFE_RESTORAN
 * Eşleme `sectorToEnum()` ile yapılır; ikisi ayrışırsa sektör sayfaları boş döner.
 */

export type Lang = "tr" | "en";

export type SectorCopy = {
  title: string;
  desc: string;
  long: string;
  count: string;
};

export type Sector = {
  id: string;
  num: string;
  tr: SectorCopy;
  en: SectorCopy;
};

export const SECTORS: Sector[] = [
  {
    id: "oteller",
    num: "01",
    tr: {
      title: "Oteller",
      desc: "Doluluk oranını artıran, rezervasyona giden çok dilli otel siteleri.",
      long: "Oda tipleri, konum anlatısı ve rezervasyon motoruna giden net bir yol. Sezon kampanyalarını kendiniz güncelleyebileceğiniz sade bir yapı.",
      count: "Yeni projeler ekleniyor",
    },
    en: {
      title: "Hotels",
      desc: "Multilingual hotel sites built to drive direct bookings.",
      long: "Room types, a sense of place, and one clear path to the booking engine — with a simple structure you can update yourself each season.",
      count: "New projects coming",
    },
  },
  {
    id: "kafe-restoran",
    num: "02",
    tr: {
      title: "Kafe & Restoranlar",
      desc: "Atmosfer, menü ve rezervasyonu tek akışta buluşturan siteler.",
      long: "Menüyü telefonda okunur kılan, atmosferi fotoğrafla anlatan ve rezervasyon ya da yol tarifine iki dokunuşta götüren sayfalar.",
      count: "Yeni projeler ekleniyor",
    },
    en: {
      title: "Cafés & Restaurants",
      desc: "Menu, atmosphere and reservations in one flow.",
      long: "Menus that stay readable on a phone, photography that carries the room, and reservations or directions two taps away.",
      count: "New projects coming",
    },
  },
  {
    id: "kurumsal",
    num: "03",
    tr: {
      title: "Kurumsal",
      desc: "Güven veren, ölçülü ve hızlı kurumsal tanıtım siteleri.",
      long: "Ne yaptığınızı ilk ekranda anlatan, referansları ve iletişimi öne çıkaran sakin bir kurumsal dil.",
      count: "Yeni projeler ekleniyor",
    },
    en: {
      title: "Corporate",
      desc: "Measured, fast company sites that build trust.",
      long: "A calm corporate voice: what you do stated in the first screen, with references and contact kept close at hand.",
      count: "New projects coming",
    },
  },
  {
    id: "pansiyon-villa",
    num: "04",
    tr: {
      title: "Butik Pansiyon & Villa",
      desc: "Az odalı, karakterli konaklamalar için sıcak tasarımlar.",
      long: "Küçük işletmenin karakterini koruyan, müsaitlik ve fiyat sorularını WhatsApp'a taşıyan pratik bir kurgu.",
      count: "Yeni projeler ekleniyor",
    },
    en: {
      title: "Boutique Stays & Villas",
      desc: "Warm design for small, characterful places to stay.",
      long: "Keeps the character of a small property while moving availability and price questions straight to WhatsApp.",
      count: "New projects coming",
    },
  },
  {
    id: "wellness",
    num: "05",
    tr: {
      title: "Güzellik & Wellness",
      desc: "Hizmet listesi ve randevu akışı net kurulmuş siteler.",
      long: "Hizmetleri ve süreleri okunur bir listeye çeviren, randevu adımını sayfanın her yerinden erişilir tutan bir düzen.",
      count: "Yeni projeler ekleniyor",
    },
    en: {
      title: "Beauty & Wellness",
      desc: "Clear service lists and a frictionless booking step.",
      long: "Services and durations in a readable list, with the booking step reachable from anywhere on the page.",
      count: "New projects coming",
    },
  },
  {
    id: "ozel",
    num: "06",
    tr: {
      title: "Özel Projeler",
      desc: "Kalıba girmeyen işler: etkinlik, portfolyo, tek sayfalık tanıtım.",
      long: "Etkinlik sayfaları, kişisel portfolyolar, ürün lansmanları — kısa süreli ama iyi düşünülmüş işler.",
      count: "Yeni projeler ekleniyor",
    },
    en: {
      title: "Special Projects",
      desc: "Work that breaks the mould: events, portfolios, one-pagers.",
      long: "Event pages, personal portfolios, product launches — short-lived but carefully considered work.",
      count: "New projects coming",
    },
  },
];

export const SECTOR_IDS = SECTORS.map((s) => s.id);

export function getSector(id: string): Sector | undefined {
  return SECTORS.find((s) => s.id === id);
}

/** URL slug -> backend Sector enum ("kafe-restoran" -> "KAFE_RESTORAN") */
export function sectorToEnum(id: string): string {
  return id.toUpperCase().replaceAll("-", "_");
}

/** backend Sector enum -> URL slug ("KAFE_RESTORAN" -> "kafe-restoran") */
export function enumToSector(value: string): string {
  return value.toLowerCase().replaceAll("_", "-");
}
