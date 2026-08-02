"use client";

import Link from "next/link";

import { Container } from "@/components/ui/Container";
import { Eyebrow } from "@/components/ui/Eyebrow";
import { Reveal } from "@/components/ui/Reveal";
import { SECTORS } from "@/content/sectors";
import { usePrefs } from "@/lib/prefs";

export function SectorGrid() {
  const { lang, t } = usePrefs();

  return (
    <Container className="py-[clamp(90px,12vw,150px)]">
      <Reveal className="mb-[clamp(40px,5vw,64px)] flex flex-wrap items-end justify-between gap-7">
        <div className="max-w-[640px]">
          <Eyebrow className="mb-[18px]">{t.sectorsLabel}</Eyebrow>
          <h2 className="text-balance font-display text-[clamp(30px,4vw,52px)] font-normal leading-[1.08] tracking-[-0.02em]">
            {t.sectorsTitle}
          </h2>
        </div>
        <p className="max-w-[330px] text-pretty text-[15px] leading-[1.62] text-ink2">
          {t.sectorsSub}
        </p>
      </Reveal>

      {/* gap-px + bg-line: hücreler arası 1px çizgi görünümü.
          Her karta ayrı border vermek yerine bu numara kullanılır —
          aksi halde bitişik kenarlarda 2px kalınlık oluşurdu. */}
      <Reveal
        delay={100}
        className="grid grid-cols-[repeat(auto-fit,minmax(300px,1fr))] gap-px border border-line bg-line"
      >
        {SECTORS.map((s) => (
          <Link
            key={s.id}
            href={`/portfolyo/${s.id}`}
            className="group flex min-h-[236px] flex-col justify-between gap-[26px] bg-paper p-[clamp(26px,2.6vw,38px)] no-underline transition-colors duration-[450ms] hover:bg-surface"
          >
            <span className="font-mono text-[11px] tracking-[0.14em] text-accent opacity-40 transition-opacity duration-[450ms] group-hover:opacity-100">
              {s.num}
            </span>

            <span className="block">
              <span className="mb-2.5 block text-[clamp(19px,1.7vw,23px)] font-medium tracking-[-0.018em]">
                {s[lang].title}
              </span>
              <span className="block text-pretty text-[14.5px] leading-[1.6] text-ink2">
                {s[lang].desc}
              </span>
            </span>

            <span className="flex items-center gap-2.5 font-mono text-[11px] uppercase tracking-[0.12em] text-ink3">
              <span>{t.viewWork}</span>
              <span className="inline-block transition-transform duration-[450ms] ease-[cubic-bezier(.2,.7,.2,1)] group-hover:translate-x-[7px]">
                →
              </span>
            </span>
          </Link>
        ))}
      </Reveal>
    </Container>
  );
}
