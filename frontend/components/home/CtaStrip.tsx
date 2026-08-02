"use client";

import { ButtonLink } from "@/components/ui/Button";
import { Container } from "@/components/ui/Container";
import { Reveal } from "@/components/ui/Reveal";
import { usePrefs } from "@/lib/prefs";

export function CtaStrip() {
  const { t } = usePrefs();

  return (
    <Container className="py-[clamp(90px,11vw,140px)] text-center">
      <Reveal>
        <h2 className="mx-auto max-w-[760px] text-balance font-display text-[clamp(30px,4.6vw,60px)] font-normal leading-[1.06] tracking-[-0.024em]">
          {t.ctaTitle}
        </h2>
      </Reveal>
      <Reveal delay={80}>
        <p className="mx-auto mb-[38px] mt-6 max-w-[480px] text-pretty text-base leading-[1.62] text-ink2">
          {t.ctaSub}
        </p>
        <ButtonLink href="/iletisim">{t.ctaButton}</ButtonLink>
      </Reveal>
    </Container>
  );
}
