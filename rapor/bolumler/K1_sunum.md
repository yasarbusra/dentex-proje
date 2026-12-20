# K1 — Veri · sunum içeriği

> **Sürüm (2026-12-17).** Şablon: `sunum/sunum_icerik_sablonu.md` · Slaytlar 3–4 · Süre 2 dk (varsayım, `sunum/README.md`).

## Slayt 3: DENTEX Veri Hazırlığı, Sızıntı Temizliği ve Dengesizlik
**Ana mesaj:** İki aşamalı sızıntı temizliğiyle 86 kopya testten çıkarıldı ve tanı bulucu verisinde 13,9× sınıf dengesizliği belgelendi.
- Diş bulucu 634 (571/63), tanı bulucu 705/50/164 görüntü; MD5 ile 86 sızıntı testten çıkarıldı
- Rastgele 20 eğitim/doğrulama röntgeninde anatomik FDI sağ-sol/çene kontrolünde 0 ters etiket; Ultralytics `val()` ile 0 bozuk dosya
- Tanı bulucu eğitim setinde ciddi sınıf dengesizliği: `çürük` 2.189 kutuya karşılık `periapikal lezyon` yalnız 158 kutu (`13,9×` oran)

## Slayt 4: CLAHE Ön İşleme Deneyi ve EigenCAM Katman Seçimi
**Ana mesaj:** CLAHE doğrulama (val) skorunu anlamlı düzeyde değiştirmedi (`+0,008`), dikkat haritası içinse odak yoğunluğu en yüksek `model.15` katmanı seçildi.
- CLAHE (`clipLimit=2,0`, `8×8`, kayıpsız PNG): DENTEX val (50 görüntü) `AP50` `0,563` → `0,571` (`+0,008`); tek koşuda anlamlı fark yok, ham veriyle devam edildi
- EigenCAM (`src/dikkat/eigencam.py`): *letterbox* kenar kırpma birim testleri (`3/3`) ile dikkat haritasının diş koordinatlarına tam oturması doğrulandı
- 10 DENTEX val görüntüsünde 4 katman kıyaslandı: **`model.15`** tanı kutularına en yüksek toplam dikkati (`%7,0`, `1,31×` yoğunluk) topladığı için sabitlendi

## Sayılar ve kaynakları
| Slayttaki sayı | CSV yolu | Satır / sütun | Veri seti, bölme, görüntü sayısı |
|---|---|---|---|
| 2.189 (`çürük`) | `results/veri/sinif_dagilimi.csv` | `tani, train, tanı, çürük` / `kutu_sayisi` | DENTEX tanı, train, 705 görüntü |
| 158 (`periapikal lezyon`) | `results/veri/sinif_dagilimi.csv` | `tani, train, tanı, periapikal lezyon` / `kutu_sayisi` | DENTEX tanı, train, 705 görüntü |
| 0,563 (Orijinal `AP50`) | `results/veri/clahe_karsilastirma.csv` | `Orijinal` / `val_mAP50` (kaynak: `results/deneyler/K3.csv`) | DENTEX tanı, val, 50 görüntü |
| 0,571 (CLAHE `AP50`) | `results/veri/clahe_karsilastirma.csv` | `CLAHE` / `val_mAP50` (kaynak: `results/deneyler/K1.csv`) | DENTEX tanı, val, 50 görüntü |
| %7,0 (`model.15` kutu içi pay) | `results/dikkat/katman_karsilastirma.csv` | `model.15` / `ort_kutu_ici_pay_yuzde` (`7.04`) | DENTEX tanı, val, 10 görüntü |
| 1,31× (`model.15` yoğunluk) | `results/dikkat/katman_karsilastirma.csv` | `model.15` / `ort_yogunluk_orani` (`1.31`) | DENTEX tanı, val, 10 görüntü |

*(Not: 634 / 571 / 63 / 705 / 50 / 164 / 86 sayıları `results/veri/donusum_bilgisi.json` ve `results/veri/cakisma_raporu.csv` kaynaklıdır; `%7,0` ve `1,31×` değerleri `results/dikkat/katman_karsilastirma.csv` dosyasından alınmıştır.)*

## Görseller (en çok 3)
| Dosya yolu (depo ya da Drive) | Ne gösteriyor | Hangi slayt | Tufts görseli içeriyor mu |
|---|---|---|---|
| `results/veri/clahe_ornekler/clahe_ornek_1_val_45.png` | Orijinal ve CLAHE uygulanmış panoramik röntgen karşılaştırması (DENTEX, CC BY-NC-SA 4.0) | 4 | hayır |
| `results/dikkat/katman_karsilastirma.png` | 4 aday katmanda (`model.9/15/18/21`) EigenCAM dikkat haritası karşılaştırması (DENTEX val_15, CC BY-NC-SA 4.0) | 4 | hayır |

## Sınırlılık (tek cümle)
DENTEX tanı bulucu setinde `periapikal lezyon` sınıfının çok az örnekle temsil edilmesi (`158` eğitim, `9` doğrulama kutusu) ve açık test etiketlerinde `derin çürük` sınıfının bulunmaması, doğrulama karşılaştırmalarının genellenebilirliğini sınırlar.

## Atıf ve kaynak
- Hamamci IE ve ark. DENTEX: An Abnormal Tooth Detection with Dental Enumeration and Diagnosis Benchmark for Panoramic X-rays. MICCAI 2023 (arXiv:2305.19112).
- Muhammad MB, Yeasin M. Eigen-CAM: Class Activation Map using Principal Components. IJCNN 2020.
- Zuiderveld K. Contrast Limited Adaptive Histogram Equalization. Graphics Gems IV, 1994: 474–485.

## Gelmesi muhtemel soru
Neden `model.21` yerine `model.15` seçildi ve CLAHE neden ana modele alınmadı? — cevaplayacak: K1 (harita bütünlüğü üzerinden sürekli `CC/SIM/KL` ölçütleri kullanıldığı için tek tepe noktası yerine toplam kutu içi dikkat kütlesi `%7,04` / `1,31×` ile `model.15` seçildi; CLAHE'deki `+0,008` fark ise 50 görüntülük val setinde tek koşuda gürültü sınırında kaldı)
