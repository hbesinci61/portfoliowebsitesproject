"use client";

import { usePrefs } from "@/lib/prefs";

/**
 * "Kapak görselleri hazırlanıyor" notu.
 *
 * Ayrı bir istemci bileşeni olmasının sebebi: metin dile bağlı ve dil
 * tercihi tarayıcıda tutuluyor. Sunucu bileşeni içinde sabit yazsaydık
 * kullanıcı EN'e geçtiğinde bu satır Türkçe kalırdı.
 */
export function EmptyNoteText() {
  const { t } = usePrefs();
  return <>{t.emptyNote}</>;
}
