"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";

import { Container } from "@/components/ui/Container";
import { ApiError } from "@/lib/api";
import { login } from "@/lib/adminApi";

const INPUT =
  "w-full border-0 border-b border-line2 bg-transparent py-2 text-base outline-none transition-colors focus:border-ink";

/**
 * useSearchParams() bu bileşeni istemci tarafına bağlar; Next.js onu bir
 * <Suspense> sınırı içinde ister. Bu yüzden sayfa iki parçaya ayrıldı.
 */
export default function LoginPage() {
  return (
    <Suspense fallback={null}>
      <LoginForm />
    </Suspense>
  );
}

function LoginForm() {
  const router = useRouter();
  const params = useSearchParams();
  const [form, setForm] = useState({ username: "", password: "" });
  const [hata, setHata] = useState<string | null>(
    // Panel, süresi dolmuş tokenla gelen kullanıcıyı buraya "?sure=doldu"
    // ile yollar. Sebebi söylemezsek kullanıcı neden atıldığını anlamaz.
    params.get("sure") === "doldu"
      ? "Oturum süreniz doldu. Lütfen tekrar giriş yapın."
      : null,
  );
  const [bekliyor, setBekliyor] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBekliyor(true);
    setHata(null);

    try {
      await login(form.username, form.password);
      router.push("/admin");
    } catch (error) {
      // Backend'in mesajı zaten kasıtlı olarak belirsiz ("kullanıcı adı veya
      // parola hatalı"). Burada onu daha spesifik hale GETİRMİYORUZ.
      if (error instanceof ApiError && error.status === 503) {
        setHata(
          "Yönetici girişi yapılandırılmamış. Sunucuda ADMIN_PASSWORD_HASH ve JWT_SECRET tanımlı olmalı.",
        );
      } else if (error instanceof ApiError && error.status === 401) {
        setHata("Kullanıcı adı veya parola hatalı.");
      } else {
        setHata("Sunucuya ulaşılamadı.");
      }
      setBekliyor(false);
    }
  }

  return (
    <Container className="flex min-h-[70vh] items-center justify-center py-20">
      <form
        onSubmit={submit}
        className="w-full max-w-[380px] border border-line bg-surface p-8"
      >
        <p className="mb-2 font-mono text-[10px] uppercase tracking-[0.2em] text-accent">
          Yönetim
        </p>
        <h1 className="mb-8 font-display text-3xl tracking-[-0.02em]">Giriş</h1>

        <label className="mb-6 block">
          <span className="mb-2 block font-mono text-[10px] uppercase tracking-[0.14em] text-ink4">
            Kullanıcı adı
          </span>
          <input
            type="text"
            required
            autoComplete="username"
            value={form.username}
            onChange={(e) => setForm({ ...form, username: e.target.value })}
            className={INPUT}
          />
        </label>

        <label className="mb-8 block">
          <span className="mb-2 block font-mono text-[10px] uppercase tracking-[0.14em] text-ink4">
            Parola
          </span>
          <input
            type="password"
            required
            autoComplete="current-password"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            className={INPUT}
          />
        </label>

        <button
          type="submit"
          disabled={bekliyor}
          className="w-full cursor-pointer rounded-full bg-ink px-6 py-3.5 text-[14.5px] text-paper transition-colors hover:bg-btnh disabled:cursor-not-allowed disabled:opacity-60"
        >
          {bekliyor ? "Kontrol ediliyor…" : "Giriş yap"}
        </button>

        {hata && (
          <p
            aria-live="polite"
            className="mt-4 font-mono text-[11px] leading-relaxed text-accent"
          >
            {hata}
          </p>
        )}
      </form>
    </Container>
  );
}
