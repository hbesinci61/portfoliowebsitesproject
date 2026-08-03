"use client";

import { upload } from "@vercel/blob/client";
import { useRef, useState } from "react";

import { getToken } from "@/lib/adminApi";
import { videoMu } from "@/lib/medya";

/**
 * Kapak dosyası seçme ve yükleme alanı.
 *
 * Dosya sunucudan GEÇMEZ, doğrudan Vercel Blob'a gider (bkz.
 * app/api/kapak-yukle/route.ts). Buradaki tek iş: dosyayı seçtirmek,
 * ilerlemeyi göstermek ve dönen adresi forma bildirmek.
 *
 * Yönetici jetonu `clientPayload` ile gönderiliyor. Tarayıcıda tuttuğumuz
 * jeton sessionStorage'da; çerez olmadığı için istek kendiliğinden kimlik
 * taşımıyor, açıkça göndermek gerekiyor.
 */

const IZINLI = "image/jpeg,image/png,image/webp,video/mp4,video/webm";

const LABEL =
  "mb-1.5 block font-mono text-[10px] uppercase tracking-[0.14em] text-ink4";

export function KapakYukle({
  deger,
  onDegisti,
}: {
  deger: string | null;
  onDegisti: (url: string | null) => void;
}) {
  const girdiRef = useRef<HTMLInputElement>(null);
  const [yuzde, setYuzde] = useState<number | null>(null);
  const [hata, setHata] = useState<string | null>(null);

  async function dosyaSecildi(e: React.ChangeEvent<HTMLInputElement>) {
    const dosya = e.target.files?.[0];
    if (!dosya) return;

    setHata(null);
    setYuzde(0);

    try {
      const blob = await upload(dosya.name, dosya, {
        access: "public",
        handleUploadUrl: "/api/kapak-yukle",
        clientPayload: getToken() ?? "",
        onUploadProgress: ({ percentage }) => setYuzde(percentage),
      });

      onDegisti(blob.url);
    } catch (error) {
      setHata(error instanceof Error ? error.message : "Yüklenemedi.");
    } finally {
      setYuzde(null);
      // Aynı dosyayı ikinci kez seçebilmek için: değer aynı kalırsa
      // change olayı hiç tetiklenmez.
      if (girdiRef.current) girdiRef.current.value = "";
    }
  }

  const yukleniyor = yuzde !== null;

  return (
    <div className="sm:col-span-2">
      <span className={LABEL}>Kapak (görsel veya video)</span>

      <div className="flex flex-wrap items-center gap-4">
        <input
          ref={girdiRef}
          type="file"
          accept={IZINLI}
          disabled={yukleniyor}
          onChange={dosyaSecildi}
          className="max-w-full text-[13px] file:mr-3 file:cursor-pointer file:rounded-full file:border file:border-line3 file:bg-transparent file:px-4 file:py-2 file:text-[13px] hover:file:border-ink"
        />

        {yukleniyor && (
          <span aria-live="polite" className="font-mono text-[11px] text-ink4">
            Yükleniyor… %{yuzde}
          </span>
        )}

        {deger && !yukleniyor && (
          <button
            type="button"
            onClick={() => onDegisti(null)}
            className="cursor-pointer font-mono text-[11px] text-ink4 underline hover:text-ink"
          >
            kapağı kaldır
          </button>
        )}
      </div>

      {hata && (
        <p aria-live="polite" className="mt-2 font-mono text-[11px] text-accent">
          {hata}
        </p>
      )}

      {deger && (
        <div className="mt-3 w-[220px] overflow-hidden border border-line">
          {videoMu(deger) ? (
            <video
              src={deger}
              muted
              playsInline
              loop
              autoPlay
              className="block aspect-[16/10] w-full object-cover"
            />
          ) : (
            // eslint-disable-next-line @next/next/no-img-element
            <img
              src={deger}
              alt="Kapak önizlemesi"
              className="block aspect-[16/10] w-full object-cover"
            />
          )}
        </div>
      )}
    </div>
  );
}
