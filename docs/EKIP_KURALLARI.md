# Ekip Çalışma Kuralları ve Dosya Sahipliği

> **Sahibi:** K6 (koordinasyon). Değişiklik önerisi herkes yapabilir; karar Salı/Cuma toplantısında verilir.

## 1. Temel kurallar

1. **Her dosyanın tek bir sahibi vardır** (aşağıdaki tablo). Sahibi olmadığın dosyayı **değiştirme**.
2. **Herkes kendi branch'inde çalışır.** Branch adı `k<n>/<kisa-is-adi>` (ör. `k2/son-islem-kurallari`). `main`'e doğrudan push yok.
3. **Başkasının dosyasında değişiklik gerekiyorsa:** değişikliği kendin yapma. GitHub'da **issue** aç (şablon §4), dosya sahibini etiketle. Sahip değişikliği kendi branch'inde yapar. Aynı istek `docs/BULGULAR.md`'ye de satır olarak yazılır (issue isteğe bağlı bildirimdir, kayıt BULGULAR'dadır).
4. **Arayüzler sabittir.** Fonksiyon adları, JSON alanları, CSV sütunları `docs/ARAYUZLER.md`'de tanımlıdır. Değiştirmek için üreten + tüketen + K6 onayı.
5. **Herkes kendi PR'ını kendisi merge eder; onay gerekmez.** Akış: branch → PR aç → kendi testlerin ve `sahiplik.py --degisenler` temiz → **Squash and merge**. PR yine de açılır: geçmiş okunur kalır ve ekip ne değiştiğini görür.
6. **Her görev test edilerek biter (merge'den önce).** Plan dosyasında checkbox `[x]` yapılırken yanına **kanıt** (dosya yolu, test çıktısı, commit) yazılır. Kanıtsız `[x]` geçersizdir.
7. **Başkasının işi "tamamlandı" yazılmaz.** Bir kişinin çıktısını kullanan kişi, kendi planında yalnızca "girdi geldi ve doğruladım" diye işaretler; üretenin planına dokunmaz.
8. **Veri ve ağırlıklar GitHub'a konmaz.** Drive'da durur. Tufts dosyaları hiçbir koşulda depoya, rapor eklerine veya açık klasörlere konmaz.
9. **Test seti disiplini:** DENTEX 250'lik test setine yalnızca K6, 16 Aralık'taki nihai koşuda, bir kez bakar.
10. **Rastgelelik ve sürüm:** `seed=42`; kütüphane sürümleri `requirements.txt`'te sabit (K6).
11. **Başkasını ilgilendiren bulgu `docs/BULGULAR.md`'ye yazılır.** İşlem gerektiren her bulgu, istek ya da soru (Tarih, Kimden, Kime, Bulgu, Gereken, Durum) satırı olarak eklenir. PR açıklamasında yalnızca bu satıra gönderme yapılır; not PR'da tek başına bırakılmaz. Satırı "Kimden" ekler; "Durum" hücresini yalnızca "Kime" değiştirir ve işi bitirdiği değişiklikte `kapandı (tarih, kanıt)` yapar. Satır silinmez.
12. **Çalışma döngüsü:**
    - **İşe başlarken:** `PROJECT_STATUS.md` §2'de üzerinde çalıştığın paketi 🟦 yap. Böylece kimin neyle uğraştığı görünür.
    - **İş bitince:** Bitirdiğin adımları **aynı commit'te** `plans/K<n>.md`'de kanıtıyla `[x]` yap (`ilerleme.py --kim K<n> --yaz`), `PROJECT_STATUS.md`'deki kendi satırını (paket durumu, ilerleme, sıradaki iş) güncelle ve sana yazılmış ilgili `docs/BULGULAR.md` satırını `kapandı (tarih, kanıt)` yap. İşaretleme ayrı bir commit ya da ayrı bir görev değildir.
    - **Başkasını ilgilendiren**, işlem gerektiren her şey (bulgu, istek, soru, haber verme) `docs/BULGULAR.md`'ye yazılır: "Kime" kişiyi, "Gereken" o kişinin ne yapması gerektiğini açıkça söyler (madde 11).
    - Commit'ten önce `/kontrol` bu üçünü denetler; eksik varsa uyarır.

## 2. Dosya sahipliği tablosu

`*` tek klasör düzeyinde, `**` alt klasörler dahil her şey. Bir dosya birden fazla desenle eşleşiyorsa **hata**dır; `python .claude/skills/proje-yoneticisi/scripts/sahiplik.py --denetle` bunu yakalar.

<!-- SAHIPLIK-BASLANGIC -->
| Desen | Sahip | Not |
|---|---|---|
| `src/data/**` | K1 | indirme, JSON→YOLO, sızıntı kontrolü, istatistik, CLAHE ön işleme |
| `src/hata_analizi/**` | K1 | Tufts yan yana hata panelleri |
| `tests/test_veri_*.py` | K1 | |
| `notebooks/01_veri.ipynb` | K1 | |
| `notebooks/07_hata_analizi.ipynb` | K1 | |
| `configs/clahe.yaml` | K1 | |
| `results/veri/**` | K1 | |
| `results/hata_analizi/**` | K1 | yalnızca DENTEX görselleri; Tufts görselleri Drive'da |
| `docs/TEMIZ_KURULUM_TESTI.md` | K1 | |
| `src/train/**` | K2 | ortak eğitim sarmalayıcısı (K3 de **çağırır**, değiştirmez) |
| `src/postprocess/numaralandirma.py` | K2 | |
| `configs/dis_bulucu*.yaml` | K2 | |
| `configs/esik_dis.yaml` | K2 | |
| `tests/test_numaralandirma.py` | K2 | |
| `tests/test_egit.py` | K2 | |
| `notebooks/02_dis_bulucu.ipynb` | K2 | |
| `results/dis_bulucu/**` | K2 | |
| `src/postprocess/birlestirme.py` | K3 | |
| `src/report/**` | K3 | rapor JSON'u, görsel, şema doğrulayıcı, DENTEX hata analizi |
| `configs/tani_bulucu*.yaml` | K3 | |
| `configs/esik_tani.yaml` | K3 | |
| `tests/test_birlestirme.py` | K3 | |
| `tests/test_rapor.py` | K3 | |
| `notebooks/03_tani.ipynb` | K3 | |
| `results/tani_bulucu/**` | K3 | |
| `results/dentex_hata/**` | K3 | |
| `demo/**` | K3 | isteğe bağlı Gradio demosu |
| `src/tufts/**` | K4 | |
| `configs/kategori_esleme.yaml` | K4 | |
| `tests/test_tufts_*.py` | K4 | |
| `notebooks/04_tufts.ipynb` | K4 | |
| `docs/TUFTS_VERI_YAPISI.md` | K4 | |
| `docs/KATEGORI_ESLEME.md` | K4 | |
| `results/tufts/**` | K4 | yalnızca sayısal CSV'ler |
| `src/analysis/**` | K5 | göz oranı, taban haritalar, benzerlik ölçütleri, testler |
| `tests/test_analiz_*.py` | K5 | |
| `notebooks/05_analiz.ipynb` | K5 | |
| `results/analiz/**` | K5 | |
| `README.md` | K6 | |
| `requirements.txt` | K6 | |
| `pytest.ini` | K6 | test ayarı |
| `.gitignore` | K6 | |
| `CLAUDE.md` | K6 | |
| `src/__init__.py` | K6 | |
| `src/common/**` | K6 | fdi, sabitler, yollar, deney_kaydi |
| `src/eval/**` | K6 | DENTEX değerlendirme kodu |
| `src/pipeline.py` | K6 | |
| `src/dikkat/eigencam.py` | K1 | EigenCAM sarmalayıcısı + katman seçimi (K6'dan devredildi) |
| `src/dikkat/tufts_haritalari.py` | K2 | EigenCAM'i Tufts'ta toplu çalıştırma (S10); K1'in fonksiyonunu **çağırır** |
| `src/dikkat/gradcam.py` | K2 | (ops.) kutuya özgü Grad-CAM |
| `src/dikkat/__init__.py` | K6 | paket dosyası (çok sahipli klasör) |
| `tests/test_fdi.py` | K6 | |
| `tests/test_ortak.py` | K6 | sabitler, yollar, deney kaydı |
| `tests/test_pipeline.py` | K6 | |
| `tests/test_dikkat.py` | K1 | |
| `tests/test_gradcam.py` | K2 | (ops.) |
| `tests/test_eval.py` | K6 | |
| `notebooks/06_dikkat.ipynb` | K1 | |
| `results/dikkat/*` | K1 | `katman_secimi.md` vb.; yalnızca DENTEX görselleri/sayılar |
| `results/dikkat/gradcam/**` | K2 | (ops.) |
| `results/dentex_test/**` | K6 | nihai test ve yarışma kıyas tablosu |
| `results/deneyler.csv` | K6 | birleştirilmiş kayıt (otomatik üretilir) |
| `rapor/ana_rapor.md` | K3 | bölümleri birleştirir (K6'dan devredildi); sayı tutarlılığını K6 kontrol eder |
| `sunum/**` | K6 | sunum dosyaları, prova planı; ekip içeriği `rapor/bolumler/K<n>_sunum.md` ile teslim eder |
| `docs/ARAYUZLER.md` | K6 | değişiklik için üreten+tüketen onayı |
| `docs/EKIP_KURALLARI.md` | K6 | |
| `.claude/**` | K6 | Skill ve komutlar |
| `.github/**` | K6 | |
| `results/deneyler/K1.csv` | K1 | |
| `results/deneyler/K2.csv` | K2 | |
| `results/deneyler/K3.csv` | K3 | |
| `results/deneyler/K4.csv` | K4 | |
| `results/deneyler/K5.csv` | K5 | |
| `results/deneyler/K6.csv` | K6 | |
| `rapor/bolumler/K1_*.md` | K1 | |
| `rapor/bolumler/K2_*.md` | K2 | |
| `rapor/bolumler/K3_*.md` | K3 | |
| `rapor/bolumler/K4_*.md` | K4 | |
| `rapor/bolumler/K5_*.md` | K5 | |
| `rapor/bolumler/K6_*.md` | K6 | |
| `plans/K1.md` | K1 | kapsam değişikliği: K6 + ekip onayı |
| `plans/K2.md` | K2 | 〃 |
| `plans/K3.md` | K3 | 〃 |
| `plans/K4.md` | K4 | 〃 |
| `plans/K5.md` | K5 | 〃 |
| `plans/K6.md` | K6 | 〃 |
| `rapor/ilerleme/K1_*.md` | K1 | `/rapor` çıktıları |
| `rapor/ilerleme/K2_*.md` | K2 | |
| `rapor/ilerleme/K3_*.md` | K3 | |
| `rapor/ilerleme/K4_*.md` | K4 | |
| `rapor/ilerleme/K5_*.md` | K5 | |
| `rapor/ilerleme/K6_*.md` | K6 | |
| `src/postprocess/__init__.py` | K6 | paket dosyası (iki sahipli klasör) |
| `notebooks/.gitkeep` | K6 | klasör iskeleti |
| `tests/.gitkeep` | K6 | 〃 |
| `configs/.gitkeep` | K6 | 〃 |
| `rapor/bolumler/.gitkeep` | K6 | 〃 |
| `rapor/ilerleme/.gitkeep` | K6 | 〃 |
| `PROJECT_STATUS.md` | ORTAK | herkes **yalnızca kendi satırını** günceller; yapı K6'da |
| `docs/BULGULAR.md` | ORTAK | herkes satır ekler; Durum hücresini yalnızca "Kime" sütunundaki kişi değiştirir; satır silinmez |
<!-- SAHIPLIK-BITIS -->

**Ortak (ORTAK) dosya kuralı:** `PROJECT_STATUS.md`'de herkes sadece kendi `K<n>` satırlarını ve kendi engel kaydını düzenler. Böylece aynı satırda merge çakışması olmaz. `docs/BULGULAR.md`'de herkes yeni satır ekler; var olan satırlarda yalnızca kendisine yazılmış satırın Durum hücresini değiştirir.

**Okuma serbesttir:** Herkes her dosyayı okuyabilir ve kendi koduna `import` edebilir. Kural yalnızca **yazma** içindir.

**Sunum içeriği teslimi:** Kişiler `sunum/` altına yazmaz. İçeriklerini kendi `rapor/bolumler/K<n>_sunum.md` dosyasında verir (sonuç tablosu yolları, 1–2 slaytlık özet, görsel yolları); K6 bunları `sunum/` altında birleştirir. Tufts röntgeni, maskesi veya göz haritası içeren görsel depoya girmez; Drive'da `<KOK>/outputs/sunum/K<n>/` altında (kısıtlı paylaşım) durur, md dosyasında yalnızca yolu yazılır.

## 3. İnceleme eşleri (isteğe bağlı)

Onay zorunlu değildir. Aşağıdaki eşler, bir göz daha istendiğinde ya da PR **başkasının kullandığı bir arayüzü** (S0–S12) etkilediğinde haber verilecek kişilerdir — çünkü çıktını kullanan onlardır:

| Yazan | İnceleme eşi | Neden |
|---|---|---|
| K1 | K2 | K2, K1'in YOLO verisini ilk kullanan |
| K2 | K3 | K3, K2'nin son işlem çıktısını birleştirir |
| K3 | K4 | K4, rapor JSON'unu Tufts'ta okur |
| K4 | K5 | K5, Tufts yükleyiciyi ve eşleşme CSV'sini okur |
| K5 | K6 | K6, analiz sonuçlarını rapora koyar |
| K6 | K1 | K1, README'ye göre temiz kurulum testini yapar |

`PROJECT_STATUS.md`'de bir paketi **✅** yapan kişi paketin sahibidir; şart, plan dosyasında her adımın kanıtının (dosya, test çıktısı, commit) yazılmış olmasıdır.

## 4. Başkasının dosyası için değişiklik isteği (issue şablonu)

```
Başlık: [K<istekte bulunan> → K<sahip>] <dosya yolu>: <kısa özet>

Neden gerekli: ...
Önerilen değişiklik (fonksiyon/alan/sütun düzeyinde): ...
Etkilenen arayüz (docs/ARAYUZLER.md → S?): ...
Beni ne kadar engelliyor: engellemiyor / yavaşlatıyor / tamamen engelliyor
Geçici çözümüm (sahibin dosyasına dokunmadan): ...
```

## 5. Git akışı (herkes için aynı)

```bash
git checkout main && git pull                 # her güne bununla başla
git checkout -b k3/birlestirme                # yeni iş = yeni branch
# ... çalış ...
git add src/postprocess/birlestirme.py tests/test_birlestirme.py   # sadece kendi dosyaların
git commit -m "K3: IoU ile tanı-diş eşleştirme ve düşük güven işareti"
git push -u origin k3/birlestirme
# GitHub'da PR aç → testler temizse "Squash and merge" ile kendin birleştir
```

- `git add .` kullanma; yalnızca kendi dosyalarını ekle. PR'dan önce:
  `python .claude/skills/proje-yoneticisi/scripts/sahiplik.py --kim K3 --degisenler`
  komutu başkasına ait dosya değiştirdiysen uyarır.
- Commit mesajı: `K<n>: <ne yapıldı>` (Türkçe, emir kipi değil, kısa).
- Notebook'ları commit'lemeden önce çıktıları temizle (Colab: *Edit → Clear all outputs*). Tufts görüntüsü içeren çıktı **asla** commit'lenmez.

## 6. Toplantılar

- **Salı (açılış):** Herkes `/durum` çıktısını getirir; haftanın görevleri ve arayüz değişiklikleri.
- **Cuma (ara kontrol):** Engeller, arayüz değişiklikleri, `PROJECT_STATUS.md` güncellemesi.
