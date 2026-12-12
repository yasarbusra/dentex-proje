# Diş bulucu: dondurulmuş ağırlık (K2-E3)

| Alan | Değer |
| --- | --- |
| Dosya | `<KOK>/weights/dis_bulucu_final.pt` (Drive'da salt okunur kilitli) |
| Kaynak | `dis_bulucu_h1.pt` = `dis_v8s_1024` (Hafta 1, YOLOv8s, 32 sınıf, imgsz 1024, fliplr 0, seed 42; en iyi dönem 11) |
| MD5 | `07afd2a8fa45b2f62498b928bf28fe09` |
| Dondurma tarihi | 2026-12-12 |
| Eşikler | `configs/esik_dis.yaml` (conf 0.35, iou 0.7, agnostic_nms true, imgsz 1024) |

## DENTEX val sonucu (63 görüntü, 1821 diş kutusu)

| | AP50 | AP50–95 |
| --- | --- | --- |
| Ultralytics `val()` (conf 0.001) | 0.940 | 0.558 |
| COCO, ham (`agnostic_nms=False`) | 0.931 | 0.555 |
| COCO, `agnostic_nms=True` | 0.909 | 0.542 |

Rapor eşiğinde (conf 0.35, IoU ≥ 0.5 ve aynı FDI = doğru): `agnostic_nms` F1 0.913 (P 0.918, doğru numara 0.907, 14 tekrar eden numara);
`agnostic_nms + son_islem` F1 0.906 (P 0.913, doğru numara 0.900, 0 tekrar). Kaynak: `esik_taramasi.csv`.

## Son işlem bulgusu (K2-D3)

conf 0.35'te `son_islem()` 37 kutunun numarasını değiştirdi: 8 düzeltme, 24 bozma, 5 iki durumda da yanlış (`son_islem_etkisi.csv`).
Tekrarları sıfırlıyor ama net katkısı negatif: model zaten iyi numara veriyor, kesin artan sıra kuralı eksik dişli ağızlarda numaraları kaydırıyor.
`son_islem_karsilastirma.csv`'deki üçüncü satır (AP50 0.642) conf 0.001'de hesaplandı; son işlem eşik altı yüzlerce kutu için tasarlanmadı
(kadran başına 8 kutu sınırı ve sıralama), o yüzden asıl kıyas rapor eşiğindeki F1'dir.

Pipeline (S7) `son_islem`i her zaman uygular; bu dondurmada davranış değiştirilmedi. Öneri (gelecek çalışma, K6 kararı): son işlem yalnızca
tekrar eden numaraları çözsün, sıra kuralını uygulamasın.
