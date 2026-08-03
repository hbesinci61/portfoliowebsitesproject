"use client";

import { useState } from "react";

import { KapakYukle } from "@/components/admin/KapakYukle";
import { SECTORS, sectorToEnum } from "@/content/sectors";
import type { AdminWork, WorkInput } from "@/lib/adminApi";
import type { SectorEnum, WorkTag } from "@/types/work";

const TAGS: WorkTag[] = [
  "REZERVASYON",
  "MENU",
  "KURUMSAL",
  "RANDEVU",
  "ETKINLIK",
];

const INPUT =
  "w-full border-0 border-b border-line2 bg-transparent py-2 text-[15px] outline-none transition-colors focus:border-ink";
const LABEL =
  "mb-1.5 block font-mono text-[10px] uppercase tracking-[0.14em] text-ink4";

function bosForm(sector: SectorEnum): WorkInput {
  return {
    sector,
    title: "",
    url: "",
    coverUrl: null,
    tag: null,
    year: null,
    displayOrder: 0,
    published: false,
  };
}

/** Yeni iş ekleme / mevcut işi düzenleme formu. */
export function WorkForm({
  sector,
  duzenlenen,
  onKaydet,
  onIptal,
}: {
  sector: SectorEnum;
  duzenlenen: AdminWork | null;
  onKaydet: (data: WorkInput, id: number | null) => Promise<void>;
  onIptal: () => void;
}) {
  const [form, setForm] = useState<WorkInput>(
    duzenlenen ? { ...duzenlenen } : bosForm(sector),
  );
  const [hata, setHata] = useState<string | null>(null);
  const [bekliyor, setBekliyor] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBekliyor(true);
    setHata(null);
    try {
      await onKaydet(form, duzenlenen?.id ?? null);
    } catch (error) {
      setHata(error instanceof Error ? error.message : "Kaydedilemedi.");
      setBekliyor(false);
    }
  }

  return (
    <form
      onSubmit={submit}
      className="mb-10 grid gap-5 border border-line bg-surface p-6 sm:grid-cols-2"
    >
      <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-accent sm:col-span-2">
        {duzenlenen ? `#${duzenlenen.id} düzenleniyor` : "Yeni iş"}
      </p>

      <label className="sm:col-span-2">
        <span className={LABEL}>Başlık</span>
        <input
          required
          maxLength={120}
          value={form.title}
          onChange={(e) => setForm({ ...form, title: e.target.value })}
          placeholder="Villa Ayana"
          className={INPUT}
        />
      </label>

      <label className="sm:col-span-2">
        <span className={LABEL}>Canlı site adresi</span>
        <input
          required
          type="url"
          value={form.url}
          onChange={(e) => setForm({ ...form, url: e.target.value })}
          placeholder="https://villaayana.com"
          className={INPUT}
        />
        {/* type="url" tarayıcıda ön kontrol yapar; asıl doğrulama backend'de
            (HttpUrl). Şemasız adres kabul edilmez — göreli yol sayılır. */}
      </label>

      <label>
        <span className={LABEL}>Sektör</span>
        <select
          value={form.sector}
          onChange={(e) =>
            setForm({ ...form, sector: e.target.value as SectorEnum })
          }
          className={`${INPUT} cursor-pointer`}
        >
          {SECTORS.map((s) => (
            <option key={s.id} value={sectorToEnum(s.id)}>
              {s.tr.title}
            </option>
          ))}
        </select>
      </label>

      <label>
        <span className={LABEL}>Etiket</span>
        <select
          value={form.tag ?? ""}
          onChange={(e) =>
            setForm({ ...form, tag: (e.target.value || null) as WorkTag | null })
          }
          className={`${INPUT} cursor-pointer`}
        >
          <option value="">— yok —</option>
          {TAGS.map((t) => (
            <option key={t} value={t}>
              {t}
            </option>
          ))}
        </select>
      </label>

      <KapakYukle
        deger={form.coverUrl}
        onDegisti={(url) => setForm({ ...form, coverUrl: url })}
      />

      <label className="sm:col-span-2">
        <span className={LABEL}>…veya adresi elle gir</span>
        <input
          value={form.coverUrl ?? ""}
          onChange={(e) =>
            setForm({ ...form, coverUrl: e.target.value || null })
          }
          placeholder="https://… veya /work/oteller-01.webp"
          className={INPUT}
        />
        {/* Elle giriş KALIYOR: dosyası elde olmayan, başka bir yerde barınan
            bir kapak kullanmak isteyebilirsin. Yükleyici asıl yol, bu kaçış
            yolu — ikisi de aynı alana yazıyor. */}
      </label>

      <label>
        <span className={LABEL}>Yıl</span>
        <input
          type="number"
          min={1990}
          max={2100}
          value={form.year ?? ""}
          onChange={(e) =>
            setForm({ ...form, year: e.target.value ? +e.target.value : null })
          }
          className={INPUT}
        />
      </label>

      <label>
        <span className={LABEL}>Sıra (küçük olan önce)</span>
        <input
          type="number"
          min={0}
          value={form.displayOrder}
          onChange={(e) => setForm({ ...form, displayOrder: +e.target.value })}
          className={INPUT}
        />
      </label>

      <label className="flex items-center gap-2.5 self-end pb-2">
        <input
          type="checkbox"
          checked={form.published}
          onChange={(e) => setForm({ ...form, published: e.target.checked })}
          className="size-4 cursor-pointer accent-[var(--color-accent)]"
        />
        <span className="text-[14px]">Sitede yayınla</span>
      </label>

      <div className="flex flex-wrap items-center gap-3 sm:col-span-2">
        <button
          type="submit"
          disabled={bekliyor}
          className="cursor-pointer rounded-full bg-ink px-6 py-3 text-[14px] text-paper transition-colors hover:bg-btnh disabled:opacity-60"
        >
          {bekliyor ? "Kaydediliyor…" : duzenlenen ? "Güncelle" : "Ekle"}
        </button>
        {duzenlenen && (
          <button
            type="button"
            onClick={onIptal}
            className="cursor-pointer rounded-full border border-line3 px-6 py-3 text-[14px] transition-colors hover:border-ink"
          >
            Vazgeç
          </button>
        )}
        {hata && (
          <span aria-live="polite" className="font-mono text-[11px] text-accent">
            {hata}
          </span>
        )}
      </div>
    </form>
  );
}
