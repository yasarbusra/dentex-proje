# Tanı bulucu: dondurulmuş ağırlık (K3-D3)

| Alan | Değer |
| --- | --- |
| Dosya | `<KOK>/weights/tani_bulucu_final.pt` |
| Kaynak | `tani_bulucu_h1.pt` (Hafta 1, YOLOv8s, imgsz 1024, val mAP50 0.563) |
| MD5 | `70977ef451af490419dd150ce74cc803` |
| Dondurma tarihi | 2026-12-12 |
| Eşikler | `configs/esik_tani.yaml` (conf_rapor 0.35, iou_birlestirme 0.3) |

## DENTEX val sonucu (50 görüntü, birleşik akış, conf_rapor 0.35)

| | AP | AP50 | AP75 | AR |
| --- | --- | --- | --- | --- |
| Akış (diş + tanı birleştirme) | 0.347 | 0.540 | 0.403 | 0.622 |
| Kâhin (doğru diş numarası) | 0.369 | 0.580 | 0.426 | 0.629 |

Hata türleri: doğru 94, doğru diş/yanlış tanı 11, doğru tanı/yanlış numara 3, ikisi yanlış 2, yanlış alarm 64, kaçırılan 72.

Not: YOLOv8m tanı bulucu (`tani_v8m_1024`) eğitiliyor. Val'de açık farkla önde biterse bu dosya ve eşikler yeniden üretilir, K6'ya ayrıca bildirilir.
