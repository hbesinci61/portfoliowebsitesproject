/**
 * Admin API istemcisi — token gerektiren uçlar.
 *
 * TOKEN NEREDE SAKLANIYOR VE NEDEN?
 * sessionStorage kullanıyoruz. Seçenekler ve takasları:
 *
 *   localStorage    — sekme kapansa da kalır. En rahat ama en riskli:
 *                     sitede bir XSS açığı olursa saldırgan token'ı okur.
 *   sessionStorage  — sekme kapanınca silinir. XSS riski aynı ama pencere dar.
 *   httpOnly cookie — JavaScript hiç göremez, XSS'e karşı en güçlüsü.
 *                     Backend'in Set-Cookie döndürmesi ve CSRF koruması gerekir.
 *
 * Tek yöneticili bir portfolyo paneli için sessionStorage kabul edilebilir.
 * Panel büyürse ya da birden fazla kullanıcı olursa doğru adım httpOnly
 * cookie'ye geçmektir — o zaman burası ve backend'deki login birlikte değişir.
 */

import { ApiError, type ProblemDetail } from "@/lib/api";
import type { SectorEnum, WorkTag } from "@/types/work";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const TOKEN_KEY = "hb-admin-token";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return sessionStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string): void {
  sessionStorage.setItem(TOKEN_KEY, token);
}

export function clearToken(): void {
  sessionStorage.removeItem(TOKEN_KEY);
}

async function adminRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const token = getToken();
  if (!token) throw new ApiError(401, null);

  const res = await fetch(`${BASE_URL}${path}`, {
    ...init,
    cache: "no-store",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
      ...init?.headers,
    },
  });

  if (!res.ok) {
    // 401 = token süresi doldu ya da geçersiz. Sakladığımız değeri temizliyoruz
    // ki kullanıcı her istekte aynı hatayı almasın, giriş ekranına düşsün.
    if (res.status === 401) clearToken();

    let problem: ProblemDetail | null = null;
    try {
      const body = await res.text();
      if (body) problem = JSON.parse(body) as ProblemDetail;
    } catch {
      // gövde JSON değilse yut
    }
    throw new ApiError(res.status, problem);
  }

  // Gövdesiz yanıt kontrolü — DELETE 204 döner (bkz. lib/api.ts'teki not).
  const text = await res.text();
  if (text.length === 0) return undefined as T;
  return JSON.parse(text) as T;
}

// --- Kimlik doğrulama ---------------------------------------------------

export async function login(username: string, password: string): Promise<void> {
  const res = await fetch(`${BASE_URL}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
    cache: "no-store",
  });

  if (!res.ok) {
    let problem: ProblemDetail | null = null;
    try {
      const body = await res.text();
      if (body) problem = JSON.parse(body) as ProblemDetail;
    } catch {
      // yut
    }
    throw new ApiError(res.status, problem);
  }

  const data = (await res.json()) as { access_token: string };
  setToken(data.access_token);
}

/**
 * Elimizdeki token hâlâ geçerli mi?
 *
 * NEDEN GEREKLİ? Panel şimdiye kadar yalnızca "token VAR mı" diye bakıyordu.
 * Token bir saat sonra geçersizleşiyor ama tarayıcıda durmaya devam ediyor;
 * kullanıcı panele giriyor, her istek 401 alıyor ve ekranda ard arda hata
 * mesajları beliriyordu. Sebebi anlaşılmıyordu.
 *
 * Bu kontrol geçersiz tokenı ÖNCEDEN yakalar ve giriş ekranına yönlendirir.
 */
export async function tokenGecerliMi(): Promise<boolean> {
  if (!getToken()) return false;
  try {
    await adminRequest<{ username: string }>("/api/v1/auth/me");
    return true;
  } catch {
    // adminRequest 401'de saklanan tokenı zaten temizliyor.
    return false;
  }
}

// --- Works --------------------------------------------------------------

/** Admin listesi: public'ten farkı taslakları da göstermesi. */
export type AdminWork = {
  id: number;
  sector: SectorEnum;
  title: string;
  url: string;
  coverUrl: string | null;
  tag: WorkTag | null;
  year: number | null;
  displayOrder: number;
  published: boolean;
};

export type WorkInput = Omit<AdminWork, "id">;

export function listWorks(sector: SectorEnum): Promise<AdminWork[]> {
  return adminRequest<AdminWork[]>(`/api/v1/admin/works?sector=${sector}`);
}

// NOT: Burada bir zamanlar "önbelleği tazele" çağrısı vardı. Artık gerek yok —
// public sektör sayfaları önbelleğe alınmıyor (bkz. lib/api.ts → getWorks),
// yani kaydettiğin iş bir sonraki sayfa yüklemesinde zaten görünür.

export function createWork(data: WorkInput): Promise<AdminWork> {
  return adminRequest<AdminWork>("/api/v1/admin/works", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function updateWork(id: number, data: WorkInput): Promise<AdminWork> {
  return adminRequest<AdminWork>(`/api/v1/admin/works/${id}`, {
    method: "PUT",
    body: JSON.stringify(data),
  });
}

export function deleteWork(id: number): Promise<void> {
  return adminRequest<void>(`/api/v1/admin/works/${id}`, { method: "DELETE" });
}

// --- Mesajlar -----------------------------------------------------------

export type MessageStatus = "NEW" | "READ" | "ARCHIVED";

export type AdminMessage = {
  id: number;
  name: string;
  email: string;
  businessName: string | null;
  message: string;
  lang: string;
  status: MessageStatus;
  createdAt: string;
};

export function listMessages(status?: MessageStatus): Promise<AdminMessage[]> {
  const q = status ? `?status=${status}&size=50` : "?size=50";
  return adminRequest<AdminMessage[]>(`/api/v1/admin/contact-messages${q}`);
}

export function setMessageStatus(
  id: number,
  status: MessageStatus,
): Promise<AdminMessage> {
  return adminRequest<AdminMessage>(
    `/api/v1/admin/contact-messages/${id}/status`,
    { method: "PATCH", body: JSON.stringify({ status }) },
  );
}
