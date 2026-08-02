"use client";

import { ChannelList } from "@/components/contact/ChannelList";
import { ContactForm } from "@/components/contact/ContactForm";
import { Container } from "@/components/ui/Container";
import { Eyebrow } from "@/components/ui/Eyebrow";
import { usePrefs } from "@/lib/prefs";

export function ContactContent() {
  const { t } = usePrefs();

  return (
    <Container className="pb-[clamp(70px,9vw,120px)] pt-[clamp(56px,7vw,104px)]">
      <div className="grid grid-cols-[repeat(auto-fit,minmax(320px,1fr))] items-start gap-[clamp(40px,6vw,96px)]">
        <div>
          <Eyebrow className="mb-[clamp(24px,3vw,36px)]">
            {t.contactLabel}
          </Eyebrow>
          <h1 className="mb-[22px] text-balance font-display text-[clamp(34px,4.6vw,60px)] font-normal leading-[1.06] tracking-[-0.026em]">
            {t.contactTitle}
          </h1>
          <p className="mb-[clamp(34px,4vw,48px)] max-w-[420px] text-pretty text-base leading-[1.66] text-ink2">
            {t.contactSub}
          </p>
          <ChannelList />
        </div>

        <ContactForm />
      </div>
    </Container>
  );
}
