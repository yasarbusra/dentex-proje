# EigenCAM Katman Seçimi (`K1-J3`, Sözleşme S10)

- **Seçilen ve sabitlenen katman:** `model.15` (YOLOv8s FPN yüksek çözünürlüklü P3 `C2f` bloğu)
- **Deneyde kullanılan ağırlık:** `tani_bulucu_h1.pt` (Hafta 1 tanı bulucu ağırlığı)
- **Tarih:** 2026-12-06 · **Sahip:** K1

## 1. Model Seçimi Kararı (Tanı Bulucu vs. Diş Bulucu)

Dikkat haritaları **tanı bulucu** modelinden çıkarılır. Projenin 2. aşamasındaki göz izleme karşılaştırması (S10 -> K5 analizi), modelin patolojik bulgulara (çürük, derin çürük, periapikal lezyon, gömülü diş) karar verirken radyoloğun baktığı bölgelere odaklanıp odaklanmadığını ölçer; diş bulucu yalnızca anatomik konumlandırma yapar.

## 2. Deney Düzeni ve Ölçütler

- **Örneklem:** DENTEX `validation_triple.json` setinden `seed=42` ile rastgele seçilen **10 doğrulama görüntüsü** (`val_45.png`, `val_15.png`, `val_1.png`, `val_24.png`, `val_22.png`, `val_21.png`, `val_16.png`, `val_14.png`, `val_4.png`, `val_13.png`).
- **Aday katmanlar:**
  - `model.9` (`SPPF` — omurga sonu)
  - `model.15` (`C2f` — boyun/FPN P3 katmanı, yüksek uzamsal ızgara)
  - `model.18` (`C2f` — boyun/PAN P4 katmanı, orta uzamsal ızgara)
  - `model.21` (`C2f` — algılama başı öncesi son PAN P5 katmanı)
- **Nicel ölçütler:**
  1. **Kutu içi dikkat payı:** Toplamı `1.0` olan EigenCAM haritasının etiketli tanı kutuları içine düşen toplam kütlesi.
  2. **Alan-normalize yoğunluk oranı:** Kutu içi dikkat payının, tanı kutularının tüm görüntü alanına oranına bölümü (`1.0x` = rastgele tekdüze dağılım).
  3. **Tepe isabet oranı:** Haritanın en yüksek aktivasyon pikselinin (`argmax`) gerçek tanı kutularından birinin içinde yer alma oranı.

## 3. Sayısal Karşılaştırma Sonuçları (10 DENTEX `val` Görüntüsü)

| Aday Katman | Blok Türü | Ort. Kutu İçi Pay | Medyan Kutu İçi Pay | Ort. Yoğunluk Oranı | Tepe İsabet Oranı |
|---|---|---:|---:|---:|---:|
| `model.9` | `SPPF` (omurga sonu) | 0.0253 (%2.53) | 0.0116 (%1.16) | 0.43x | 0.00 (0/10) |
| **`model.15`** | **`C2f` (FPN P3 — Seçilen)** | **0.0704 (%7.04)** | **0.0783 (%7.83)** | **1.31x** | 0.20 (2/10) |
| `model.18` | `C2f` (PAN P4) | 0.0496 (%4.96) | 0.0231 (%2.31) | 0.88x | 0.20 (2/10) |
| `model.21` | `C2f` (PAN P5 son) | 0.0463 (%4.63) | 0.0480 (%4.80) | 1.05x | **0.70 (7/10)** |

## 4. Seçim Gerekçesi

1. **En yüksek kutu içi dikkat payı ve yoğunluğu:** `model.15`, etiketli tanı kutularının içine ortalama **%7.04** (medyan **%7.83**) dikkat kütlesi düşürerek 4 aday arasında en yüksek değeri elde etmiştir. Alan-normalize yoğunluk oranı **1.31x** ile tekdüze dağılımın (`1.00x`) üzerindedir.
2. **K5 analizleriyle uyum:** K5 aşamasında harita bütünlüğü üzerinden sürekli benzerlik (`CC`, `SIM`, `KL`) ve diş bazlı göz oranı karşılaştırmaları yapıldığı için tek bir tepe noktasından ziyade toplam dikkat kütlesinin tanı bölgelerinde yoğunlaşması önceliklendirilmiş ve `model.15` seçilmiştir.
3. **Omurga katmanının elenmesi:** `model.9` hem kutu içi dikkat payında (%2.53, yoğunluk `0.43x`) hem tepe isabet oranında (`0.00`) en düşük sonuçları vermiştir.

## 5. Sınırlılıklar

- **Küçük örneklem boyutu:** Karşılaştırma 10 DENTEX `val` görüntüsü üzerinde yapılmıştır; istatistiksel anlamlılık testi uygulanmamıştır.
- **Ağırlık sürümü:** Ölçümler Hafta 1 ağırlığı (`tani_bulucu_h1.pt`) ile gerçekleştirilmiştir; nihai ağırlık (`tani_bulucu_final.pt`) eğitildiğinde katman sabit tutulacak (`model.15`) ve K2-I bu katmanla çalıştırılacaktır.
- **Metrik ayrımı (`model.15` vs. `model.21`):** `model.21` tekil tepe noktası isabetinde (`0.70`) `model.15`'in (`0.20`) önündedir; buna karşın toplam kutu içi dikkat payında (%4.63 vs. %7.04) ve medyan değerde (%4.80 vs. %7.83) daha düşüktür.

## 6. Kullanım (K2-I ve K5 İçin Sabit Sözleşme)

- Fonksiyon: `from src.dikkat.eigencam import eigencam_haritasi`
- Çağrı: `eigencam_haritasi(model_yolu='<KOK>/weights/tani_bulucu_final.pt', goruntu=rontgen_dizisi, katman='model.15')`
- Çıktı: `HxW float32`, negatifsiz, toplamı `1.0`
- Örnek karşılaştırma görseli (`val_15.png`): `results/dikkat/katman_karsilastirma.png`
