/**
 * Backend istemcisi. Tüm ağ çağrıları buradan geçer — component'ler fetch çağırmaz.
 *
 * Neden tek yerde? Taban URL, hata biçimi ve zaman aşımı tek noktada tanımlı olur;
 * backend sözleşmesi değişince tek dosya güncellenir.
 */

import type { ContactMessageRequest, Work } from "@/types/work";

// 8000 = uvicorn'un varsayılan portu. (8080 Java/Spring'in varsayılanıdır —
// proje Python'a geçerken burası güncellenmezse istekler boşluğa gider.)
const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

/** RFC 9457 Problem Details — backend'in döndüğü hata gövdesi */
export type ProblemDetail = {
  type?: string;
  title?: string;
  status?: number;
  detail?: string;
  instance?: string;
};

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly problem: ProblemDetail | null,
  ) {
    super(problem?.detail ?? problem?.title ?? `İstek başarısız (${status})`);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });

  if (!res.ok) {
    let problem: ProblemDetail | null = null;
    try {
      const body = await res.text();
      if (body) problem = JSON.parse(body) as ProblemDetail;
    } catch {
      // Gövde JSON değilse yut — status kodu zaten bilgiyi taşıyor.
    }
    throw new ApiError(res.status, problem);
  }

  // GÖVDESİZ YANITLAR
  //
  // Sadece `res.status === 204` kontrolü YETMEZ. Bu hata gerçekten yaşandı:
  // POST /contact-messages 201 + BOŞ gövde döner. res.json() boş gövdede
  // SyntaxError fırlatır, biz de bunu "istek başarısız" sanıp kullanıcıya
  // hata gösterdik — oysa mesaj veritabanına yazılmıştı.
  //
  // Bu hata türü en sinsisidir: kullanıcı gitmedi sanıp tekrar gönderir,
  // sen aynı mesajı iki kez alırsın.
  //
  // Doğru ölçüt status kodu değil, gövdenin gerçekten boş olup olmadığı.
  const text = await res.text();
  if (text.length === 0) return undefined as T;
  return JSON.parse(text) as T;
}

/**
 * Bir sektörün yayınlanmış işleri.
 *
 * ÖNBELLEK YOK — `cache: "no-store"`. Bu bilinçli bir GERİ ADIM.
 *
 * Önce `revalidate: 300` ile önbelleğe alıyorduk. Sonuç: panelden iş eklenince
 * site 5 dakikaya kadar eskiyi gösteriyordu ve "site bozuk" hissi veriyordu.
 * Talep üzerine yenileme (revalidateTag/revalidatePath) denendi, Next 16'nın
 * yeniden tasarlanan önbellek API'sinde bu kurulumda çalışmadı.
 *
 * Karar: önbelleği tamamen kaldırmak. Gerekçe ölçek — site günde birkaç yüz
 * istek alacak ve bu sorgu tek bir indeksli SELECT. Önbellek buradan kayda
 * değer bir hız kazandırmıyordu; karşılığında gerçek bir kullanım sorunu ve
 * anlaşılması zor bir davranış getiriyordu.
 *
 * Trafik ciddi biçimde artarsa önbellek geri gelmeli — ama o zaman
 * "yeni içerik ne zaman görünecek" sorusunun cevabı da tasarlanmalı.
 */
export async function getWorks(sectorEnum: string): Promise<Work[]> {
  return request<Work[]>(`/api/v1/works?sector=${encodeURIComponent(sectorEnum)}`, {
    cache: "no-store",
  });
}

/** İletişim formu gönderimi. Başarılıysa 201 döner, gövde yoktur. */
export async function sendContactMessage(
  body: ContactMessageRequest,
): Promise<void> {
  await request<void>("/api/v1/contact-messages", {
    method: "POST",
    body: JSON.stringify(body),
    cache: "no-store",
  });
}
