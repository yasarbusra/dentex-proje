# K6 — Açılış, sonuç ve atıflar · sunum içeriği (taslak)

> Slaytlar: 1, 2, 13, 14 (`sunum/README.md`). Slayt 13'te `<…>` içindeki yerler sonuçlar gelince doldurulur.

## Slayt 1: Kapak

**Panoramik Röntgende Diş Tanısı ve Yapay Zekanın Uzmanla Karşılaştırılması**

- <ekip üyelerinin adları>
- <ders / kurum> · <sunum tarihi>
- Araştırma prototipi; klinik kullanım için değildir.

## Slayt 2: Üç soru

**Ana mesaj:** Modelin yalnızca doğru bilip bilmediğine değil, başka hastanede ve doğru sebeple bilip bilmediğine de bakıyoruz.

- **Doğru mu biliyor?** Dişi bulup FDI numarası verme ve dört tanı (çürük, derin çürük, periapikal lezyon, gömülü diş); DENTEX test seti.
- **Başka hastanede çalışıyor mu?** Model yeniden eğitilmeden Tufts verisinde sınanır.
- **Doğru sebeple mi biliyor?** Tanı koyduğu dişler ve dikkat haritası, radyoloğun göz izleme haritasıyla karşılaştırılır.

## Slayt 13: Sonuç ve sınırlılıklar

**Ana mesaj:** <K6-F'den ve K5-F'den sonra: üç sorunun tek cümlelik ortak yanıtı>

- **Doğru mu biliyor?** <DENTEX test sonucu: `results/dentex_test/sonuclar.csv`>
- **Başka hastanede?** Diş numaralandırma büyük ölçüde korunuyor (%91,5), periapikal lezyonların yalnızca beşte biri yakalanıyor (46/217).
- **Doğru sebeple mi?** Model dikkat haritası uzmanın bakışına, ortalama bakış haritasından daha az benziyor; <göz oranı sonucu (H3)>.

**Sınırlılık:** Eşikler küçük doğrulama setlerinde seçildi; test setinde derin çürük yok; Tufts'ta yalnızca periapikal lezyon karşılaştırılabiliyor (hata analizi de yalnız bu sınıfı kapsıyor, çürüğe genellenemez); göz verisi tek uzmandan ve zaman bilgisi içermiyor.

## Slayt 14: Atıflar

- Hamamci I. E. ve ark. DENTEX: An Abnormal Tooth Detection with Dental Enumeration and Diagnosis Benchmark for Panoramic X-rays. MICCAI 2023, arXiv:2305.19112. Veri lisansı CC BY-NC-SA 4.0.
- Panetta K., Rajendran R., Ramesh A., Rao S. P., Agaian S. Tufts Dental Database: A Multimodal Panoramic X-Ray Dataset for Benchmarking Diagnostic Systems. IEEE JBHI 26(4):1650–1659, 2022.
- Ultralytics YOLOv8, https://github.com/ultralytics/ultralytics
- Muhammad M. B., Yeasin M. Eigen-CAM: Class Activation Map using Principal Components. IJCNN 2020.
- Bylinskii Z. ve ark. What do different evaluation metrics tell us about saliency models? IEEE TPAMI 41(3):740–757, 2019.
- Holm S. A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics 6(2):65–70, 1979.
- Zuiderveld K. Contrast Limited Adaptive Histogram Equalization. Graphics Gems IV, 1994:474–485.

## Sayılar ve kaynakları

| Slayttaki sayı | CSV yolu | Satır / sütun | Veri seti, bölme, görüntü sayısı |
|---|---|---|---|
| %91,5 | `results/tufts/numara_dogrulugu.csv` | `model_fdi` dolu satırlarda `dogru` = 1 oranı (20.495 / 22.408) | Tufts (dış test), 968 röntgen |
| 46 / 217 | `results/tufts/duyarlilik.csv` | `dentex_tani` = periapikal lezyon / `yakalanan`, `gercek_bulgu` | Tufts (dış test), 1000 röntgen |
| dikkat haritası benzerliği (yön) | `results/analiz/h4_benzerlik_testleri.csv` | `H4-CC`, `H4-SIM`, `H4-KL` / `medyan_fark` (ham p; Holm K5-F5'te) | Tufts, 1000 röntgen |

## Görseller

Yok.

## Gelmesi muhtemel soru

`sunum/prova_plani.md` §3'te.
