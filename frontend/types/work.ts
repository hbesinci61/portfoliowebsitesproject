/**
 * Backend ile paylaşılan sözleşme. Bu dosya Spring tarafındaki
 * WorkResponse / Sector / WorkTag ile birebir eşleşmek zorundadır.
 *
 * Enum'lar backend'den KOD olarak gelir ("REZERVASYON"), çevrilmiş metin olarak
 * değil — çeviri content/copy.ts içindeki TAG_LABELS ile yapılır.
 * Böylece etiket metnini değiştirmek backend deploy'u gerektirmez.
 */

export type SectorEnum =
  | "OTELLER"
  | "KAFE_RESTORAN"
  | "KURUMSAL"
  | "PANSIYON_VILLA"
  | "WELLNESS"
  | "OZEL";

export type WorkTag =
  | "REZERVASYON"
  | "MENU"
  | "KURUMSAL"
  | "RANDEVU"
  | "ETKINLIK";

/** GET /api/v1/works?sector=... */
export type Work = {
  id: number;
  sector: SectorEnum;
  title: string;
  url: string;
  coverUrl: string | null;
  tag: WorkTag | null;
  year: number | null;
};

/** POST /api/v1/contact-messages */
export type ContactMessageRequest = {
  name: string;
  email: string;
  businessName?: string;
  message: string;
  lang: "tr" | "en";
};
