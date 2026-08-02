"use client";

import { useState } from "react";

import { ApiError, sendContactMessage } from "@/lib/api";
import { usePrefs } from "@/lib/prefs";

type Durum = "bos" | "gonderiliyor" | "basarili" | "hata" | "cokFazla";

const INPUT_CLASS =
  "border-0 border-b border-line2 bg-transparent py-2 text-base tracking-[-0.01em] " +
  "outline-none transition-colors focus:border-ink";

const LABEL_CLASS =
  "font-mono text-[10px] uppercase tracking-[0.14em] text-ink4";

/**
 * İletişim formu — backend'e POST eder.
 *
 * Tasarımın prototipi burada `mailto:` açıyordu. Bunun sorunu: kullanıcının
 * yapılandırılmış bir mail istemcisi yoksa HİÇBİR ŞEY olmuyor, mesaj kaydı
 * tutulmuyor ve telefonda çoğu zaman çalışmıyordu. Backend'in bu siteye
 * kattığı en somut değer burası.
 */
export function ContactForm() {
  const { lang, t } = usePrefs();

  const [form, setForm] = useState({
    name: "",
    email: "",
    businessName: "",
    message: "",
  });
  const [durum, setDurum] = useState<Durum>("bos");

  const alan =
    (k: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
      setForm((prev) => ({ ...prev, [k]: e.target.value }));
      // Kullanıcı yazmaya başlayınca eski hata mesajı kalkmalı.
      if (durum === "hata" || durum === "basarili") setDurum("bos");
    };

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setDurum("gonderiliyor");

    try {
      await sendContactMessage({
        name: form.name,
        email: form.email,
        businessName: form.businessName || undefined,
        message: form.message,
        lang,
      });
      setDurum("basarili");
      setForm({ name: "", email: "", businessName: "", message: "" });
    } catch (error) {
      // 429 (çok fazla istek) kullanıcıya farklı anlatılmalı — "tekrar deneyin"
      // demek yanlış olurdu, beklemesi gerekiyor.
      setDurum(error instanceof ApiError && error.status === 429 ? "cokFazla" : "hata");
    }
  }

  const gonderiliyor = durum === "gonderiliyor";

  const not = {
    bos: t.formHint,
    gonderiliyor: t.sending,
    basarili: t.formSent,
    hata: t.formError,
    cokFazla: t.formTooMany,
  }[durum];

  return (
    <form
      onSubmit={submit}
      className="flex flex-col gap-[clamp(22px,2.6vw,30px)] border border-line bg-surface p-[clamp(26px,3vw,40px)]"
    >
      <label className="flex flex-col gap-[9px]">
        <span className={LABEL_CLASS}>{t.fName}</span>
        <input
          type="text"
          required
          maxLength={100}
          value={form.name}
          onChange={alan("name")}
          placeholder={t.phName}
          className={INPUT_CLASS}
        />
      </label>

      <label className="flex flex-col gap-[9px]">
        <span className={LABEL_CLASS}>{t.fEmail}</span>
        <input
          type="email"
          required
          maxLength={255}
          value={form.email}
          onChange={alan("email")}
          placeholder={t.phEmail}
          className={INPUT_CLASS}
        />
      </label>

      <label className="flex flex-col gap-[9px]">
        <span className={LABEL_CLASS}>{t.fBiz}</span>
        <input
          type="text"
          maxLength={150}
          value={form.businessName}
          onChange={alan("businessName")}
          placeholder={t.phBiz}
          className={INPUT_CLASS}
        />
      </label>

      <label className="flex flex-col gap-[9px]">
        <span className={LABEL_CLASS}>{t.fMsg}</span>
        <textarea
          rows={5}
          required
          maxLength={5000}
          value={form.message}
          onChange={alan("message")}
          placeholder={t.phMsg}
          className={`${INPUT_CLASS} resize-y leading-relaxed`}
        />
      </label>

      <div className="mt-1 flex flex-wrap items-center gap-4">
        <button
          type="submit"
          disabled={gonderiliyor}
          className="cursor-pointer rounded-full bg-ink px-[30px] py-[15px] text-[14.5px] text-paper transition-[transform,background-color] duration-300 ease-[cubic-bezier(.2,.7,.2,1)] hover:-translate-y-0.5 hover:bg-btnh disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:translate-y-0"
        >
          {gonderiliyor ? t.sending : t.send}
        </button>

        {/* aria-live: ekran okuyucu, sayfa yenilenmeden değişen bu metni
            kullanıcıya sesli bildirir. Olmasaydı görme engelli bir kullanıcı
            mesajın gidip gitmediğini anlayamazdı. */}
        <span
          aria-live="polite"
          className={`flex-1 basis-[180px] font-mono text-[10.5px] leading-[1.6] tracking-[0.06em] ${
            durum === "hata" || durum === "cokFazla" ? "text-accent" : "text-ink4"
          }`}
        >
          {not}
        </span>
      </div>
    </form>
  );
}
