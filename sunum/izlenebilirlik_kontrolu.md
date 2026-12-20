# Sayı izlenebilirliği kontrolü (K6-I1)

Kural: rapordaki ve sunumdaki her sayının bir CSV satırına (ya da CSV'den bir sayıma) izlenebilir olması. Bu dosya kontrolün kaydıdır; sayıları değiştirmez. Düzeltme gereken yer ilgili sahibe `docs/BULGULAR.md` satırıyla yazılır.

## Tur 1 · 2026-12-15 (ana rapor henüz yok, bölüm dosyaları üzerinden)

**Yöntem.** `rapor/bolumler/K1..K5_*.md` ve `K1..K6_sunum.md` dosyalarındaki her sayı (kod blokları, tarihler ve atıf sayfaları hariç) `results/` altındaki CSV, MD, TXT, YAML ve JSON dosyalarında aranır; ondalık yazımı (virgül), yüzde ve yuvarlama dikkate alınır. Eşleşmeyenler elle izlenir. Bu denetim sayının dosyada var olduğunu gösterir; doğru ölçüte ait olduğunu göstermez (onu bölüm sahibi ve K6'nın sunum geri bildirimi kontrol eder).

**Sonuç.** Eşleşmeyen sayıların hepsi CSV'den sayımla türetilmiş ya da `results/` dışı kaynaklı çıktı; tutarsızlık bulunmadı.

| Dosya | Sayı | Kaynak | Sonuç |
|---|---|---|---|
| K4_tufts, K4_sunum, K2_dis_bulucu, K2_sunum | 25.254, 22.408, 20.495, 21.680, 20.269, 728, 226 | `results/tufts/numara_dogrulugu.csv`: 25.254 satır; `model_fdi` dolu 22.408; `dogru` = 1 olan 20.495; `duzeltildi` = False 21.680 (20.269 doğru), True 728 (226 doğru) | Sayımla doğrulandı |
| K4_tufts (Tablo X) | 7170, 3671, 6667, 6268, 1478 | aynı CSV, `tufts_fdi` son hane: kesici (1+2) 7170, köpek 3671, küçük azı (4+5) 6667, büyük azı (6+7) 6268, yirmi yaş (8) 1478 | Sayımla doğrulandı |
| K1_veri, K5_goz_analizi | 2.228 | `results/tufts/eslesme.csv`: 2228 satır | Sayımla doğrulandı |
| K1_veri | 1.553 | `results/veri/goruntu_boyutlari.csv`: 1553 satır (başlık hariç) | Sayımla doğrulandı |
| K1_veri | 693, 1.571 | DENTEX'in kullanılmayan iki alt kümesi; CSV yok (indirilmedi, `PROJECT_STATUS.md` §6) | Dış kaynak (DENTEX veri açıklaması); CSV izi yok, kabul edildi |
| K2_dis_bulucu | 2073–2304, 1941–2117 (val_15 kutuları), 1609 (EigenCAM sütunu) | Drive çıktıları (`<KOK>/outputs/pipeline_val5/val_15.json`, `dikkat_eigencam_tufts.zip`); depoda yok | Drive'da, depoda doğrulanamadı |
| K5_goz_analizi | 0,9998 | K4'ün ölçümü (`docs/TUFTS_VERI_YAPISI.md` §11.4); `results/` altında CSV yok | Dış kaynak (K4 belgesi), CSV izi yok |
| K1_veri, K5_sunum, K4_sunum | 1650 | Panetta ve ark. (2022) atıf sayfa aralığı (1650–1659) | Sayı değil, atıf |

**Önceki geri bildirimlerin kapanışı.** K1'e 2026-12-13'te yazılan `%7,0` ve `1,31×` sayıları artık `results/` altında bir dosyada bulunuyor (K1_sunum eşleşmeyen: 0). K2'nin slayt 5–6 sayıları (K2_sunum eşleşmeyen: 0) ve K3 (K3_tani_rapor, K3_sunum eşleşmeyen: 0) eşleşiyor.

**Henüz doldurulmamış yerler (tur 2'ye kalır).**
- `K3_sunum.md`: `[test sonrası]` (uçtan uca DENTEX skoru val'den test'e).
- `K4_sunum.md`: `[K6-F3 sonrası]`, `K4_tufts.md` §8.2 (düşüş tablosu). Sayılar hazır: periapikal lezyon "değiyor" 12/53 (0,2264), `results/dentex_test/sonuclar.csv`.
- Ana rapor (`rapor/ana_rapor.md`) birleştirilince ve K3-I bitince (26 Aralık) tam tur.

## Tur 1b · 2026-12-17 (K6'nın yeni metinleri)

**Kapsam.** `rapor/bolumler/K6_altyapi_degerlendirme.md` (yeni) ve `rapor/bolumler/K6_sunum.md` (slayt 13 dolduruldu). Aynı yöntem: her sayı `results/` ve `configs/` altında aranır; yüzde yazımı ondalığın 100 katı olarak da denenir.

**Sonuç.** Rapor bölümünde eşleşmeyen sayı yok. `K6_sunum.md`'de üç yüzde eşleşmedi, üçü de CSV'den türetilmiş: %55,1 = `sonuclar.csv` `DuyarlilikDegiyor` çürük 0,5511; %89,9 = gömülü diş 0,8988; %91,5 = `numara_dogrulugu.csv` 20.495 / 22.408 (tur 1'de sayımla doğrulandı). Tek yuvarlama notu: son işlemsiz toplu AR `0,6505` (CSV), rapor bölümünde `0,651` (yarım yukarı).

**Aynı gün kontrol edilen, değişmeyen yerler.** `K3_sunum.md` slayt 7–8 (0,841 · 0,580 · 0,458 · 0,394; 56/101 · 11/32 · 7/32 · 2/101; %94,9; 0,347 → 0,369) `sinif_sonuclari.csv`, `karisiklik_matrisi.csv`, `iou_esik_secimi.csv` ve `kahin_deneyi.csv` ile uyuşuyor; K4 slayt 9–10 (46/217, 30/217, 40/48) `duyarlilik.csv`, `duyarlilik_kati.csv`, `kesif_duyarlilik.csv` ile uyuşuyor. Bütün `K1..K6` bölüm ve sunum dosyalarındaki `results/`, `configs/`, `src/` yolları depoda var; terim sözlüğündeki "kullanma" yazımları yok (tek geçen "ısı haritası", K4'ün veri dosyası biçimini anlatan satırında).

**Hâlâ açık (tur 2):** `K3_sunum.md` `[test sonrası]`, `K4_sunum.md` ve `K4_tufts.md` §8.2 düşüş satırı (periapikal lezyon DENTEX test "değiyor" 12/53 = 0,226; Tufts 0,212). Sahipleri 15 Aralık BULGULAR satırlarıyla bilgilendirildi.

## Tur 1c · 2026-12-18 (K1 ve K4'ün 17–18 Aralık metinleri, K6 slayt 13)

**Kapsam.** `rapor/bolumler/` altındaki 12 dosya, `results/` ve `configs/` değerlerine karşı betikle tarandı (yıl, sayfa ve arXiv numaraları elle ayıklandı).

**Sonuç.** Tutarsızlık bulunmadı. Tur 1'de olmayan sayılar:

| Sayı | Kaynak | Sonuç |
|---|---|---|
| 22.351, 1856, 1816 (K4_tufts) | `results/tufts/numara_dogrulugu.csv` | Sayımla doğrulandı |
| 26.005, 25.999 (K4_tufts) | `docs/TUFTS_VERI_YAPISI.md` (26.005; 6 diş atılınca 25.999) | CSV dışı kaynak |
| 5.135 (K6 bölümü) | `results/dentex_test/kosu_kaydi.md` | Eşleşiyor |
| 12/53, 46/217 (slayt 13, K4) | `results/tufts/dusus.csv` | Eşleşiyor |

**Hâlâ açık (tur 2):** `K3_sunum.md` `[test sonrası]`; ana rapor birleştirilince tam tur.

## Teslim listesi ön kontrolü (K6-I3) · 2026-12-20

Önceki durumun (18 Aralık) yerini alır. K6-I3 açık kalır; son kontrol K3 çıktıları ve sunum geldikten sonra.

| Kalem | Durum | Kanıt / eksik | Kimde |
|---|---|---|---|
| Depo | tamam | `README.md` içindeki yerel bağlantılarda kırık yok | — |
| Depoda Tufts görseli | yok | Adında `tufts` geçen görsel yok; `results/` görselleri (`gorsel_kontrol`, `ornekler_val`, `clahe_ornekler` hariç) ile iki `.pptx` içindeki görseller gözle bakıldı, Tufts röntgeni yok (Tufts grafikleri yalnız sayısal) | — |
| Depoda ağırlık / dizi / arşiv | yok | `git ls-files`: `.pt`, `.pth`, `.onnx`, `.npy`, `.zip` yok | — |
| Ağırlık bağlantısı | tamam | `README.md`'de iki Drive bağlantısı ve MD5 (20 Aralık); dosya adları bağlantılardan doğrulandı, indirip MD5 karşılaştırılmadı | — |
| Sonuç tabloları | tamam | `results/` altında; DENTEX test `results/dentex_test/sonuclar.csv`, Tufts `results/tufts/` | — |
| Örnek raporlar | tamam | `ornek_rapor.json` ve `ornek_rapor_val_0.json` `rapor_dogrula`'dan geçti | — |
| Hata görselleri | tamam (depo) | DENTEX val 20 ve test 23 örnek (`results/dentex_hata/`, K3, 20 Aralık); Tufts panelleri Drive'da, burada doğrulanamadı | — |
| DENTEX atıf ve lisans notu (D-28) | tamam | `dentex_hata/`, `tani_bulucu/`, `gorsel_kontrol/`, `clahe_ornekler/` ve `dikkat/` yanında not var (20 Aralık) | — |
| Rapor | **eksik** | `rapor/ana_rapor.md` iskelet; bölümler yazıldı (K3 test sonuçları 20 Aralık), birleştirme 26 Aralık | K3 |
| Sunum | **kısmen** | ilk sürüm `sunum/final/sunum_v1.{pptx,pdf}` (14 slayt); taslakta kapak ve K3 test skoru dolduruldu (20 Aralık); K2 slayt 5 düzeltmesi bekleniyor | K6, K2 |

Testler aynı gün ayrıca koşuldu (aşağıda, tur 2 ön koşusu); temiz kurulum testi `docs/TEMIZ_KURULUM_TESTI.md` (K1-G2).

## Tur 2 ön koşusu · 2026-12-20

`rapor/bolumler/` altındaki 12 dosya `results/` ve `configs/` değerlerine karşı betikle tarandı. Tutarsızlık bulunmadı: eşleşmeyenler atıf yılı, sayfa ve DOI numaraları, CSV'den sayım ya da çarpımla türetilen değerler ve önceki turlarda kaydedilen dış kaynaklı sayılar. Taslak sunumdaki maddeler `K<n>_sunum.md` metinleriyle aynı (kaynak satırları kısaltılmış). Ana rapor birleştirilmediği için tur 2 açık.

Aynı gün bütün testler: `pytest -q` → 407 passed, 3 skipped (yerel geçici ortam, Python 3.11, `requirements.txt` sürümleri).

## Tur 2 · 2026-12-20 (ana rapor birleştirildikten sonra, #103)

`rapor/ana_rapor.md` (kaynakça hariç) `results/` ve `configs/` değerlerine karşı betikle tarandı. Eşleşmeyenler önceki turlarda kayıtlı sayım, Drive çıktısı ve depo dışı belge değerleri. Özet ve sonuçtaki AP50, duyarlılık ve göz oranı değerleri bölüm metinleriyle tutuyor (tanı val AP50 0,569 ile 0,563 farkı bölüm 4.4'te açıklanmış). Betik yalnız sayının bir dosyada var olduğunu gösterir, doğru satıra ait olduğunu göstermez.

Sayı dışı iki ifade K3'e yazıldı (`docs/BULGULAR.md`, K6 → K3, 20 Aralık). Bölüm 5'teki düzeltmeler rapora yeniden üretimden sonra yansır.

## Tur 2 kapanışı · 2026-12-20 (yeniden tasarlanan final sunum, rapor #105)

**Sunum.** `sunum/final/sunum_v1.pptx` için 100 değer, ait olduğu CSV satırından yeniden hesaplanıp slaytta (metin, tablo, grafik) arandı. Gerçek uyumsuzluk yok. Betiğin işaretlediği dört değer yuvarlama kaynaklıydı; kesirlerden doğrulandı: %94,9 (94/99), %22,6 (12/53), %21,2 (46/217), 30/217 için Wilson üst sınırı 0,19049 → 0,190. CSV dışı tek sayı grubu: slayt 3'teki "0 ters etiket, 20 röntgen" (gözle kontrol, `rapor/bolumler/K1_veri.md`).

**Rapor.** #103'ten sonra değişen satırlardaki sayılar (0,328 · 0,348 · 0,491 · 0,595 · 15/336) `results/` ile uyuşuyor.

**Deney kaydı.** `results/deneyler.csv`, `results/deneyler/K1–K6.csv` satırlarının birleşimiyle aynı (5 satır; eksik ve fazla yok).

## Teslim listesi (K6-I3) · 2026-12-20, son durum

| Kalem | Durum | Kanıt / not |
|---|---|---|
| Depo | tamam | `README.md` yerel bağlantılarında kırık yok; depo GitHub'da özel (private) |
| Testler | tamam | `pytest -q`: 409 passed, 3 skipped |
| Depoda Tufts görseli | yok | Adında `tufts` geçenler yalnız kod, CSV, metin; sunum görselleri DENTEX |
| Depoda ağırlık / dizi / arşiv | yok | `.pt`, `.pth`, `.onnx`, `.npy`, `.zip` yok |
| Ağırlık bağlantısı | tamam | `README.md`'de iki Drive bağlantısı ve MD5; indirip MD5 karşılaştırılmadı |
| Sonuç tabloları | tamam | `results/` |
| Örnek raporlar | tamam | iki JSON `rapor_dogrula`'dan geçti |
| Hata görselleri | tamam (depo) | `results/dentex_hata/`; Tufts panelleri Drive'da, burada doğrulanamadı |
| Rapor | tamam, **bir kusur** | `rapor/ana_rapor.md` birleştirilmiş; Şekil 7 bağlantısı kırık (`results/analiz/...`, `rapor/` içinden `../results/...` olmalı). Kaynağı `rapor/bolumler/K5_goz_analizi.md` (K5) |
| Sunum | tamam | `sunum/final/sunum_v1.{pptx,pdf}`, 14 slayt |
