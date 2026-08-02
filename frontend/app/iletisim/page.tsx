import type { Metadata } from "next";

import { ContactContent } from "@/components/contact/ContactContent";

export const metadata: Metadata = {
  title: "İletişim",
  description:
    "Projenizi konuşalım. Formu doldurun ya da doğrudan yazın — genelde aynı gün dönüş yapıyorum.",
};

export default function ContactPage() {
  return <ContactContent />;
}
