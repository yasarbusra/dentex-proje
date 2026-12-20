# K6 — Açılış, sonuç ve atıflar · sunum içeriği

> Slaytlar: 1, 2, 13, 14 (`sunum/README.md`). Slayt 13 sonuçlarla dolduruldu (2026-12-17); kapak bilgileri dolduruldu (2026-12-20).

## Slayt 1: Kapak

**Panoramik Röntgende Diş Tanısı ve Yapay Zekanın Uzmanla Karşılaştırılması**

- Alaattin Emre Erkuş · Büşra Yaşar · Kübra Tüten · Furkan Kızıltoprak · İkbal Kuga · Mehmet Emre Erdoğan
- Medikal Görüntü İşleme · 22 Aralık 2026, Salı
- Araştırma prototipi; klinik kullanım için değildir.

## Slayt 2: Üç soru

**Ana mesaj:** Modelin yalnızca doğru bilip bilmediğine değil, başka hastanede ve doğru sebeple bilip bilmediğine de bakıyoruz.

- **Doğru mu biliyor?** Dişi bulup FDI numarası verme ve dört tanı (çürük, derin çürük, periapikal lezyon, gömülü diş); DENTEX test seti.
- **Başka hastanede çalışıyor mu?** Model yeniden eğitilmeden Tufts verisinde sınanır.
- **Doğru sebeple mi biliyor?** Tanı koyduğu dişler ve dikkat haritası, radyoloğun göz izleme haritasıyla karşılaştırılır.

## Slayt 13: Sonuç ve sınırlılıklar

**Ana mesaj:** Model DENTEX'te dişi ve tanıyı orta düzeyde buluyor, başka hastanede bulduğu dişlerin çoğuna doğru numara veriyor, ama periapikal lezyonları iki veri setinde de az yakalıyor ve dikkat haritası uzmanın bakışına benzemiyor; yine de uzman modelin doğru dişlerine daha çok bakıyor.

- **Doğru mu biliyor?** DENTEX test (164 görüntü) AP50: kadran 0,595, numara 0,328, tanı 0,551 (yarışma kıyası yalnızca yaklaşık; derin çürük testte yok). Sınıf başına duyarlılık (değiyor): gömülü diş %89,9, çürük %55,1, periapikal lezyon %22,6.
- **Başka hastanede?** Tufts'ta bulunan dişlerin %91,5'i doğru numara aldı. Periapikal lezyon duyarlılığı (değiyor): DENTEX test 12/53 (%22,6), Tufts 46/217 (%21,2).
- **Doğru sebeple mi?** Model dikkat haritası uzmanın bakışına, ortalama bakış haritasından daha az benziyor; uzman, modelin doğru tanı koyduğu dişlere yanlış alarm dişlerinden daha çok bakıyor (medyan göz oranı 6,94 ve 2,06; Holm p = 1,0 × 10⁻⁹).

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
| AP50 0,595 / 0,328 / 0,551 | `results/dentex_test/sonuclar.csv` | `kosu = son_islemli`, `duzey` = Quadrant / Enumeration / Diagnosis, `olcut = AP50` / `deger` | DENTEX test, 164 görüntü |
| %89,9; %55,1; %22,6 | `results/dentex_test/sonuclar.csv` | `kosu = son_islemli`, `duzey = DuyarlilikDegiyor` / `deger` (gömülü diş, çürük, periapikal lezyon) | DENTEX test, 164 görüntü |
| 6,94 ve 2,06; Holm p = 1,0 × 10⁻⁹ | `results/analiz/goz_orani_gruplar.csv`, `results/analiz/testler.csv` | `harita = uzman`, `dogru` ve `yanlis_alarm` / `medyan`; `hipotez = H3` / `p_holm` | Tufts (dış test), H3: 87 görüntü |
| %91,5 | `results/tufts/numara_dogrulugu.csv` | `model_fdi` dolu satırlarda `dogru` = 1 oranı (20.495 / 22.408) | Tufts (dış test), 968 röntgen |
| 12 / 53 (%22,6) ve 46 / 217 (%21,2) | `results/tufts/dusus.csv` | `karsilastirma = ana` / `dentex_yakalanan`, `dentex_lezyon`, `dentex_duyarlilik`, `tufts_yakalanan`, `tufts_lezyon`, `tufts_duyarlilik` | DENTEX test, 164 görüntü; Tufts (dış test), 1000 röntgen |
| dikkat haritası benzerliği (yön) | `results/analiz/h4_benzerlik_testleri.csv` | `H4-CC`, `H4-SIM`, `H4-KL` / `medyan_fark` (ham p; Holm K5-F5'te) | Tufts, 1000 röntgen |

## Görseller

Yok.

## Gelmesi muhtemel sorular ve cevapları (K6)

Soruların tam listesi `sunum/prova_plani.md` §3'te.

1. **Eşikler hangi veride seçildi? Test setine kaç kez bakıldı?** Eşikler doğrulama (val) setinde seçildi ve testten önce donduruldu. Nihai test 15 Aralık'ta tek kez koşuldu; sonuca bakılarak eşik, ağırlık ya da ölçüt değiştirilmedi. Kaynak: `results/dentex_test/kosu_kaydi.md`.
2. **Yarışma sonuçlarıyla kıyas neden "yaklaşık"?** Yarışma 250 gizli görüntüde skorlandı; biz açık test setinin eğitimle çakışmayan 164 görüntüsünü kullandık, derin çürük etiketi yok ve etiketler farklı. Kaynak: `results/dentex_test/yarisma_kiyasi.md`.
3. **Testte "küretaj" ve "derin çürük" nasıl ele alındı?** Açık test etiketlerinde derin çürük yok, "küretaj"ın anlamı belirsiz. Koşudan önce alınan karar: yalnız karşılığı olan üç tanı değerlendirildi; küretaj bölgesine düşen tahminler yanlış alarm sayıldı. Derin çürük tahminleri tanı düzeyinde puanlanmadı, ama kadran ve numara düzeyinde çoğunlukla yanlış alarm sayıldı. Bu bir sınırlılık. Kaynak: `results/dentex_test/kosu_kaydi.md` §1.
4. **Bu sistem klinikte kullanılabilir mi?** Hayır. Araştırma prototipidir; klinik geçerlilik sınanmadı ve klinik iddia yok.
