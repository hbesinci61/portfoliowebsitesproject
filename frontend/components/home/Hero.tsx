"use client";

import { ButtonLink } from "@/components/ui/Button";
import { usePrefs } from "@/lib/prefs";

export function Hero() {
  const { t } = usePrefs();

  return (
    <section className="relative flex min-h-[calc(100vh-66px)] flex-col overflow-hidden bg-paper2">
      {/* Dekoratif gradyan katmanları. pointer-events-none ŞART:
          olmasaydı bu görünmez katmanlar altındaki butonların tıklanmasını
          engellerdi — fark edilmesi zor bir hata. */}
      <div
        style={{
          background:
            "radial-gradient(38% 42% at 30% 38%, var(--glow-a) 0%, transparent 68%)",
        }}
        className="pointer-events-none absolute -inset-[20%] animate-[hbDriftA_64s_ease-in-out_infinite] will-change-transform"
      />
      <div
        style={{
          background:
            "radial-gradient(40% 44% at 70% 62%, var(--glow-b) 0%, transparent 66%)",
        }}
        className="pointer-events-none absolute -inset-[20%] animate-[hbDriftB_82s_ease-in-out_infinite] will-change-transform"
      />
      <div
        style={{
          background:
            "radial-gradient(70% 60% at 50% 45%, transparent 0%, var(--scrim) 100%)",
        }}
        className="pointer-events-none absolute inset-0"
      />
      <div
        style={{
          opacity: "var(--grid-op)",
          backgroundImage:
            "linear-gradient(var(--color-ink) 1px, transparent 1px), linear-gradient(90deg, var(--color-ink) 1px, transparent 1px)",
          backgroundSize: "88px 88px",
        }}
        className="pointer-events-none absolute inset-0"
      />

      <div className="relative mx-auto flex w-full max-w-[1080px] flex-1 flex-col items-center justify-center px-5 py-8 text-center md:px-12">
        <p className="mb-[26px] animate-[hbUp_0.9s_cubic-bezier(.2,.7,.2,1)_both] font-mono text-[13px] uppercase tracking-[0.22em] text-ink3 md:text-base">
          {t.heroEyebrow}
        </p>

        {/* text-balance: başlık satırlarını dengeli böler, tek kelimelik
            yetim satır oluşmasını engeller. */}
        <h1 className="animate-[hbUp_1s_cubic-bezier(.2,.7,.2,1)_0.08s_both] text-balance font-display text-[clamp(42px,7.2vw,96px)] font-normal leading-[1.02] tracking-[-0.025em]">
          {t.heroTitle}
        </h1>

        <p className="mt-7 max-w-[560px] animate-[hbUp_1s_cubic-bezier(.2,.7,.2,1)_0.18s_both] text-pretty text-[clamp(15px,1.35vw,18px)] leading-relaxed text-ink2">
          {t.heroSub}
        </p>

        <div className="mt-[42px] flex animate-[hbUp_1s_cubic-bezier(.2,.7,.2,1)_0.28s_both] flex-wrap justify-center gap-3">
          <ButtonLink href="#sektorler">{t.heroCtaPrimary}</ButtonLink>
          <ButtonLink href="/iletisim" variant="outline">
            {t.heroCtaSecondary}
          </ButtonLink>
        </div>
      </div>

      <div className="relative mt-auto flex shrink-0 flex-col items-center gap-3 pb-[34px]">
        <span className="font-mono text-[10px] uppercase tracking-[0.18em] text-ink4">
          {t.scrollCue}
        </span>
        <span className="h-[46px] w-px bg-ink opacity-35" />
      </div>
    </section>
  );
}
