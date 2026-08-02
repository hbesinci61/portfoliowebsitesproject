"use client";

import { useEffect, useState } from "react";

import {
  listMessages,
  setMessageStatus,
  type AdminMessage,
  type MessageStatus,
} from "@/lib/adminApi";

const FILTRELER: { value: "NEW" | "READ" | "ARCHIVED" | "TUMU"; label: string }[] = [
  { value: "NEW", label: "Yeni" },
  { value: "READ", label: "Okunmuş" },
  { value: "ARCHIVED", label: "Arşiv" },
  { value: "TUMU", label: "Tümü" },
];

type Filtre = MessageStatus | "TUMU";

export function MessagesPanel() {
  const [filtre, setFiltre] = useState<Filtre>("NEW");
  const [hata, setHata] = useState<string | null>(null);

  // WorksPanel ile aynı desen: veriyi hangi filtre için çektiğimizi birlikte
  // saklıyoruz, "yükleniyor" bundan türetiliyor. Ayrıntılı gerekçe orada.
  const [veri, setVeri] = useState<{ filtre: Filtre; items: AdminMessage[] } | null>(
    null,
  );
  const [yenile, setYenile] = useState(0);

  const yukleniyor = veri?.filtre !== filtre;
  const messages = veri?.filtre === filtre ? veri.items : [];

  useEffect(() => {
    let iptal = false;

    void (async () => {
      try {
        const gelen = await listMessages(filtre === "TUMU" ? undefined : filtre);
        if (!iptal) {
          setVeri({ filtre, items: gelen });
          setHata(null);
        }
      } catch (error) {
        if (!iptal) {
          setVeri({ filtre, items: [] });
          setHata(
            error instanceof Error ? error.message : "Mesajlar alınamadı.",
          );
        }
      }
    })();

    return () => {
      iptal = true;
    };
  }, [filtre, yenile]);

  async function durumDegistir(id: number, status: MessageStatus) {
    await setMessageStatus(id, status);
    setYenile((n) => n + 1);
  }

  return (
    <section>
      <div className="mb-6 flex flex-wrap gap-2">
        {FILTRELER.map((f) => (
          <button
            key={f.value}
            type="button"
            onClick={() => setFiltre(f.value)}
            className={`cursor-pointer rounded-full border px-4 py-2 text-[13px] transition-colors ${
              f.value === filtre
                ? "border-ink bg-ink text-paper"
                : "border-line2 text-ink2 hover:border-ink hover:text-ink"
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {yukleniyor && (
        <p className="font-mono text-[11px] text-ink4">Yükleniyor…</p>
      )}
      {hata && <p className="font-mono text-[11px] text-accent">{hata}</p>}
      {!yukleniyor && messages.length === 0 && (
        <p className="font-mono text-[11px] text-ink4">Mesaj yok.</p>
      )}

      <div className="flex flex-col gap-4">
        {messages.map((m) => (
          <article key={m.id} className="border border-line bg-surface p-5">
            <div className="mb-3 flex flex-wrap items-baseline gap-x-4 gap-y-1">
              <span className="font-medium">{m.name}</span>
              <a
                href={`mailto:${m.email}`}
                className="text-[14px] text-ink2 hover:text-accent"
              >
                {m.email}
              </a>
              {m.businessName && (
                <span className="text-[14px] text-ink3">{m.businessName}</span>
              )}
              <span className="ml-auto font-mono text-[10px] uppercase tracking-[0.1em] text-ink4">
                {/* Dil rozeti: hangi dilde cevap yazacağını bilmen için */}
                {m.lang} · {new Date(m.createdAt).toLocaleString("tr-TR")}
              </span>
            </div>

            {/* whitespace-pre-wrap: mesajdaki satır sonları korunur.
                İçerik metin olarak basılır (React varsayılanı) — HTML olarak
                yorumlanmaz, yani gelen mesajla script çalıştırılamaz. */}
            <p className="mb-4 whitespace-pre-wrap text-[15px] leading-relaxed text-body">
              {m.message}
            </p>

            <div className="flex flex-wrap gap-2">
              {m.status !== "READ" && (
                <button
                  type="button"
                  onClick={() => void durumDegistir(m.id, "READ")}
                  className="cursor-pointer rounded-full border border-line2 px-3 py-1.5 font-mono text-[10px] uppercase tracking-[0.1em] transition-colors hover:border-ink"
                >
                  Okundu
                </button>
              )}
              {m.status !== "ARCHIVED" && (
                <button
                  type="button"
                  onClick={() => void durumDegistir(m.id, "ARCHIVED")}
                  className="cursor-pointer rounded-full border border-line2 px-3 py-1.5 font-mono text-[10px] uppercase tracking-[0.1em] transition-colors hover:border-ink"
                >
                  Arşivle
                </button>
              )}
              {m.status !== "NEW" && (
                <button
                  type="button"
                  onClick={() => void durumDegistir(m.id, "NEW")}
                  className="cursor-pointer rounded-full border border-line2 px-3 py-1.5 font-mono text-[10px] uppercase tracking-[0.1em] text-ink3 transition-colors hover:border-ink hover:text-ink"
                >
                  Yeniye al
                </button>
              )}
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
