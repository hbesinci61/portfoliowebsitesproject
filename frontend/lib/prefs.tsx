"use client";

/**
 * Dil ve tema tercihi — uygulama genelinde paylaşılan durum.
 *
 * NEDEN useSyncExternalStore, useState + useEffect DEĞİL?
 *
 * İlk yazımda "useEffect içinde localStorage oku, setState et" yapmıştım.
 * Çalışır ama iki sorunu var:
 *   1. React bunu "cascading render" olarak uyarır — sayfa bir kez varsayılanla,
 *      bir kez de gerçek tercihle render edilir.
 *   2. Kullanıcı koyu tema seçmişse önce AÇIK tema görünür, sonra koyuya döner.
 *      Göz alıcı bir titreme (flash of wrong theme).
 *
 * useSyncExternalStore tam bu iş için var: "React dışında yaşayan bir veriye
 * abone ol". Sunucu render'ı için ayrı bir anlık görüntü (snapshot) verir,
 * hydration sonrası gerçek değere geçer. Tema titremesini ise layout.tsx'teki
 * satır içi script çözüyor — React yüklenmeden önce çalışır.
 */

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useSyncExternalStore,
  type ReactNode,
} from "react";

import { COPY, type Copy } from "@/content/copy";
import type { Lang } from "@/content/sectors";

type Theme = "light" | "dark";

export const LANG_KEY = "hb-lang";
export const THEME_KEY = "hb-theme";

// --- Basit bir dış depo (external store) --------------------------------
// Aboneleri tutar; değer değişince hepsini uyarır.

const listeners = new Set<() => void>();

function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  // Diğer sekmelerde yapılan değişikliği de yakala.
  window.addEventListener("storage", listener);
  return () => {
    listeners.delete(listener);
    window.removeEventListener("storage", listener);
  };
}

function emit(): void {
  for (const l of listeners) l();
}

function readLang(): Lang {
  const v = localStorage.getItem(LANG_KEY);
  return v === "en" ? "en" : "tr";
}

function readTheme(): Theme {
  const v = localStorage.getItem(THEME_KEY);
  if (v === "dark" || v === "light") return v;
  return window.matchMedia("(prefers-color-scheme: dark)").matches
    ? "dark"
    : "light";
}

// Sunucuda localStorage yok. Sunucu anlık görüntüsü SABİT olmalı —
// her çağrıda farklı değer dönerse React sonsuz döngüye girer.
const serverLang = (): Lang => "tr";
const serverTheme = (): Theme => "light";

// --- Context ------------------------------------------------------------

type Prefs = {
  lang: Lang;
  theme: Theme;
  t: Copy;
  toggleLang: () => void;
  toggleTheme: () => void;
};

const PrefsContext = createContext<Prefs | null>(null);

export function PrefsProvider({ children }: { children: ReactNode }) {
  const lang = useSyncExternalStore(subscribe, readLang, serverLang);
  const theme = useSyncExternalStore(subscribe, readTheme, serverTheme);

  const toggleLang = useCallback(() => {
    localStorage.setItem(LANG_KEY, readLang() === "tr" ? "en" : "tr");
    emit();
  }, []);

  const toggleTheme = useCallback(() => {
    localStorage.setItem(THEME_KEY, readTheme() === "light" ? "dark" : "light");
    emit();
  }, []);

  // Bu effect DIŞ SİSTEMİ (DOM) React durumuyla eşitliyor — effect'in
  // asıl amacı budur ve setState çağırmadığı için sorun teşkil etmez.
  useEffect(() => {
    const root = document.documentElement;
    if (theme === "dark") root.setAttribute("data-hb-theme", "dark");
    else root.removeAttribute("data-hb-theme");
  }, [theme]);

  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);

  return (
    <PrefsContext.Provider
      value={{ lang, theme, t: COPY[lang], toggleLang, toggleTheme }}
    >
      {children}
    </PrefsContext.Provider>
  );
}

export function usePrefs(): Prefs {
  const ctx = useContext(PrefsContext);
  if (!ctx) {
    // Provider dışında kullanmak sessizce undefined dönmemeli —
    // hatayı erken ve anlaşılır biçimde ver.
    throw new Error("usePrefs, PrefsProvider içinde kullanılmalı.");
  }
  return ctx;
}
