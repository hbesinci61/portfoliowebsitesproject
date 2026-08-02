"use client";

import { ImagePlaceholder } from "@/components/ui/ImagePlaceholder";
import { Reveal } from "@/components/ui/Reveal";
import { WorkCard } from "@/components/work/WorkCard";
import { usePrefs } from "@/lib/prefs";
import type { Work } from "@/types/work";

const GRID =
  "grid grid-cols-[repeat(auto-fill,minmax(340px,1fr))] gap-[clamp(18px,2vw,30px)]";

/** Sektörün iş kartları; iş yoksa ne geleceğini gösteren yer tutucular. */
export function WorkGrid({
  works,
  sectorId,
}: {
  works: Work[];
  sectorId: string;
}) {
  const { t } = usePrefs();

  if (works.length === 0) {
    return (
      <div className={GRID}>
        {Array.from({ length: 6 }, (_, i) => (
          <ImagePlaceholder
            key={i}
            label={`${sectorId}-0${i + 1}.jpg`}
            hint={t.slotHint}
          />
        ))}
      </div>
    );
  }

  return (
    <div className={GRID}>
      {works.map((w, i) => (
        <Reveal key={w.id} delay={i * 60}>
          <WorkCard work={w} />
        </Reveal>
      ))}
    </div>
  );
}
