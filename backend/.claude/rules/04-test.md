# 04 — Test

## Test Piramidi

| Tür | Ne test eder | Hız | Sayı |
|---|---|---|---|
| Unit | service iş kuralı, DB yok | ms | çok |
| API | `TestClient` ile router: JSON, status, doğrulama | ~100ms | orta |
| Integration | testcontainers ile gerçek Postgres | ~10sn | az |

**Neden piramit?** Her şeyi integration test yaparsan test paketi dakikalarca
sürer ve çalıştırmayı bırakırsın. Çalıştırılmayan test, testsizlikten beterdir —
yanlış güven verir.

## Kurallar

- Test isimleri davranışı anlatır:
  `test_yayinlanmamis_is_public_listede_gorunmez()` ✅ / `test_create_2()` ❌
- **Arrange-Act-Assert** düzeni korunur, aralara boş satır konur.
- Bir test **tek** davranış doğrular. Assert yığmak hangi kuralın kırıldığını gizler.
- Testler birbirinin sırasına bağlı olamaz. Her test kendi verisini kurar.

## Veritabanı Testleri: testcontainers

SQLite ile Postgres testi **yapılmaz.**

**Neden?** SQLite farklı bir SQL lehçesi konuşur. Postgres'e özgü şeyler
(`timestamptz`, `ILIKE`, `jsonb`, gerçek enum davranışı) SQLite'ta ya çalışmaz
ya farklı davranır. Test yeşil yanar, prod kırılır — en kötü senaryo.

```python
@pytest.fixture(scope="session")
def postgres():
    with PostgresContainer("postgres:16-alpine") as pg:
        yield pg
```

> testcontainers **Docker daemon'ın çalışıyor olmasını** gerektirir.
> Docker kapalıysa bu testler çalışmaz — atlanmış testi "geçti" diye raporlama.

## FastAPI Testi

`TestClient` gerçek HTTP katmanından geçer; router + şema + doğrulama birlikte
test edilir. DB bağımlılığı `dependency_overrides` ile değiştirilir:

```python
app.dependency_overrides[get_db] = lambda: test_session
```

**Neden monkeypatch değil?** `dependency_overrides` FastAPI'nin resmi yoludur,
test bitince temizlenir ve uygulama kodunda test'e özel dal açmaz.

## Mock Kullanımı

- Mock'lanan tek şey **dış sınır**: repository, e-posta gönderici, HTTP istemcisi.
- Kendi şemanı, modelini, enum'unu mock'lama — gerçeğini kullan.
- Mock sayısı artıyorsa bu bir sinyal: fonksiyon çok fazla şeye bağımlı, böl.

## Kapsam

Yüzde hedefi kovalanmaz. Şunlar **mutlaka** test edilir:
- Her iş kuralı (yayın durumu süzgeci, geçersiz durum geçişi, sıralama mantığı)
- Her doğrulama kuralı en az bir negatif senaryoyla
- Her hata yolu (404, 409, 422) en az bir testle

Pydantic'in kendi doğrulaması, framework davranışı, getter/setter test edilmez —
onları kütüphane sahipleri test ediyor.

## Bug Bulunduğunda

Önce hatayı **kanıtlayan başarısız test** yazılır, sonra düzeltme yapılır.

**Neden?** Test önce yazılmazsa doğru şeyi düzelttiğini bilemezsin ve aynı hata
ileride sessizce geri gelir.
