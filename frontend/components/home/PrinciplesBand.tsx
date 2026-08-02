"use client";

import { Container } from "@/components/ui/Container";
import { Reveal } from "@/components/ui/Reveal";
import { PRINCIPLES } from "@/content/copy";
import { usePrefs } from "@/lib/prefs";

/** Ana sayfadaki koyu bant — sayfanın görsel ritmini kıran bölüm. */
export function PrinciplesBand() {
  const { lang, t } = usePrefs();

  return (
    <section className="bg-band text-bandfg">
      <Container className="py-[clamp(80px,10vw,132px)]">
        <Reveal>
          <h2 className="mb-[clamp(46px,6vw,76px)] max-w-[820px] text-balance font-display text-[clamp(26px,3.4vw,44px)] font-normal leading-[1.22] tracking-[-0.018em]">
            {t.bandTitle}
          </h2>
        </Reveal>

        <div className="grid grid-cols-[repeat(auto-fit,minmax(250px,1fr))] gap-[clamp(28px,4vw,56px)]">
          {PRINCIPLES[lang].map((p, i) => (
            <Reveal
              key={p.num}
              delay={i * 80}
              className="border-t border-bandfg/20 pt-[22px]"
            >
              <p className="mb-4 font-mono text-[11px] tracking-[0.16em] text-bandacc">
                {p.num}
              </p>
              <h3 className="mb-3 text-lg font-medium tracking-[-0.015em]">
                {p.title}
              </h3>
              <p className="text-pretty text-[14.5px] leading-[1.66] text-bandfg/60">
                {p.body}
              </p>
            </Reveal>
          ))}
        </div>
      </Container>
    </section>
  );
}
