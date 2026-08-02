"use client";

import { useEffect, useState } from "react";

import { WorkForm } from "@/components/admin/WorkForm";
import { SECTORS, sectorToEnum } from "@/content/sectors";
import {
  createWork,
  deleteWork,
  listWorks,
  updateWork,
  type AdminWork,
  type WorkInput,
} from "@/lib/adminApi";
import type { SectorEnum } from "@/types/work";

export function WorksPanel() {
  const [sector, setSector] = useState<SectorEnum>("OTELLER");
  const [duzenlenen, setDuzenlenen] = useState<AdminWork | null>(null);
  const [hata, setHata] = useState<string | null>(null);
  // Silme onayı: hangi kaydın "emin misin?" durumunda olduğunu tutar.
  // window.confirm KULLANMIYORUZ — tarayıcı modalı sayfayı bloklar.
  const [silinecek, setSilinecek] = useState<number | null>(null);

  // Veriyi hangi sektör için çektiğimizi BİRLİKTE saklıyoruz. Böylece
  // "yükleniyor mu" ayrı bir state olmadan türetilebiliyor:
  // gelen veri seçili sektöre ait değilse hâlâ yükleniyoruz demektir.
  //
  // Neden ayrı bir `yukleniyor` state'i değil? Effect gövdesinde senkron
  // setState çağırmak "cascading render" doğurur (React uyarır). Türetilmiş
  // değer bu sorunu tamamen ortadan kaldırır.
  const [veri, setVeri] = useState<{ sector: SectorEnum; works: AdminWork[] } | null>(
    null,
  );
  // Kaydetme/silme sonrası listeyi tazelemek için sayaç. Effect buna bağlı;
  // artırmak yeniden çekim tetikler.
  const [yenile, setYenile] = useState(0);

  const yukleniyor = veri?.sector !== sector;
  const works = veri?.sector === sector ? veri.works : [];

  useEffect(() => {
    // İptal bayrağı: kullanıcı hızlıca sektör değiştirirse önceki isteğin
    // geç gelen cevabı yeni listeyi EZMESİN. Bu klasik bir yarış durumudur.
    let iptal = false;

    void (async () => {
      try {
        const gelen = await listWorks(sector);
        if (!iptal) {
          setVeri({ sector, works: gelen });
          setHata(null);
        }
      } catch (error) {
        if (!iptal) {
          setVeri({ sector, works: [] });
          setHata(error instanceof Error ? error.message : "Liste alınamadı.");
        }
      }
    })();

    return () => {
      iptal = true;
    };
  }, [sector, yenile]);

  async function kaydet(data: WorkInput, id: number | null) {
    if (id === null) await createWork(data);
    else await updateWork(id, data);
    setDuzenlenen(null);
    setYenile((n) => n + 1);
  }

  async function sil(id: number) {
    await deleteWork(id);
    setSilinecek(null);
    setYenile((n) => n + 1);
  }

  return (
    <section>
      <div className="mb-6 flex flex-wrap items-center gap-2">
        {SECTORS.map((s) => {
          const value = sectorToEnum(s.id) as SectorEnum;
          const aktif = value === sector;
          return (
            <button
              key={s.id}
              type="button"
              onClick={() => {
                setSector(value);
                setDuzenlenen(null);
              }}
              className={`cursor-pointer rounded-full border px-4 py-2 text-[13px] transition-colors ${
                aktif
                  ? "border-ink bg-ink text-paper"
                  : "border-line2 text-ink2 hover:border-ink hover:text-ink"
              }`}
            >
              {s.tr.title}
            </button>
          );
        })}
      </div>

      {/* key: sektör veya düzenlenen kayıt değişince form SIFIRDAN kurulur.
          Olmasaydı React aynı formu yeniden kullanır, eski değerler kalırdı. */}
      <WorkForm
        key={duzenlenen?.id ?? `yeni-${sector}`}
        sector={sector}
        duzenlenen={duzenlenen}
        onKaydet={kaydet}
        onIptal={() => setDuzenlenen(null)}
      />

      {yukleniyor && (
        <p className="font-mono text-[11px] text-ink4">Yükleniyor…</p>
      )}
      {hata && <p className="font-mono text-[11px] text-accent">{hata}</p>}

      {!yukleniyor && works.length === 0 && (
        <p className="font-mono text-[11px] text-ink4">
          Bu sektörde henüz iş yok.
        </p>
      )}

      <div className="divide-y divide-line border-y border-line">
        {works.map((w) => (
          <div
            key={w.id}
            className="flex flex-wrap items-center gap-4 py-4 text-[14px]"
          >
            <span className="w-8 shrink-0 font-mono text-[11px] text-ink4">
              {w.displayOrder}
            </span>

            <span className="min-w-[160px] flex-1 font-medium">{w.title}</span>

            <a
              href={w.url}
              target="_blank"
              rel="noreferrer noopener"
              className="min-w-[180px] flex-1 truncate text-[13px] text-ink2 hover:text-accent"
            >
              {w.url}
            </a>

            <span
              className={`shrink-0 rounded-full px-2.5 py-1 font-mono text-[10px] uppercase tracking-[0.1em] ${
                w.published
                  ? "bg-accent/15 text-accent"
                  : "bg-ph text-ink4"
              }`}
            >
              {w.published ? "yayında" : "taslak"}
            </span>

            <div className="flex shrink-0 gap-2">
              <button
                type="button"
                onClick={() => setDuzenlenen(w)}
                className="cursor-pointer rounded-full border border-line2 px-3 py-1.5 font-mono text-[10px] uppercase tracking-[0.1em] transition-colors hover:border-ink"
              >
                Düzenle
              </button>

              {silinecek === w.id ? (
                <>
                  <button
                    type="button"
                    onClick={() => void sil(w.id)}
                    className="cursor-pointer rounded-full bg-accent px-3 py-1.5 font-mono text-[10px] uppercase tracking-[0.1em] text-paper"
                  >
                    Eminim, sil
                  </button>
                  <button
                    type="button"
                    onClick={() => setSilinecek(null)}
                    className="cursor-pointer rounded-full border border-line2 px-3 py-1.5 font-mono text-[10px] uppercase tracking-[0.1em]"
                  >
                    Vazgeç
                  </button>
                </>
              ) : (
                <button
                  type="button"
                  onClick={() => setSilinecek(w.id)}
                  className="cursor-pointer rounded-full border border-line2 px-3 py-1.5 font-mono text-[10px] uppercase tracking-[0.1em] text-ink3 transition-colors hover:border-accent hover:text-accent"
                >
                  Sil
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
