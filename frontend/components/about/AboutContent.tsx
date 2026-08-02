"use client";

import { ButtonLink } from "@/components/ui/Button";
import { Container } from "@/components/ui/Container";
import { Eyebrow } from "@/components/ui/Eyebrow";
import { ImagePlaceholder } from "@/components/ui/ImagePlaceholder";
import { Reveal } from "@/components/ui/Reveal";
import { STEPS } from "@/content/copy";
import { usePrefs } from "@/lib/prefs";

export function AboutContent() {
  const { lang, t } = usePrefs();

  return (
    <Container className="pb-[clamp(70px,9vw,120px)] pt-[clamp(56px,7vw,104px)]">
      <Eyebrow className="mb-[clamp(28px,3.4vw,44px)]">{t.aboutLabel}</Eyebrow>

      <div className="grid grid-cols-[repeat(auto-fit,minmax(300px,1fr))] items-start gap-[clamp(36px,5vw,80px)]">
        <div>
          <h1 className="mb-[clamp(26px,3vw,38px)] text-balance font-display text-[clamp(30px,3.9vw,50px)] font-normal leading-[1.14] tracking-[-0.022em]">
            {t.aboutTitle}
          </h1>
          <p className="mb-[22px] text-pretty text-[clamp(16px,1.35vw,18px)] leading-[1.72] text-body">
            {t.aboutP1}
          </p>
          <p className="mb-[22px] text-pretty text-[15.5px] leading-[1.74] text-ink2">
            {t.aboutP2}
          </p>
          <p className="text-pretty text-[15.5px] leading-[1.74] text-ink2">
            {t.aboutP3}
          </p>
        </div>

        <ImagePlaceholder
          label="portre.jpg"
          hint={`4:5 — ${t.portraitHint}`}
          ratio="4 / 5"
          className="max-w-[420px]"
        />
      </div>

      <div className="mt-[clamp(64px,8vw,110px)]">
        <Reveal>
          <h2 className="mb-[clamp(30px,4vw,48px)] font-display text-[clamp(26px,3.2vw,40px)] font-normal leading-[1.12] tracking-[-0.02em]">
            {t.processTitle}
          </h2>
        </Reveal>

        <div className="border-t border-line">
          {STEPS[lang].map((s, i) => (
            <Reveal
              key={s.num}
              delay={i * 70}
              className="flex flex-wrap gap-4 border-b border-line py-[clamp(22px,2.6vw,32px)] md:gap-12"
            >
              <p className="w-[60px] shrink-0 font-mono text-[11px] tracking-[0.14em] text-accent">
                {s.num}
              </p>
              <h3 className="max-w-[280px] flex-1 basis-[200px] text-[clamp(17px,1.6vw,21px)] font-medium tracking-[-0.016em]">
                {s.title}
              </h3>
              <p className="max-w-[540px] flex-[2] basis-[320px] text-pretty text-[15px] leading-[1.68] text-ink2">
                {s.body}
              </p>
            </Reveal>
          ))}
        </div>
      </div>

      <div className="mt-[clamp(56px,7vw,96px)] flex flex-wrap items-center justify-between gap-[26px] bg-band p-[clamp(28px,3.4vw,44px)] text-bandfg">
        <p className="max-w-[540px] text-balance font-display text-[clamp(20px,2.2vw,28px)] leading-[1.28] tracking-[-0.014em]">
          {t.aboutCta}
        </p>
        <ButtonLink href="/iletisim" variant="light">
          {t.ctaButton}
        </ButtonLink>
      </div>
    </Container>
  );
}
