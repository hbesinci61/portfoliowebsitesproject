"use client";

import { Container } from "@/components/ui/Container";
import { SITE } from "@/content/site";
import { usePrefs } from "@/lib/prefs";

export function Footer() {
  const { t } = usePrefs();

  const links = [
    { label: t.labelEmail, href: `mailto:${SITE.email}`, external: false },
    { label: "LinkedIn", href: SITE.linkedin, external: true },
    { label: "GitHub", href: SITE.github, external: true },
  ];

  return (
    <footer className="border-t border-line bg-paper2">
      <Container className="flex flex-wrap items-end justify-between gap-[30px] py-10 md:py-16">
        <div>
          <p className="font-display text-[26px] tracking-[-0.02em]">
            Haktan Beşinci
          </p>
          <p className="mt-2.5 font-mono text-[10.5px] uppercase tracking-[0.14em] text-ink4">
            {t.footerRole}
          </p>
        </div>

        <div className="flex flex-wrap items-baseline gap-[22px]">
          {links.map((l) => (
            <a
              key={l.label}
              href={l.href}
              // rel="noreferrer noopener" — target="_blank" ile açılan sayfanın
              // window.opener üzerinden bu sayfaya erişmesini engeller (güvenlik).
              {...(l.external
                ? { target: "_blank", rel: "noreferrer noopener" }
                : {})}
              className="text-[13.5px] text-ink2 no-underline transition-colors hover:text-ink"
            >
              {l.label}
            </a>
          ))}
          <span className="font-mono text-[10.5px] tracking-[0.1em] text-ink5">
            © {new Date().getFullYear()}
          </span>
        </div>
      </Container>
    </footer>
  );
}
