"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState, useSyncExternalStore } from "react";

import { MessagesPanel } from "@/components/admin/MessagesPanel";
import { WorksPanel } from "@/components/admin/WorksPanel";
import { Container } from "@/components/ui/Container";
import { clearToken, getToken, tokenGecerliMi } from "@/lib/adminApi";

type Sekme = "works" | "messages";

// Token sessionStorage'da yaşıyor — React'in dışında. useSyncExternalStore
// tam bu iş için: sunucu render'ında null döner, hydration sonrası gerçek
// değere geçer. useState + useEffect ile okusaydık effect gövdesinde senkron
// setState çağırmak zorunda kalırdık (cascading render).
//
// subscribe boş: token yalnızca giriş/çıkışta değişiyor ve ikisi de hemen
// sayfa değiştiriyor, dolayısıyla haber vermeye gerek yok.
const noopSubscribe = () => () => {};

export default function AdminPage() {
  const router = useRouter();
  const [sekme, setSekme] = useState<Sekme>("works");

  const token = useSyncExternalStore(
    noopSubscribe,
    () => getToken(),
    () => null, // sunucu anlık görüntüsü
  );

  // Token GEÇERLİ mi? Sadece var mı değil.
  //
  // Token bir saat sonra geçersizleşiyor ama tarayıcıda durmaya devam ediyor.
  // Eskiden panel "var" deyip açılıyor, sonra her istek 401 alıyordu:
  // kullanıcı ard arda hata görüp sebebini anlamıyordu.
  //
  // DİKKAT — bu bir GÜVENLİK önlemi DEĞİL, sadece kullanıcı deneyimi.
  // Tarayıcıdaki hiçbir kontrol güvenlik sağlamaz; birisi bu bileşeni
  // DevTools ile zorla gösterebilir. Ama boş bir panel görür: asıl koruma
  // backend'de, her admin isteği token doğrulamasından geçiyor.
  const [dogrulandi, setDogrulandi] = useState<boolean | null>(null);

  useEffect(() => {
    if (!token) {
      router.replace("/admin/giris");
      return;
    }

    let iptal = false;
    void tokenGecerliMi().then((gecerli) => {
      if (iptal) return;
      if (gecerli) setDogrulandi(true);
      else router.replace("/admin/giris?sure=doldu");
    });

    return () => {
      iptal = true;
    };
  }, [token, router]);

  // Doğrulama bitene kadar panel gösterilmiyor — yarım yüklenmiş,
  // her isteği hata veren bir ekran göstermektense beklemek daha iyi.
  if (!token || !dogrulandi) return null;

  return (
    <Container className="py-12">
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4 border-b border-line pb-6">
        <div>
          <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-accent">
            Yönetim
          </p>
          <h1 className="mt-1 font-display text-3xl tracking-[-0.02em]">
            Panel
          </h1>
        </div>

        <div className="flex items-center gap-3">
          <Link
            href="/"
            className="text-[13px] text-ink2 no-underline hover:text-ink"
          >
            Siteye dön
          </Link>
          <button
            type="button"
            onClick={() => {
              clearToken();
              router.replace("/admin/giris");
            }}
            className="cursor-pointer rounded-full border border-line2 px-4 py-2 text-[13px] transition-colors hover:border-ink"
          >
            Çıkış
          </button>
        </div>
      </div>

      <div className="mb-8 flex gap-6 border-b border-line">
        {(
          [
            ["works", "İşler"],
            ["messages", "Mesajlar"],
          ] as const
        ).map(([value, label]) => (
          <button
            key={value}
            type="button"
            onClick={() => setSekme(value)}
            className={`-mb-px cursor-pointer border-b-2 pb-3 text-[15px] transition-colors ${
              sekme === value
                ? "border-accent text-ink"
                : "border-transparent text-ink3 hover:text-ink"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {sekme === "works" ? <WorksPanel /> : <MessagesPanel />}
    </Container>
  );
}
