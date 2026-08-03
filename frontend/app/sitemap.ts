import type { MetadataRoute } from "next";

import { SECTORS } from "@/content/sectors";
import { SITE_URL } from "@/lib/site-url";

/**
 * sitemap.xml — arama motorlarına "bu sitede şu sayfalar var" der.
 *
 * Next.js bu dosyayı otomatik olarak /sitemap.xml adresinde yayınlar;
 * XML yazmana gerek yok, TypeScript nesnesi döndürmen yeterli.
 *
 * NEDEN ÖNEMLİ? Google siteni linkleri takip ederek de bulur ama sitemap
 * ona tam listeyi doğrudan verir. Özellikle sektör sayfaları için değerli:
 * ana sayfadan link var ama arama motoru hepsini keşfetmeyi geciktirebilir.
 *
 * /admin BİLEREK YOK — yönetim paneli aranacak bir sayfa değil.
 */
export default function sitemap(): MetadataRoute.Sitemap {
  const simdi = new Date();

  const sabitler: MetadataRoute.Sitemap = [
    {
      url: SITE_URL,
      lastModified: simdi,
      changeFrequency: "monthly",
      // priority göreli bir ipucudur: ana sayfa en önemli sayfamız.
      priority: 1,
    },
    {
      url: `${SITE_URL}/hakkimda`,
      lastModified: simdi,
      changeFrequency: "yearly",
      priority: 0.6,
    },
    {
      url: `${SITE_URL}/iletisim`,
      lastModified: simdi,
      changeFrequency: "yearly",
      priority: 0.8,
    },
  ];

  // Sektör sayfaları listeden ÜRETİLİYOR, elle yazılmıyor.
  // Yeni sektör eklenirse sitemap kendiliğinden güncellenir; elle yazılsaydı
  // güncellemeyi unutmak kaçınılmazdı.
  const sektorler: MetadataRoute.Sitemap = SECTORS.map((s) => ({
    url: `${SITE_URL}/portfolyo/${s.id}`,
    lastModified: simdi,
    changeFrequency: "monthly" as const,
    // Sektör sayfaları müşterinin aradığı içerik ("otel web tasarım") —
    // hakkımda sayfasından daha değerliler.
    priority: 0.9,
  }));

  return [...sabitler, ...sektorler];
}
