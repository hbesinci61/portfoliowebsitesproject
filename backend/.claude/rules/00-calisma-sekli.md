# 00 — Çalışma Şekli

## Öğretme Modu (bu projede zorunlu)

Repo sahibi öğrenci; Python'da ilerliyor, **backend kavramları yeni**. Bu yüzden:

1. **Her önemli kararda kısa gerekçe ver.** "Neden bu anotasyon", "neden bu katman",
   "neden bu tip". 1-3 cümle yeter, ders anlatma.
2. **Önemli karar nedir?** Geri dönmesi maliyetli olan her şey: veri tipi seçimi,
   ilişki yönü, transaction sınırı, API sözleşmesi, bağımlılık ekleme.
   Değişken adı veya import sırası "önemli karar" değildir — onları sessizce yap.
3. **Alternatifi olan yerde alternatifi söyle.** "X kullandım, Y de olurdu, farkı şu."
4. **Sihir açıklanmalı.** FastAPI ve SQLAlchemy görünmez iş yapar: `Depends()`
   çözümlemesi, Pydantic'in otomatik doğrulaması, session yaşam döngüsü,
   lazy loading, `commit()` anında ne olduğu. Bunları yazarken belirt.
5. **Python'da bilinen bir kavram varsa ona bağla.** "Bu, Flask'taki şuna benziyor"
   ya da "Django ORM'de karşılığı bu" demek yeni kavramı hızlı oturtur.

## Kapsam Disiplini

- İstenmeyen özelliği ekleme. YAGNI.
- İstenmeyen dosyayı oluşturma (özellikle README, örnek dosyalar).
- Bir sorun fark edip düzeltmek istiyorsan **önce söyle**, tek başına kapsamı genişletme.

## Doğrulama

- "Çalışıyor" demeden önce komutu **çalıştır** ve çıktısını göster.
- Test geçmiyorsa geçtiğini söyleme; çıktıyı olduğu gibi paylaş.
- Kurulu olmayan bir aracın (psql, docker) komutunu "çalışır" varsayma.
- Sürüm/destek durumu gibi zamana bağlı bilgileri **hafızadan söyleme, doğrula.**
  (Bu projede Spring Boot 3.5'in desteğinin bittiği bu şekilde kaçırıldı.)
