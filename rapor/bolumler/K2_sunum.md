# K2 — Diş bulucu ve numaralandırma · sunum içeriği

> Şablon: `sunum/sunum_icerik_sablonu.md` · Slaytlar 5–6 · Süre 2 dk (varsayım) · Sürüm: 2026-12-12.
> Sayılar **DENTEX val (63 görüntü)** sonuçlarıdır; test sonucu K6-F'de. Slayt dosyası (ekip şablonuyla, 2 slayt + yedek, konuşma metni notlarda): `<KOK>/outputs/K2_dis_bulucu_sunum.pptx`.

## Slayt 5: Diş bulucu: yöntem
**Ana mesaj:** Her dişi bulup FDI numarası veren tek model; numara hatalarını kurallar düzeltiyor.
- YOLOv8s, 32 sınıf (FDI 11–48), 1024 px · DENTEX numaralandırma seti: 571 eğitim / 63 doğrulama görüntüsü
- Yatay çevirme kapalı (fliplr = 0): ayna görüntü sağ ve sol dişlerin numaralarını yer değiştirir
- Son işlem: aynı numara iki kez olamaz · çeyrekte numara orta hattan dışa artar · büyük boşluk = eksik diş

## Slayt 6: Diş bulucu: sonuç
**Ana mesaj:** Model dişlerin %91'ini doğru numarayla buluyor; kural tabanlı son işlem tekrarı siliyor ama net katkı vermiyor.
- DENTEX doğrulama (63 görüntü, 1821 diş): mAP50 0,940 · rapor eşiğinde (0,35) F1 0,913; en zayıf dişler 15, 14, 16
- Son işlem tekrar eden numarayı 14 → 0 yaptı, ama 37 değişikliğin 8'i düzeltme, 24'ü bozma (F1 0,913 → 0,906)
- Uçtan uca: doğru tanılanan bulguların %94,9'u doğru diş numarasını aldı (K3, 50 görüntü)

## Sayılar ve kaynakları
| Slayttaki sayı | CSV yolu | Satır / sütun | Veri seti, bölme, görüntü sayısı |
|---|---|---|---|
| 571 / 63 | `results/veri/donusum_bilgisi.json` | `goruntu_sayilari` / `dis_numara_train`, `dis_numara_val` | DENTEX numaralandırma seti |
| 0,940 | `results/deneyler/K2.csv` | `deney_id` = dis_v8s_1024 / `dogrulama_skoru` (0.9398) | DENTEX val, 63 görüntü |
| %91 · F1 0,913 · 0,35 | `results/dis_bulucu/esik_taramasi.csv` | `conf` = 0.35, `akis` = agnostic_nms / `dogru_numara_orani` (0.9072), `f1` | DENTEX val, 63 görüntü |
| 15, 14, 16 (0,85–0,87) | `results/dis_bulucu/sinif_sonuclari.csv` | `sinif` = 15, 14, 16 / `ap50` | DENTEX val, 63 görüntü |
| 14 → 0 · F1 0,906 | `results/dis_bulucu/esik_taramasi.csv` | `conf` = 0.35 / `tekrar_eden_numara`, `f1` (iki akış) | DENTEX val, 63 görüntü |
| 37 · 8 · 24 | `results/dis_bulucu/son_islem_etkisi.csv` | `degisen`, `duzelen`, `bozulan` | DENTEX val, 63 görüntü |
| %94,9 | `results/tani_bulucu/iou_esik_secimi.csv` | `iou_birlestirme` = 0.3 / `dogru_dis_orani` | DENTEX val, 50 görüntü (K3) |

## Görseller (en çok 3)
| Dosya yolu (depo ya da Drive) | Ne gösteriyor | Hangi slayt | Tufts görseli içeriyor mu |
|---|---|---|---|
| `results/dis_bulucu/dis_ap_haritasi.png` | 32 dişin AP50'si ağız şeması üzerinde | 6 | hayır |
| `results/dis_bulucu/esik_taramasi.png` | Rapor eşiği taraması (F1, son işlemli / son işlemsiz) | yedek | hayır |
| `results/dis_bulucu/egitim_egrisi.png` | Eğitim eğrisi (en iyi dönem 11, 31'de erken durma) | yedek | hayır |

## Sınırlılık (tek cümle)
Eşik aynı 63 görüntülük val setinde seçildi ve model Hafta 1 eğitimi (pilot ve yeniden eğitim yapılmadı); tarafsız ölçüm DENTEX test setinde (K6-F).

## Atıf ve kaynak
DENTEX (Hamamci ve ark., MICCAI 2023, CC BY-NC-SA 4.0) · Ultralytics YOLOv8.

## Gelmesi muhtemel soru
Son işlem skoru düşürüyorsa neden pipeline'da? — Tekrar eden numara rapor için kabul edilemez; net etkisi küçük (F1 −0,006) ve sıra kuralını gevşetmek gelecek çalışma. Cevaplayacak: K2
