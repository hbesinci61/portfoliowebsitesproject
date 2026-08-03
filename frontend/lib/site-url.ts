/**
 * Sitenin kendi genel adresi.
 *
 * NEDEN KODA GÖMÜLMÜYOR? sitemap.xml ve robots.txt MUTLAK adres ister
 * (`https://...`), göreli yol kabul etmezler. Adresi koda yazsaydık kendi
 * alan adını bağladığın gün üç dosyayı birden düzeltmek gerekirdi — ve
 * unutulan biri Google'a yanlış adres bildirirdi.
 *
 * Öncelik sırası:
 *   1. NEXT_PUBLIC_SITE_URL   — kendi alan adın (elle ayarlanır)
 *   2. VERCEL_PROJECT_PRODUCTION_URL — Vercel'in kalıcı üretim adresi.
 *      Vercel bunu kendisi tanımlar ve her deploy'da DEĞİŞMEZ.
 *      (VERCEL_URL'i KULLANMIYORUZ: o deploy'a özgüdür, her seferinde
 *       değişir ve sitemap'e yazılırsa ertesi gün ölü link olur.)
 *   3. localhost — geliştirme
 */
function coz(): string {
  const acik = process.env.NEXT_PUBLIC_SITE_URL;
  if (acik) return acik.replace(/\/$/, "");

  const vercel = process.env.VERCEL_PROJECT_PRODUCTION_URL;
  if (vercel) return `https://${vercel}`;

  return "http://localhost:3000";
}

export const SITE_URL = coz();
