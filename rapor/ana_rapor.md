# Panoramik Diş Röntgenlerinde Diş Numaralandırma ve Tanı: DENTEX Üzerinde Eğitim, Tufts Üzerinde Dış Test ve Uzman Göz Analizi

> Ana rapor iskeleti (K3-I1). Birleştiren: K3. Bölümlerin içeriği sahibinindir; K3 yalnız terim, biçim, atıf ve
> bölümler arası sayı tutarlılığını düzeltir. İçerikle ilgili tutarsızlık bölüm sahibine yazılır.
> Sayıların CSV'ye izlenebilirliğini K6 denetler (K6-I1).

**Bu bir araştırma prototipidir. Raporda klinik tanı iddiası yoktur; model hiçbir koşulda hekimin yerine geçmez.**

## İçindekiler ve bölüm kaynakları

| # | Bölüm | Kaynak dosya | Sahibi | Durum |
|---|---|---|---|---|
| 0 | Özet | bu dosya | K3 (bütün bölümler gelince) | ⬜ |
| 1 | Giriş ve amaç | bu dosya | K3 taslak, ekip onayı | ⬜ |
| 2 | Veri: DENTEX, sızıntı kontrolü, dönüşüm | `rapor/bolumler/K1_*.md` | K1 | ⬜ |
| 3 | Diş bulucu ve numaralandırma | `rapor/bolumler/K2_*.md` | K2 | ⬜ |
| 4 | Tanı bulucu, birleştirme ve dental rapor | `rapor/bolumler/K3_tani_rapor.md` | K3 | ⬜ |
| 5 | Altyapı, uçtan uca akış ve DENTEX değerlendirmesi | `rapor/bolumler/K6_*.md` | K6 | ⬜ |
| 6 | Tufts Dental Database'de dış test | `rapor/bolumler/K4_tufts.md` | K4 | 🟦 |
| 7 | Dikkat haritaları (EigenCAM, Grad-CAM) | `rapor/bolumler/K1_*.md`, `rapor/bolumler/K2_*.md` | K1, K2 | ⬜ |
| 8 | Uzman göz analizi ve istatistik | `rapor/bolumler/K5_*.md` | K5 | ⬜ |
| 9 | Sınırlılıklar | her bölümün kendi sınırlılık alt başlığından derlenir | K3 | ⬜ |
| 10 | Sonuç | bu dosya | K3 taslak, ekip onayı | ⬜ |
| — | Kaynaklar | bu dosya | K3 | 🟦 |

Birleştirmede her bölüm dosyası olduğu gibi kopyalanır; başlık düzeyleri tek düzeye indirilir
(bölüm başlığı `##`, alt başlık `###`).

## Bölüm sahiplerine yazım kuralları

1. **Dosya:** `rapor/bolumler/K<n>_<konu>.md`. Bölümün ilk satırı `# <Bölüm adı>`, altında sahip ve sürüm notu
   (`> Sahibi: K<n> · Rapor bölümü (K<n>-G1) · Sürüm: <tarih>`). Örnek: `K4_tufts.md`.
2. **Her sayının kaynağı bir CSV ya da JSON satırıdır.** Tablonun altına kaynağını yaz:
   `Kaynak: results/<klasör>/<dosya>.csv`. Elle hesaplanmış, kaynağı olmayan sayı girmez (K6-I1 bunu denetler).
3. **Her sonuçta veri seti, bölme ve görüntü sayısı** belirtilir: "DENTEX val (50 görüntü)", "DENTEX test (164 görüntü)",
   "Tufts (1000 görüntü)".
4. **Ondalık ayırıcı virgül** (`0,394`), binlik ayırıcı nokta (`26.005`). Tablolarda en çok 3 ondalık; AP ve
   duyarlılık için 3 ondalık, yüzde için 1 ondalık (`%39,4`).
5. **Tablo ve şekil numarası birleştirmede verilir.** Bölümde "Tablo X", "Şekil X" yaz; metin içinde
   "aşağıdaki tablo" yerine tablonun konusunu an ("sınıf başına sonuç tablosu").
6. **Görseller:** depodaki görsel `results/...` yoluyla eklenir. Tufts röntgeni, maskesi ya da göz haritası içeren
   görsel depoya girmez (D-17); Drive yolu yazılır.
7. **Atıf:** metin içinde yazar-yıl (`Hamamci ve ark., 2023`). Kaynaklar listesinde olmayan bir kaynak kullanırsan
   bölümünün sonuna tam künyesini ekle; K3 listeye taşır.
8. **Klinik iddia yok.** "Model çürüğü teşhis eder" değil, "model DENTEX val'de çürük sınıfında AP50 = … verdi".
9. **Sınırlılıklar:** bölümünün sonunda `### Sınırlılıklar` alt başlığı aç; 9. bölüm buradan derlenir.

## Terim sözlüğü

Bütün bölümlerde aynı terim kullanılır. Sol sütun dışındaki yazımlar birleştirmede düzeltilir.

| Kullan | Kullanma | Tanım |
|---|---|---|
| tanı bulucu | hastalık modeli, tanı modeli (karışık) | 4 tanı sınıfını bulan YOLOv8s modeli (K3) |
| diş bulucu | numaralandırma modeli | 32 FDI sınıfında diş kutusu bulan YOLOv8s modeli (K2) |
| çürük, derin çürük, periapikal lezyon, gömülü diş | caries, deep caries, lezyon, impakte | DENTEX'in dört tanısı (`TANI_ADLARI`) |
| FDI numarası | diş no, tooth id | İki basamaklı diş numarası (11–48) |
| birleştirme | eşleştirme, matching | Tanı kutusuna diş numarası atanması (`birlestir`, IoU eşiği) |
| dental rapor | çıktı JSON, rapor dosyası | Görüntü başına S6 JSON'u ve görseli |
| rapor eşiği (`conf_rapor`) | güven eşiği (tek başına) | Dental rapora girecek bulguların en düşük güveni |
| AP eşiği (`conf_ap = 0,001`) | — | AP hesabında kullanılan eşik; rapor eşiğiyle karıştırılmaz |
| doğrulama seti (val) | validation, geçerleme | Eşik ve model seçiminin yapıldığı set |
| test seti | — | Yalnız bir kez, K6'nın nihai koşusunda kullanılan set |
| sızıntı | leakage, çakışma (tek başına) | Test görüntüsünün eğitim setinde de bulunması |
| dış test | harici doğrulama | Hiç ayar yapılmadan başka kurumun verisinde (Tufts) ölçüm |
| dikkat haritası | ısı haritası (model için) | EigenCAM / Grad-CAM çıktısı |
| göz haritası | eye-tracking haritası, ısı haritası (uzman için) | Tufts'taki uzman ya da öğrenci bakış yoğunluğu |
| AP50, AP (0,50:0,95), duyarlılık, kesinlik | mAP (sınıf ortalaması değilse), recall, precision | COCO tanımları |

## 1. Giriş ve amaç

<!-- K3 taslak yazar, ekip onaylar. 1 sayfa: problem, DENTEX'in hiyerarşik yapısı (kadran → numara → tanı),
     iki aşamalı yaklaşımımız (diş bulucu + tanı bulucu + birleştirme), dış test ve göz analizi soruları,
     katkılar listesi (en çok 4 madde). -->

## 9. Sınırlılıklar

<!-- Bölümlerin "Sınırlılıklar" alt başlıklarından derlenir. Bilinen ortak maddeler:
     - DENTEX açık test etiketlerinde "derin çürük" yok; tanı düzeyi yarışmayla doğrudan kıyaslanamaz (K6-C4).
     - Test setinin 86 görüntüsü eğitim setiyle birebir aynı olduğu için çıkarıldı; 164 görüntü kaldı (K1).
     - Val seti küçük (50 görüntü); nadir sınıflarda tek kutu sonucu belirgin oynatır.
     - Tufts'ta çürük etiketi yok; dış test periapikal lezyonla sınırlı (K4). -->

## 10. Sonuç

<!-- K3 taslak yazar, ekip onaylar. Her bölümden tek cümlelik ana bulgu + genel değerlendirme. -->

## Kaynaklar

<!-- Künyeler 2026-12-12'de kaynağından doğrulandı (arXiv, DOI, PubMed/DBLP, yayıncı kayıtları). DENTEX künyesi
     veri setinin GitHub README'sinin istediği biçimdir; arXiv v2 (13 Kas 2025) başlığı ve 43 kişilik yazar listesi
     farklıdır ("DENTEX: Dental Enumeration and Tooth Pathosis Detection Benchmark for Panoramic X-ray"). -->

- Hamamci, I. E., Er, S., Simsar, E., Yuksel, A. E., Gultekin, S., Ozdemir, S. D., Yang, K., Li, H. B., Pati, S.,
  Stadlinger, B., ve ark. (2023). DENTEX: An Abnormal Tooth Detection with Dental Enumeration and Diagnosis Benchmark
  for Panoramic X-rays. arXiv:2305.19112. https://doi.org/10.48550/arXiv.2305.19112
- Hamamci, I. E., Er, S., Simsar, E., Sekuboyina, A., Gundogar, M., Stadlinger, B., Mehl, A., Menze, B. (2023).
  Diffusion-Based Hierarchical Multi-label Object Detection to Analyze Panoramic Dental X-Rays. MICCAI 2023,
  Lecture Notes in Computer Science, 389–399. Springer. https://doi.org/10.1007/978-3-031-43987-2_38
- Panetta, K., Rajendran, R., Ramesh, A., Rao, S. P., Agaian, S. (2022). Tufts Dental Database: A Multimodal Panoramic
  X-Ray Dataset for Benchmarking Diagnostic Systems. IEEE Journal of Biomedical and Health Informatics, 26(4), 1650–1659.
- Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., Batra, D. (2017). Grad-CAM: Visual Explanations from
  Deep Networks via Gradient-Based Localization. ICCV 2017, 618–626.
- Muhammad, M. B., Yeasin, M. (2020). Eigen-CAM: Class Activation Map using Principal Components. IJCNN 2020, 1–7.
  https://doi.org/10.1109/IJCNN48605.2020.9206626
- Bylinskii, Z., Judd, T., Oliva, A., Torralba, A., Durand, F. (2019). What Do Different Evaluation Metrics Tell Us About
  Saliency Models? IEEE Transactions on Pattern Analysis and Machine Intelligence, 41(3), 740–757.
- Zuiderveld, K. (1994). Contrast Limited Adaptive Histogram Equalization. P. S. Heckbert (Ed.), Graphics Gems IV
  içinde (474–485). Academic Press.
- Jocher, G., Chaurasia, A., Qiu, J. (2023). YOLO by Ultralytics (sürüm 8.0.0). https://github.com/ultralytics/ultralytics
  (Bu çalışmada 8.4.225 kullanıldı.)
- Lin, T.-Y., Maire, M., Belongie, S., ve ark. (2014). Microsoft COCO: Common Objects in Context. ECCV 2014, Lecture Notes in Computer Science 8693, 740–755.
  https://doi.org/10.1007/978-3-319-10602-1_48
