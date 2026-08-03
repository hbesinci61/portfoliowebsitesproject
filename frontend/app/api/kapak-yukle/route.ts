import { handleUpload, type HandleUploadBody } from "@vercel/blob/client";
import { NextResponse } from "next/server";

import { videoMu } from "@/lib/medya";

/**
 * Kapak yükleme jetonu üretir.
 *
 * DOSYA BURADAN GEÇMEZ. Tarayıcı dosyayı doğrudan Vercel Blob'a yükler; bu uç
 * yalnızca "bu kişi yönetici mi" sorusuna bakıp tek kullanımlık bir jeton
 * verir. Sebebi teknik: Vercel'de sunucudan geçen isteğin gövde sınırı
 * ~4.5 MB, yani video bu yoldan geçemezdi.
 *
 * YETKİ KONTROLÜ ŞART. Atlanırsa bu uç herkese açık bir yükleme kapısı olur
 * ve depoyu isteyen doldurur. Kimliği kendimiz doğrulamıyoruz: elimizdeki
 * jetonu backend'in /auth/me ucuna sorup cevabına bakıyoruz — kimlik mantığı
 * tek yerde kalsın diye.
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

const GORSEL_TIPLERI = ["image/jpeg", "image/png", "image/webp"];
const VIDEO_TIPLERI = ["video/mp4", "video/webm"];

const GORSEL_SINIRI = 5 * 1024 * 1024; // 5 MB
const VIDEO_SINIRI = 20 * 1024 * 1024; // 20 MB

async function yoneticiMi(token: string): Promise<boolean> {
  if (!token) return false;

  try {
    const cevap = await fetch(`${API_URL}/api/v1/auth/me`, {
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store",
    });
    return cevap.ok;
  } catch {
    // Backend'e ulaşılamıyorsa yüklemeye izin VERMİYORUZ. Şüphede kalınca
    // kapıyı açık bırakmak, kapalı bırakmaktan çok daha pahalıya patlar.
    return false;
  }
}

export async function POST(request: Request): Promise<NextResponse> {
  const body = (await request.json()) as HandleUploadBody;

  try {
    const cevap = await handleUpload({
      body,
      request,
      onBeforeGenerateToken: async (pathname, clientPayload) => {
        if (!(await yoneticiMi(clientPayload ?? ""))) {
          throw new Error("Bu islem icin yonetici girisi gerekiyor.");
        }

        // Sınır dosya adının uzantısına göre seçilir: video daha büyük
        // olabilir ama görselin 20 MB olmasına gerek yok.
        const video = videoMu(pathname);

        return {
          allowedContentTypes: video ? VIDEO_TIPLERI : GORSEL_TIPLERI,
          maximumSizeInBytes: video ? VIDEO_SINIRI : GORSEL_SINIRI,
          // Aynı adla ikinci dosya yüklendiğinde öncekini ezmemesi için.
          addRandomSuffix: true,
        };
      },
      onUploadCompleted: async () => {
        // Kullanılmıyor: adresi zaten tarayıcı alıyor ve formla kaydediyoruz.
        // Kullansaydık yerelde hiç çalışmazdı — Vercel localhost'a istek atamaz,
        // tünel (ngrok) kurmak gerekirdi.
      },
    });

    return NextResponse.json(cevap);
  } catch (error) {
    return NextResponse.json(
      { error: (error as Error).message },
      { status: 400 },
    );
  }
}
