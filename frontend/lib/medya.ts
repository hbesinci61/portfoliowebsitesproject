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
