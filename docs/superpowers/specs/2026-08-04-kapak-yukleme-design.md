# Panelden Kapak Yükleme (Görsel + Video)

**Tarih:** 2026-08-04
**Durum:** Onaylandı, uygulanmayı bekliyor

## Sorun

Yönetim panelindeki kapak alanı bir **metin kutusu**: bir adres yapıştırman
gerekiyor. Yani görseli önce başka bir yere koyup adresini almalısın. Repo
sahibi sürekli yeni iş ekleyecek; her seferinde bu ara adım hem yavaş hem de
"görseli nereye koyacağım" sorusunu her defasında yeniden doğuruyor.

**İstenen:** Panelden dosyayı seç, kaydet, sitede görünsün. Görsel ve video.

## Kısıt: sunucu dosya saklayamaz

Backend Vercel'de **serverless** çalışıyor; dosya sistemi salt okunur ve her
çağrı ayrı bir örnekte koşabilir. Yüklenen dosya sunucuda tutulamaz — bir
depolama servisine gitmek zorunda.

İkinci kısıt sınırı belirliyor: Vercel'de **sunucudan geçen isteğin gövde
sınırı ~4.5 MB**. Görsel bu sınırın altında kalır, video kalmaz.

## Seçilen yol: Vercel Blob + istemci yüklemesi

Değerlendirilen üç seçenek:

| Seçenek | Neden seçilmedi / seçildi |
|---|---|
| Repo içi `public/` | Panelden yükleme **imkânsız** — dosya eklemek commit + deploy gerektirir. İsteği karşılamıyor. |
| Cloudinary | Görsel/video optimizasyonu hazır gelir, ama ayrı hesap ve ayrı SDK demek. Kazancı bu ölçekte karşılığını vermiyor. |
| **Vercel Blob** | **Seçildi.** Her şey zaten Vercel'de, ayrı hesap yok. İstemci yükleme akışı dosyayı tarayıcıdan **doğrudan** depolamaya gönderiyor — 4.5 MB sınırı devre dışı kalıyor, video da aynı yoldan geçiyor. |

## Akış

```
Tarayıcı (panel, WorkForm)
   │ 1. dosya seç
   ▼
Next.js route handler  POST /api/kapak-yukle
   │ 2. yetki kontrolü → backend GET /api/v1/auth/me  (Bearer token iletilir)
   │ 3. handleUpload → tek kullanımlık, tip ve boyut sınırlı yükleme jetonu
   ▼
Tarayıcı ──── 4. dosya DOĞRUDAN Blob'a ────▶ Vercel Blob
   │ 5. kalıcı public adres
   ▼
form.coverUrl ──── 6. normal kaydetme ────▶ FastAPI POST/PUT /admin/works
```

**Yetkilendirme neden Next.js tarafında?** Jetonu üreten yerin isteği yapanın
yönetici olduğunu doğrulaması gerekir; doğrulamazsa **herkes** depoya dosya
yükleyebilir. Vercel'in dokümanı da bunu şart koşuyor. Backend'deki `/auth/me`
ucu tam bu iş için yazılmıştı (`app/common/auth.py`, `me()` docstring'i bu
kullanımı öngörüyor) — yeni bir kimlik mekanizması icat edilmiyor.

**Depo `Public` olarak kurulur** ve SDK çağrılarında `access: 'public'`
geçilir. Kapaklar herkese açık bir sitede gösteriliyor; `Private` depoda her
görüntüleme için imzalı adres üretmek gerekirdi ve sektör sayfası bunun için
her kart başına ek bir sunucu işi yapardı. Buraya gizli bir şey konmayacak —
yalnızca yayınlanmak üzere hazırlanmış kapak dosyaları.

**`onUploadCompleted` geri çağrısı kullanılmıyor.** Adresi zaten tarayıcı
alıyor ve formla birlikte kaydediyoruz. Kullansaydık yerel geliştirmede
çalışmazdı: Vercel `localhost`'a istek atamaz, tünel (ngrok) kurmak gerekirdi.
Gereksiz bir bağımlılık.

## Değişmeyenler

- **Veritabanı şeması değişmiyor.** `works.cover_url` zaten adres tutuyor;
  Blob adresi 500 karakter sınırının çok altında. Migration yok.
- **Backend kodu değişmiyor.** Yeni uç, yeni şema, yeni test yok.
- Değişiklik tamamen frontend'de: bir route handler, `WorkForm`'da yükleme
  alanı, `WorkCard`'da video desteği.

## Görsel mi video mu?

Adresin uzantısından belirlenir: `.mp4` / `.webm` → video, diğerleri görsel.

**Neden ayrı bir kolon değil?** Tek bir bilgi için migration + Pydantic şeması
+ frontend tipi + panel alanı güncellemesi gerekirdi. Uzantıya bakmak bu
maliyetin çok altında ve geri dönüşü ucuz: gerekirse sonra kolona çevrilir.
Blob adresleri dosya adını (dolayısıyla uzantıyı) koruduğu için bu güvenli.

Karar tek bir saf fonksiyonda toplanır (`lib/medya.ts` → `videoMu(url)`), çünkü
bu dosyadaki tek gerçek mantık odur ve tek başına test edilebilir olmalıdır.

## Kart davranışı

`WorkCard` şu an düz `<img>` basıyor (`next/image` **kasıtlı olarak**
kullanılmıyor — kapak adresi serbest, uzak host ayarı derdi olmasın diye).
Video adresinde `<video>` basacak:

- `muted` + `playsInline` + `loop` + `autoPlay` — sesli otomatik oynatma
  tarayıcılar tarafından zaten engellenir; sessiz olması şart.
- `preload="metadata"` — tüm videoyu peşinen indirmez.
- `prefers-reduced-motion: reduce` açıksa **otomatik oynatma kapanır**.
  Hareket hassasiyeti olan ziyaretçi için bu bir erişilebilirlik gereği,
  estetik tercih değil.
- Yükleme hatasında mevcut `gorselHatali` düşme davranışı korunur: kapak
  gelmezse kart yer tutucuya döner, kırık ikon göstermez.

## Sınırlar

Jeton üretilirken sunucu tarafında zorlanır (`onBeforeGenerateToken`):

| Tür | İzinli MIME | Üst sınır |
|---|---|---|
| Görsel | `image/jpeg`, `image/png`, `image/webp` | 5 MB |
| Video | `video/mp4`, `video/webm` | 20 MB |

`allowedContentTypes` ve `maximumSizeInBytes` seçenekleri SDK'da mevcut
(2026-07-08 tarihli referans dokümanından doğrulandı). Tarayıcıdaki `accept`
niteliği yalnızca kolaylık; **asıl sınır sunucuda**, çünkü istemciye güvenilmez.

## Risk: video trafiği

Vercel Blob'un Hobby katmanı üçüncü taraf kaynaklara göre **1 GB depolama +
aylık 10 GB trafik** veriyor (resmî fiyat sayfasından değil, ikincil
kaynaklardan; uygulamadan önce panelden teyit edilecek).

Otomatik oynayan bir video **her ziyaretçide yeniden indirilir**. Kaba hesap:
5 MB'lık bir kapak × ayda 2000 sayfa görüntüleme = 10 GB. Yani tek bir video
kapak kotayı doldurabilir.

**Bu yüzden:** video kapak seçici kullanılmalı — her işe değil, öne çıkarmak
istediğin birkaç işe. Sınır sıkışırsa çözüm sırası: (1) videoyu kısalt ve
sıkıştır, (2) `preload="none"` + poster görseli, (3) yalnızca masaüstünde
oynat. Bunların hiçbiri şimdi yazılmıyor; ihtiyaç doğduğunda eklenir.

## Hata yönetimi

- Yükleme başarısızsa form **kaydedilmez**, hata formda görünür. Kapağı
  olmayan yarım kayıt oluşmaz.
- Kaydetme başarısızsa yüklenen dosya Blob'da öksüz kalır (aşağıya bak).
- Yetki hatası (jeton üretilemedi) kullanıcıya "oturumun düşmüş olabilir"
  olarak yansır; panelin mevcut 401 davranışı devreye girer.

## Bilinçli kapsam dışı

- **Öksüz dosya temizliği.** İş silindiğinde ya da kapağı değiştiğinde eski
  dosya Blob'da kalır. Otomatik temizlik, silme akışını backend ile Blob
  arasında bağlamayı gerektirir; birkaç düzine dosyada ölçülebilir bir maliyet
  yok. Gerekirse Vercel panelinden elle silinir.
- **Görsel optimizasyonu / yeniden boyutlandırma.** Yüklenen dosya olduğu gibi
  servis edilir. Kapaklar 1600×1000 WebP olarak hazırlanıyor zaten.
- **Çoklu dosya, sürükle-bırak, kırpma aracı.** YAGNI.
- **E-posta/bildirim.** Bu işin parçası değil.

## Test

Backend değişmediği için yeni backend testi yok.

Frontend'de test koşucusu **kurulu değil** ve bu iş için kurulmayacak — tek
bir yardımcı fonksiyon uğruna test altyapısı getirmek kapsam dışı. `videoMu()`
saf bir fonksiyon olarak ayrılıyor ki ileride koşucu eklendiğinde tek satırla
test edilebilsin.

Doğrulama elle yapılır ve şu adımlardan geçer:

1. Panele gir, yeni iş formunu aç.
2. 5 MB altı bir görsel yükle → önizleme görünür, adres forma düşer.
3. Kaydet → sektör sayfasında kart görselle çıkar.
4. Bir `.mp4` yükle → kartta sessiz ve döngülü oynar.
5. Sınırı aşan bir dosya dene → yükleme reddedilir, hata formda görünür.
6. Çıkış yap, `/api/kapak-yukle` adresine tokensiz istek at → reddedilmeli.

Adım 6 en önemlisi: yükleme ucunun herkese açık kalması, deponun herkes
tarafından doldurulabilmesi demektir.

## Kullanıcının yapacağı kurulum

Vercel'de Blob deposu oluşturmak (birkaç tık). Depo yaratılınca
`BLOB_READ_WRITE_TOKEN` projeye kendiliğinden eklenir. Yerel geliştirme için
`vercel env pull` ile çekilir. Adımlar uygulama sırasında birebir verilecek.

## Uygulama sırası

1. `@vercel/blob` paketini frontend'e ekle.
2. `lib/medya.ts` — `videoMu()` saf fonksiyonu.
3. `app/api/kapak-yukle/route.ts` — yetki kontrolü + `handleUpload`.
4. `components/admin/KapakYukle.tsx` — dosya seçici, ilerleme, önizleme.
5. `WorkForm` — metin kutusunun yanına yükleyiciyi koy (elle adres girme
   seçeneği kalır, dış bağlantılar için kaçış yolu).
6. `WorkCard` — video desteği + `prefers-reduced-motion`.
7. Elle doğrulama (yukarıdaki 6 adım).
