"use client";

import Link from "next/link";
import { useState } from "react";

import { TAG_LABELS } from "@/content/copy";
import { videoMu } from "@/lib/medya";
import { usePrefs } from "@/lib/prefs";
import type { Work } from "@/types/work";

/**
 * Tek portfolyo kartı. Tıklanınca canlı siteyi YENİ SEKMEDE açar —
 * detay sayfası yok (tasarımın kararı).
 *
 * Kendi bileşeni olmasının sebebi: görsel yükleme hatasını takip etmek için
 * karta özel durum (state) gerekiyor. Listenin içinde tutulsaydı hangi kartın
 * hata verdiğini ayırt etmek için ayrıca id eşlemesi gerekirdi.
 */
export function WorkCard({ work }: { work: Work }) {
  const { lang, t } = usePrefs();
  const [gorselHatali, setGorselHatali] = useState(false);

  // URL boş OLABİLİR ya da dolu ama dosya bulunamayabilir. İkinci durumu
  // ele almazsak tarayıcı kırık görsel ikonu ve alt metnini gösterir —
  // yer tutucudan çok daha kötü görünür ve site bakımsız izlenimi verir.
  const gorselVar = Boolean(work.coverUrl) && !gorselHatali;

  // Kapak video olabilir. Ayrım uzantıdan yapılıyor; gerekçesi lib/medya.ts'te.
  const video = videoMu(work.coverUrl);

  return (
    <Link
      href={work.url}
      target="_blank"
      rel="noreferrer noopener"
      className="group block no-underline"
    >
      <span
        style={
          gorselVar
            ? undefined
            : {
                backgroundImage:
                  "repeating-linear-gradient(135deg, var(--stripe) 0 1px, transparent 1px 9px)",
              }
        }
        className="relative block aspect-[16/10] overflow-hidden border border-line bg-ph transition-colors duration-[450ms] group-hover:border-ink"
      >
        {gorselVar && video ? (
          // Sessiz + satır içi oynatma ZORUNLU: tarayıcılar sesli otomatik
          // oynatmayı zaten engelliyor, engellenince kart boş kalırdı.
          // preload="metadata": tüm videoyu peşinen indirmez — otomatik oynayan
          // kapak her ziyaretçide yeniden iniyor, trafik hızla birikiyor.
          <video
            src={work.coverUrl ?? ""}
            muted
            playsInline
            loop
            autoPlay
            preload="metadata"
            aria-label={`${work.title} — web sitesi`}
            onError={() => setGorselHatali(true)}
            className="size-full object-cover transition-transform duration-[900ms] ease-[cubic-bezier(.2,.7,.2,1)] group-hover:scale-[1.03]"
            ref={(el) => {
              // prefers-reduced-motion: oynatmayı CSS ile durduramayız
              // (animation-play-state videoyu etkilemez), JS ile kesmek
              // gerekiyor. Hareket hassasiyeti olan ziyaretçi için bu bir
              // erişilebilirlik gereği, tercih değil.
              if (
                el &&
                window.matchMedia("(prefers-reduced-motion: reduce)").matches
              ) {
                el.autoplay = false;
                el.pause();
              }
            }}
          />
        ) : gorselVar ? (
          // next/image yerine <img>: kapak görselleri backend'den gelen serbest
          // URL'ler. next/image için her alan adının next.config.ts'te izinli
          // olması gerekir; hangi alan adlarının kullanılacağı henüz belli değil.
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={work.coverUrl ?? ""}
            alt={`${work.title} — web sitesi`}
            loading="lazy"
            onError={() => setGorselHatali(true)}
            className="size-full object-cover transition-transform duration-[900ms] ease-[cubic-bezier(.2,.7,.2,1)] group-hover:scale-[1.03]"
          />
        ) : (
          <span className="absolute inset-0 flex items-center justify-center px-5 text-center font-mono text-[11px] tracking-[0.1em] text-ink4">
            {t.slotHint}
          </span>
        )}

        {/* Alt çizgi: hover'da soldan sağa açılır */}
        <span className="absolute inset-x-0 bottom-0 h-0.5 origin-left scale-x-0 bg-accent transition-transform duration-500 ease-[cubic-bezier(.2,.7,.2,1)] group-hover:scale-x-100" />
      </span>

      <span className="mt-3.5 flex items-baseline justify-between gap-4">
        <span className="text-[15.5px] font-medium tracking-[-0.014em]">
          {work.title}
        </span>
        <span className="font-mono text-[10px] uppercase tracking-[0.1em] text-ink4">
          {work.tag ? TAG_LABELS[lang][work.tag] : (work.year ?? "")}
        </span>
      </span>
    </Link>
  );
}
