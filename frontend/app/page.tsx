import { CtaStrip } from "@/components/home/CtaStrip";
import { Hero } from "@/components/home/Hero";
import { PrinciplesBand } from "@/components/home/PrinciplesBand";
import { SectorGrid } from "@/components/home/SectorGrid";

export default function HomePage() {
  return (
    <>
      <Hero />
      {/* scroll-mt-[66px]: sabit navbar hedefi örtmesin diye kaydırma payı */}
      <div id="sektorler" className="scroll-mt-[66px]">
        <SectorGrid />
      </div>
      <PrinciplesBand />
      <CtaStrip />
    </>
  );
}
