/**
 * Görsel gelmeden önceki çizgili yer tutucu.
 *
 * Tasarımda kapak görselleri henüz yok; bu bileşen boşluğu doldurmak yerine
 * "buraya ne gelecek" bilgisini veriyor. Boş bırakmaktansa niyeti göstermek
 * hem geliştirirken hem de siteyi gösterirken daha anlaşılır.
 */
export function ImagePlaceholder({
  label,
  hint,
  ratio = "16 / 10",
  className = "",
}: {
  label: string;
  hint?: string;
  ratio?: string;
  className?: string;
}) {
  return (
    <div
      style={{
        aspectRatio: ratio,
        backgroundImage:
          "repeating-linear-gradient(135deg, var(--stripe) 0 1px, transparent 1px 9px)",
      }}
      className={`flex flex-col items-center justify-center gap-[9px] border border-line bg-ph p-5 text-center ${className}`}
    >
      <span className="font-mono text-[11px] tracking-[0.1em] text-ink4">
        {label}
      </span>
      {hint && (
        <span className="font-mono text-[10px] tracking-[0.08em] text-ink5">
          {hint}
        </span>
      )}
    </div>
  );
}
