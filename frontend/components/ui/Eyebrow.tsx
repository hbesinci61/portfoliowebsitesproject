import type { ReactNode } from "react";

/**
 * Bölüm üstündeki küçük mono etiket ("01 — Sektörler").
 * Tasarım kuralı: vurgu rengi YALNIZCA bu tür etiketlerde ve numaralarda
 * kullanılır — buton zemininde değil.
 */
export function Eyebrow({
  children,
  className = "",
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <p
      className={`font-mono text-[11px] uppercase tracking-[0.2em] text-accent ${className}`}
    >
      {children}
    </p>
  );
}
