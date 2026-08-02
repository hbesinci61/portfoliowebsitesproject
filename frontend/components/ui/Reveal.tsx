"use client";

/**
 * Kaydırdıkça beliren giriş animasyonu.
 *
 * IntersectionObserver kullanıyoruz, scroll olayı DEĞİL. Fark önemli:
 * scroll dinleyicisi saniyede onlarca kez çalışır ve her seferinde
 * hesaplama yapar; IntersectionObserver'ı tarayıcı optimize eder ve
 * yalnızca öğe görünür alana girdiğinde haber verir.
 */

import { useEffect, useRef, useState, type ReactNode } from "react";

export function Reveal({
  children,
  delay = 0,
  className = "",
}: {
  children: ReactNode;
  delay?: number;
  className?: string;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const [shown, setShown] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;

    // Hareket hassasiyeti globals.css'teki @media prefers-reduced-motion
    // kuralıyla ele alınıyor: geçiş süresi 0.01ms'ye düşer, yani içerik
    // görünür alana girince ANINDA belirir. Burada ayrıca setState etmiyoruz
    // çünkü effect gövdesinde senkron setState "cascading render" doğurur.

    const io = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setShown(true);
          io.disconnect(); // Bir kez göründü, artık izlemeye gerek yok.
        }
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.05 },
    );

    io.observe(el);
    return () => io.disconnect();
  }, []);

  return (
    <div
      ref={ref}
      style={{ transitionDelay: `${delay}ms` }}
      className={`transition-[opacity,transform] duration-[900ms] ease-[cubic-bezier(.2,.7,.2,1)] ${
        shown ? "translate-y-0 opacity-100" : "translate-y-[18px] opacity-0"
      } ${className}`}
    >
      {children}
    </div>
  );
}
