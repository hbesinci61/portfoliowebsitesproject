"use client";

import { SITE } from "@/content/site";
import { usePrefs } from "@/lib/prefs";

export function ChannelList() {
  const { lang, t } = usePrefs();

  const channels = [
    {
      label: t.labelEmail,
      value: SITE.email,
      href: `mailto:${SITE.email}`,
      external: false,
    },
    {
      label: "LinkedIn",
      value: "linkedin.com/in/haktanbesinci",
      href: SITE.linkedin,
      external: true,
    },
    {
      label: "GitHub",
      value: "github.com/hbesinci61",
      href: SITE.github,
      external: true,
    },
    {
      label: t.labelLocation,
      value: SITE.city[lang],
      href: null,
      external: false,
    },
  ];

  return (
    <div className="flex flex-col gap-px border-y border-line bg-line">
      {channels.map((c) => {
        const inner = (
          <>
            <span className="w-24 shrink-0 font-mono text-[10px] uppercase tracking-[0.12em] text-ink4">
              {c.label}
            </span>
            <span className="flex-1 text-[15px] tracking-[-0.008em]">
              {c.value}
            </span>
          </>
        );

        const className =
          "flex items-baseline gap-5 bg-paper px-1 py-[18px] no-underline transition-[background-color,padding-left] duration-[350ms] ease-[cubic-bezier(.2,.7,.2,1)]";

        // Konum satırının gidecek bir adresi yok — <a> yapmak yanıltıcı olur,
        // klavye kullanıcısı boşuna sekme durağı geçmek zorunda kalırdı.
        return c.href ? (
          <a
            key={c.label}
            href={c.href}
            {...(c.external
              ? { target: "_blank", rel: "noreferrer noopener" }
              : {})}
            className={`${className} hover:bg-surface hover:pl-3.5`}
          >
            {inner}
          </a>
        ) : (
          <div key={c.label} className={className}>
            {inner}
          </div>
        );
      })}
    </div>
  );
}
