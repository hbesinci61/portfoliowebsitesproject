"use client";

import Link from "next/link";

import { SECTORS, type Sector } from "@/content/sectors";
import { usePrefs } from "@/lib/prefs";

export function SectorHeader({
  sector,
  workCount,
}: {
  sector: Sector;
  workCount: number;
}) {
  const { lang, t } = usePrefs();
  const copy = sector[lang];

  return (
    <>
      <Link
        href="/"
        className="mb-[clamp(34px,4vw,52px)] inline-flex items-center gap-2.5 font-mono text-[11px] uppercase tracking-[0.14em] text-ink3 no-underline transition-colors hover:text-ink"
      >
        <span>←</span>
        <span>{t.backHome}</span>
      </Link>

      <div className="flex flex-wrap items-end justify-between gap-[30px] border-b border-line pb-[clamp(30px,4vw,46px)]">
        <div className="max-w-[660px]">
          <p className="mb-4 font-mono text-[11px] tracking-[0.2em] text-accent">
            {sector.num} — {t.sectorKicker}
          </p>
          <h1 className="mb-[18px] text-balance font-display text-[clamp(38px,5.6vw,74px)] font-normal leading-[1.02] tracking-[-0.026em]">
            {copy.title}
          </h1>
          <p className="max-w-[520px] text-pretty text-base leading-[1.62] text-ink2">
            {copy.long}
          </p>
        </div>
        <p className="font-mono text-[11px] tracking-[0.12em] text-ink4">
          {/* İş varsa sayıyı, yoksa "yakında" metnini göster. */}
          {workCount > 0
            ? `${workCount} ${lang === "tr" ? "proje" : "projects"}`
            : copy.count}
        </p>
      </div>

      <div className="my-[clamp(26px,3vw,38px)] flex flex-wrap gap-2">
        {SECTORS.filter((s) => s.id !== sector.id).map((s) => (
          <Link
            key={s.id}
            href={`/portfolyo/${s.id}`}
            className="rounded-full border border-line2 bg-paper px-[17px] py-[9px] text-[13px] text-ink2 no-underline transition-colors hover:border-ink hover:text-ink"
          >
            {s[lang].title}
          </Link>
        ))}
      </div>
    </>
  );
}
