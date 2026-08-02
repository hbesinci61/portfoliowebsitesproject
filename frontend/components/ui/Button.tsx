import Link from "next/link";
import type { ComponentProps, ReactNode } from "react";

type Variant = "solid" | "outline" | "light";

const VARIANTS: Record<Variant, string> = {
  solid: "bg-ink text-paper hover:bg-btnh",
  outline: "border border-line3 text-ink hover:border-ink",
  light: "bg-bandfg text-ink",
};

const BASE =
  "inline-block rounded-full px-[26px] py-[14px] text-[14.5px] no-underline " +
  "transition-[transform,background-color,border-color] duration-300 " +
  "ease-[cubic-bezier(.2,.7,.2,1)] hover:-translate-y-0.5 " +
  "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

/**
 * Buton görünümlü bağlantı.
 *
 * Neden <button> değil <Link>? Bu öğeler kullanıcıyı BAŞKA BİR SAYFAYA
 * götürüyor — bu bir gezinme, eylem değil. <button> kullansaydık klavye
 * ve ekran okuyucu kullanıcıları yanlış bilgilendirilmiş olurdu
 * (ayrıca yeni sekmede açma, linki kopyalama gibi tarayıcı özellikleri kaybolurdu).
 */
export function ButtonLink({
  href,
  variant = "solid",
  className = "",
  children,
  ...rest
}: {
  href: string;
  variant?: Variant;
  className?: string;
  children: ReactNode;
} & Omit<ComponentProps<typeof Link>, "href" | "className" | "children">) {
  return (
    <Link
      href={href}
      className={`${BASE} ${VARIANTS[variant]} ${className}`}
      {...rest}
    >
      {children}
    </Link>
  );
}
