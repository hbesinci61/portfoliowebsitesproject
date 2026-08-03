import { ImageResponse } from "next/og";

/**
 * Sosyal medya paylaşım görseli.
 *
 * Next.js bu dosyayı görüp /opengraph-image adresinde bir PNG yayınlar ve
 * <meta property="og:image"> etiketini kendisi ekler. Link WhatsApp,
 * LinkedIn veya X'te paylaşıldığında bu görsel çıkar.
 *
 * NEDEN ÖNEMLİ? Görselsiz paylaşım çıplak bir link gibi görünür. Sitenin
 * amacı müşteri kazanmak; birinin senin linkini paylaştığı an, gördüğü ilk
 * şey bu kart oluyor.
 *
 * Görsel BUILD sırasında üretilir, her istekte değil — ek maliyeti yok.
 *
 * FONT NOTU: Tasarımın başlık fontu Instrument Serif; burada kullanılmıyor.
 * ImageResponse yalnızca kendisine AÇIKÇA verilen font dosyalarını gömer,
 * CSS font ailesi ismi yeterli olmaz. Aşağıdaki "Georgia, serif" tanımı da
 * bu yüzden etkisiz kalıyor — çıktı Vercel'in varsayılan sans fontuyla
 * üretiliyor. Sonuç yine de temiz ve okunaklı olduğu için böyle bırakıldı.
 *
 * Birebir tipografi istenirse: font dosyasını fetch edip ImageResponse'un
 * `fonts` seçeneğine vermek gerekir (build süresini uzatır).
 */

export const alt = "Haktan Beşinci — Yerel işletmeler için web tasarım";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

// Tasarım token'ları (globals.css ile aynı)
const KAGIT = "#F6F4F0";
const MUREKKEP = "#14120F";
const MUREKKEP2 = "#5E5A54";
const VURGU = "#9E5A33";
const CIZGI = "#E7E3DC";

export default function Image() {
  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          background: KAGIT,
          padding: "72px 80px",
          fontFamily: "Georgia, serif",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <div
            style={{
              width: 44,
              height: 44,
              borderRadius: 999,
              background: MUREKKEP,
              color: KAGIT,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: 16,
              fontFamily: "monospace",
            }}
          >
            HB
          </div>
          <div style={{ fontSize: 26, color: MUREKKEP }}>Haktan Beşinci</div>
        </div>

        <div style={{ display: "flex", flexDirection: "column" }}>
          <div
            style={{
              fontSize: 20,
              letterSpacing: 6,
              color: VURGU,
              fontFamily: "monospace",
              marginBottom: 28,
            }}
          >
            WEB TASARIM &amp; FRONTEND
          </div>
          <div
            style={{
              fontSize: 68,
              lineHeight: 1.08,
              color: MUREKKEP,
              maxWidth: 900,
            }}
          >
            Yerel işletmeler için sakin, hızlı ve iş yapan web siteleri.
          </div>
        </div>

        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "flex-end",
            borderTop: `1px solid ${CIZGI}`,
            paddingTop: 26,
            fontSize: 20,
            color: MUREKKEP2,
          }}
        >
          <div>Oteller · Kafeler · Butik konaklama</div>
          <div style={{ fontFamily: "monospace", fontSize: 17 }}>İSTANBUL</div>
        </div>
      </div>
    ),
    size,
  );
}
