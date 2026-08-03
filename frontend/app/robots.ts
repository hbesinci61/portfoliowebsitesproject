import type { MetadataRoute } from "next";

import { SITE_URL } from "@/lib/site-url";

/**
 * robots.txt — arama motoru botlarına neyi tarayabileceklerini söyler.
 *
 * Next.js bunu otomatik olarak /robots.txt adresinde yayınlar.
 *
 * ÖNEMLİ SINIR: robots.txt bir GÜVENLİK aracı DEĞİLDİR. Sadece kibar
 * botlara "buraya girme" der; kötü niyetli biri dosyayı okuyup tam tersini
 * yapabilir — üstelik dosya herkese açık olduğu için gizli sayfaları
 * ilan etmiş olursun.
 *
 * /admin'i buraya yazmamızın sebebi güvenlik değil: yönetim panelinin
 * arama sonuçlarında çıkması anlamsız ve profesyonel görünmez.
 * Asıl koruma backend'deki token doğrulaması.
 */
export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: "*",
      allow: "/",
      disallow: ["/admin", "/admin/"],
    },
    sitemap: `${SITE_URL}/sitemap.xml`,
  };
}
