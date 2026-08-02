import type { Metadata } from "next";

import { AboutContent } from "@/components/about/AboutContent";

export const metadata: Metadata = {
  title: "Hakkımda",
  description:
    "İstanbul'da yerel işletmeler için web sitesi tasarlayıp kodluyorum. Nasıl çalıştığım ve neye inandığım.",
};

export default function AboutPage() {
  return <AboutContent />;
}
