# K3 — Tanı ve dental rapor · sunum içeriği

> Şablon: `sunum/sunum_icerik_sablonu.md` · Slaytlar 7–8 · Süre 2 dk (varsayım, `sunum/README.md`) · Sürüm: 2026-12-20.
> Slayt 7 ve kâhin deneyi **DENTEX val (50 görüntü)**, slayt 8'deki uçtan uca skor **DENTEX test (164 görüntü, K6-F, son işlemli)** sonucudur.

## Slayt 7: Tanı bulucu neyi buluyor, neyi kaçırıyor?
**Ana mesaj:** Model gömülü dişi güvenilir biçimde buluyor; çürükte asıl sorun sınıfı karıştırmak değil, lezyonu hiç görmemek.
- Sınıf başına AP50 (DENTEX val, 50 görüntü): gömülü diş 0,841 · derin çürük 0,580 · periapikal lezyon 0,458 · çürük 0,394
- Rapor eşiğinde (0,35) çürüğün 56/101'i ve derin çürüğün 11/32'si hiç bulunmadı
- Derin çürüğün 7/32'si çürük olarak bulundu, tersi yalnız 2/101: model derin çürüğü çürüğe indirgiyor

## Slayt 8: Röntgenden dental rapora
**Ana mesaj:** Bulunan tanıya doğru diş numarasını atıyoruz; sistemin sınırı diş bulucuda değil, tanı bulucuda.
- Doğru tanılanan bulguların %94,9'u doğru FDI numarasını aldı (birleştirme, DENTEX val)
- Uçtan uca DENTEX test skoru: AP 0,333 · AP50 0,491 (164 görüntü; val'de 0,347 · 0,540)
- Kâhin deneyi: gerçek diş kutuları verilince skor yalnızca +0,022 arttı (0,347 → 0,369)

## Sayılar ve kaynakları
| Slayttaki sayı | CSV yolu | Satır / sütun | Veri seti, bölme, görüntü sayısı |
|---|---|---|---|
| 0,841 · 0,580 · 0,458 · 0,394 | `results/tani_bulucu/sinif_sonuclari.csv` | `sinif` = gömülü diş, derin çürük, periapikal lezyon, çürük / `ap50` | DENTEX val, 50 görüntü |
| 56/101 · 11/32 | `results/tani_bulucu/karisiklik_matrisi.csv` | `gercek` = çürük, derin çürük / `arka plan` (satır toplamı = val kutusu) | DENTEX val, 50 görüntü |
| 7/32 · 2/101 | `results/tani_bulucu/karisiklik_matrisi.csv` | `gercek` = derin çürük / `çürük`; `gercek` = çürük / `derin çürük` | DENTEX val, 50 görüntü |
| 0,35 | `configs/esik_tani.yaml` (seçim: `results/tani_bulucu/conf_rapor_secimi.csv`) | `conf_rapor`; seçim satırı `conf_rapor` = 0.35 / `f1` | DENTEX val, 50 görüntü |
| %94,9 | `results/tani_bulucu/iou_esik_secimi.csv` | `iou_birlestirme` = 0.3 / `dogru_dis_orani` (0.9495) | DENTEX val, 50 görüntü |
| 0,333 · 0,491 | `results/dentex_test/sonuclar.csv` | `kosu` = son_islemli, `duzey` = Aggregates / `olcut` = AP, AP50 | DENTEX test, 164 görüntü |
| 0,347 · 0,540 | `results/dentex_hata/kahin_deneyi.csv` | `duzey` = Aggregates, `dis_kaynagi` = diş bulucu / `AP`, `AP50` | DENTEX val, 50 görüntü |
| 0,369 · +0,022 | `results/dentex_hata/kahin_deneyi.csv` | `duzey` = Aggregates, `dis_kaynagi` = kâhin / `AP` (fark: kâhin − diş bulucu) | DENTEX val, 50 görüntü |

## Görseller (en çok 3)
| Dosya yolu (depo ya da Drive) | Ne gösteriyor | Hangi slayt | Tufts görseli içeriyor mu |
|---|---|---|---|
| `results/tani_bulucu/karisiklik_matrisi.png` | Rapor eşiğinde normalize karışıklık matrisi (derin çürük → çürük kayması, arka plana kaçanlar) | 7 | hayır |
| `results/dentex_hata/ornekler_val/kacirilan_1_val_38.jpg` | Kaçırılan bir periapikal lezyon (yeşil = gerçek kutu, model bulgu vermedi) | 7 | hayır |
| `results/tani_bulucu/ornek_rapor_val_0.jpg` | Uçtan uca dental rapor örneği: her kutuda "FDI · tanı · güven" | 8 | hayır |

## Sınırlılık (tek cümle)
Eşikler aynı 50 görüntülük val setinde seçildiği için val sayıları iyimserdir ve nadir sınıflarda (periapikal lezyon, 9 kutu) tek kutu sonucu belirgin oynatır; tarafsız ölçüm DENTEX test setindedir.

## Atıf ve kaynak
- Hamamci I. E. ve ark. DENTEX: An Abnormal Tooth Detection with Dental Enumeration and Diagnosis Benchmark for Panoramic X-rays. arXiv:2305.19112, 2023.
- Jocher G., Chaurasia A., Qiu J. YOLO by Ultralytics (sürüm 8.0.0), 2023. https://github.com/ultralytics/ultralytics

## Gelmesi muhtemel soru
Model derin çürüğü neden çürükle karıştırıyor, ve iki sınıf birleştirilince sonuç ne oluyor? — cevaplayacak: K3 (ikisi aynı türden kararma, ayrım pulpaya olan derinliğe dayanıyor; aynı hesapla derin çürük 0,493, çürük 0,378, birleşik çürük 0,519 AP50: ikisinden de yüksek ama kaçırılan kutuları kurtarmıyor; üçü de `results/tani_bulucu/birlesik_skor.csv`, slayttaki 0,580 ve 0,394 `sinif_sonuclari.csv`'den, farklı hesap, rapor bölüm 6)
