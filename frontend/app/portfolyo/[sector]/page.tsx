import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { Container } from "@/components/ui/Container";
import { EmptyNoteText } from "@/components/work/EmptyNoteText";
import { SectorHeader } from "@/components/work/SectorHeader";
import { WorkGrid } from "@/components/work/WorkGrid";
import { getSector, sectorToEnum } from "@/content/sectors";
import { getWorks } from "@/lib/api";
import type { Work } from "@/types/work";

/**
 * Sektör portfolyo sayfası — bu bir SUNUCU bileşeni.
 *
 * Veri çekimi sunucuda olur, tarayıcıya hazır HTML gider. Böylece kullanıcı
 * boş sayfada "yükleniyor" beklemez ve arama motoru içeriği doğrudan okur.
 * İçindeki dile duyarlı parçalar ("use client" olanlar) ayrı bileşenlerde.
 */

/**
 * Bu sayfa HER İSTEKTE sunucuda render edilir, önbelleğe alınmaz.
 *
 * Neden statik değil? Panelden eklenen bir iş anında görünsün diye.
 * Statik + ISR denendi ve "eklediğim proje sitede yok" sorununa yol açtı;
 * ayrıntılı gerekçe lib/api.ts → getWorks içinde.
 *
 * Maliyeti: sayfa başına bir API çağrısı + bir indeksli SELECT. Bu ölçekte
 * ihmal edilebilir. Trafik ciddi artarsa önbellek geri gelmeli.
 */
export const dynamic = "force-dynamic";

// generateStaticParams KALDIRILDI: dinamik render'da önceden üretim yapılmıyor,
// dolayısıyla işlevi kalmamıştı. Geçersiz sektör koruması aşağıda notFound()
// ile açıkça yapılıyor — daha okunur ve framework davranışına bağlı değil.

export async function generateMetadata({
  params,
}: {
  params: Promise<{ sector: string }>;
}): Promise<Metadata> {
  const { sector: id } = await params;
  const sector = getSector(id);
  if (!sector) return {};

  return {
    title: `${sector.tr.title} için web tasarım`,
    description: sector.tr.long,
  };
}

export default async function SectorPage({
  params,
}: {
  params: Promise<{ sector: string }>;
}) {
  const { sector: id } = await params;
  const sector = getSector(id);
  if (!sector) notFound();

  // Backend kapalıysa sayfa TAMAMEN çökmemeli: sektör açıklaması ve gezinme
  // yine görünsün, sadece iş listesi boş kalsın. Kısmi hata, tam hataya yeğdir.
  let works: Work[] = [];
  try {
    works = await getWorks(sectorToEnum(sector.id));
  } catch (error) {
    console.error(`[portfolyo/${sector.id}] isler alinamadi:`, error);
  }

  return (
    <Container className="pb-[clamp(70px,9vw,120px)] pt-[clamp(56px,7vw,96px)]">
      <SectorHeader sector={sector} workCount={works.length} />
      <WorkGrid works={works} sectorId={sector.id} />

      {works.length === 0 && (
        <p className="mt-[clamp(34px,4vw,52px)] max-w-[620px] border-t border-line pt-[26px] font-mono text-[11px] leading-[1.8] tracking-[0.04em] text-ink4">
          <EmptyNoteText />
        </p>
      )}
    </Container>
  );
}
