"""Tanı bulucu çıkarımı (K3-B5, sözleşme S5). Pipeline (K6, S7) bunu çağırır.

    from src.report.tani_tahmin import tani_tahmin
    tanilar = tani_tahmin("panoramik.png", "<KOK>/weights/tani_bulucu_final.pt", conf=0.25)
    # -> [{"tani": "derin çürük", "guven": 0.81, "kutu": [x1, y1, x2, y2]}, ...]

- Kutular ORİJİNAL görüntünün piksel koordinatındadır (Ultralytics `boxes.xyxy`), görüntü sınırına kırpılır.
- `tani` adı tek kaynaktan: `TANI_ADLARI[sinif]`.
- `agnostic_nms` KAPALI: DENTEX'te tanı kutusu dişin tamamını çevirir, aynı dişte iki ayrı tanı
  (ör. derin çürük + periapikal lezyon) neredeyse aynı kutuya sahiptir; sınıf-bağımsız NMS birini silerdi.
- Model önbelleği ve tensör -> liste çevirisi K2'nin `src.train.tahmin` modülünden kullanılır.
- Çıktı güvene göre azalan sıradadır.

Bu dosyanın sahibi K3'tür.
"""
from __future__ import annotations

from src.common.sabitler import TANI_ADLARI
from src.train.tahmin import _liste, _model

VARSAYILAN_IOU = 0.7


def sonuctan_liste(sonuc) -> list[dict]:
    """Tek bir Ultralytics `Results` nesnesini S5 listesine çevirir (test edilebilir ayrı adım)."""
    yukseklik, genislik = sonuc.orig_shape[:2]
    kutular = sonuc.boxes
    cikti = []
    for (x1, y1, x2, y2), guven, sinif in zip(_liste(kutular.xyxy), _liste(kutular.conf), _liste(kutular.cls)):
        kutu = [min(max(float(x1), 0.0), genislik), min(max(float(y1), 0.0), yukseklik),
                min(max(float(x2), 0.0), genislik), min(max(float(y2), 0.0), yukseklik)]
        cikti.append({"tani": TANI_ADLARI[int(sinif)], "guven": round(float(guven), 4),
                      "kutu": [round(v, 1) for v in kutu]})
    return sorted(cikti, key=lambda d: d["guven"], reverse=True)


def tani_tahmin(goruntu_yolu: str, agirlik: str, conf: float, imgsz: int = 1024) -> list[dict]:
    """S5: bir röntgende tanıları bulur."""
    sonuc = _model(str(agirlik)).predict(str(goruntu_yolu), conf=conf, iou=VARSAYILAN_IOU, imgsz=imgsz,
                                          agnostic_nms=False, verbose=False)[0]
    return sonuctan_liste(sonuc)
