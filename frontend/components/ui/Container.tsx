import type { ReactNode } from "react";

/** Sayfa genişliğini sınırlayan sarmalayıcı. Tasarımda max-width 1280px. */
export function Container({
  children,
  className = "",
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <div className={`mx-auto w-full max-w-[1280px] px-5 md:px-12 ${className}`}>
      {children}
    </div>
  );
}
