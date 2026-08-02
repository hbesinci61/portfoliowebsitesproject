"use client";

import Link from "next/link";

import { Container } from "@/components/ui/Container";
import { usePrefs } from "@/lib/prefs";

/**
 * Üst gezinme çubuğu.
 *
 * "use client" gerekli: dil ve tema butonları tarayıcı durumuna dokunuyor.
 * Sayfaların KENDİSİ sunucu bileşeni kalabilir — sadece bu şerit istemci
 * tarafında çalışır. Next.js'in App Router'ında karışık kullanım normaldir.
 */
export function Navbar() {
  const { t, toggleLang, toggleTheme } = usePrefs();

  const links = [
    { href: "/", label: t.navHome },
    { href: "/portfolyo/oteller", label: t.navWork },
    { href: "/hakkimda", label: t.navAbout },
  ];

  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-line bg-paper/[0.78] backdrop-blur-[16px]">
      <Container className="flex h-[66px] items-center justify-between gap-6">
        <Link href="/" className="flex items-center gap-[11px] no-underline">
          <span className="grid size-[27px] place-items-center rounded-full bg-ink font-mono text-[10px] text-paper">
            HB
          </span>
          <span className="text-[15px] font-medium tracking-[-0.012em]">
            Haktan Beşinci
          </span>
        </Link>

        <nav className="flex items-center gap-[14px] md:gap-[30px]">
          {links.map((l) => (
            <Link
              key={l.href}
              href={l.href}
              className="hidden text-sm text-ink2 no-underline transition-colors hover:text-ink sm:inline"
            >
              {l.label}
            </Link>
          ))}

          <Link
            href="/iletisim"
            className="rounded-full border border-ink px-4 py-2 text-sm text-ink no-underline transition-colors hover:bg-ink hover:text-paper"
          >
            {t.navContact}
          </Link>

          <button
            type="button"
            onClick={toggleLang}
            className="cursor-pointer font-mono text-[11px] tracking-[0.08em] text-ink2 transition-colors hover:text-accent"
          >
            {t.langLabel}
          </button>

          <button
            type="button"
            onClick={toggleTheme}
            title={t.themeTitle}
            aria-label={t.themeTitle}
            className="flex size-7 cursor-pointer items-center justify-center text-ink2 transition-colors hover:text-accent"
          >
            {/* Yarım dolu daire; koyu temada 180° döner (--glyph-rot) */}
            <span
              style={{
                background:
                  "linear-gradient(90deg, currentColor 0 50%, transparent 50% 100%)",
                transform: "rotate(var(--glyph-rot))",
              }}
              className="block size-3.5 rounded-full border-[1.5px] border-current transition-transform duration-[550ms] ease-[cubic-bezier(.2,.7,.2,1)]"
            />
          </button>
        </nav>
      </Container>
    </header>
  );
}
