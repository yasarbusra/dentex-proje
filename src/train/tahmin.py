"""Diş bulucu çıkarımı (K2-D1, sözleşme S4). Pipeline (K6, S7) bunu çağırır.

    from src.train.tahmin import dis_tahmin
    disler = dis_tahmin("panoramik.png", "<KOK>/weights/dis_bulucu_final.pt", conf=0.25)
    # -> [{"fdi": 36, "guven": 0.91, "kutu": [x1, y1, x2, y2], "ikinci_fdi": None, "duzeltildi": False}, ...]

- Kutular ORİJİNAL görüntünün piksel koordinatındadır (Ultralytics `boxes.xyxy` zaten orijinal boyuttadır;
  1024'e küçültülmüş koordinat değildir). Her kutu görüntü sınırına kırpılır.
- Sınıf -> FDI dönüşümü tek kaynaktan: `src.common.fdi.sinif_to_fdi` (D-03).
- `agnostic_nms=True` (D-05): aynı dişe iki farklı numaralı kutu çıkmasını NMS aşamasında engeller.
- AP hesaplarken `conf=0.001`, rapor için `configs/esik_dis.yaml`'daki eşik kullanılır (D-06).
- Model dosyası her çağrıda yeniden yüklenmez (ağırlık yoluna göre önbellek).
- Çıktı güvene göre azalan sıradadır. Numara düzeltmesi burada YAPILMAZ: ardından `son_islem()` çağrılır.

Bu dosyanın sahibi K2'dir.
"""
from __future__ import annotations

from functools import lru_cache

from src.common.fdi import sinif_to_fdi

VARSAYILAN_IOU = 0.7
VARSAYILAN_IMGSZ = 1024


@lru_cache(maxsize=4)
def _model(agirlik: str):
    from ultralytics import YOLO  # GPU'suz testlerde ultralytics gerekmesin diye burada
    return YOLO(agirlik)


def _liste(x):
    return x.tolist() if hasattr(x, "tolist") else list(x)


def sonuctan_liste(sonuc) -> list[dict]:
    """Tek bir Ultralytics `Results` nesnesini S4 listesine çevirir (test edilebilir ayrı adım)."""
    yukseklik, genislik = sonuc.orig_shape[:2]
    kutular = sonuc.boxes
    cikti = []
    for (x1, y1, x2, y2), guven, sinif in zip(_liste(kutular.xyxy), _liste(kutular.conf), _liste(kutular.cls)):
        kutu = [min(max(float(x1), 0.0), genislik), min(max(float(y1), 0.0), yukseklik),
                min(max(float(x2), 0.0), genislik), min(max(float(y2), 0.0), yukseklik)]
        cikti.append({"fdi": sinif_to_fdi(int(sinif)), "guven": round(float(guven), 4),
                      "kutu": [round(v, 1) for v in kutu], "ikinci_fdi": None, "duzeltildi": False})
    return sorted(cikti, key=lambda d: d["guven"], reverse=True)


def dis_tahmin(goruntu_yolu: str, agirlik: str, conf: float, agnostic_nms: bool = True,
               iou: float = VARSAYILAN_IOU, imgsz: int = VARSAYILAN_IMGSZ) -> list[dict]:
    """S4: bir röntgende dişleri bulur. `iou` ve `imgsz` isteğe bağlıdır (esik_dis.yaml'daki değerler)."""
    sonuc = _model(str(agirlik)).predict(str(goruntu_yolu), conf=conf, iou=iou, imgsz=imgsz,
                                          agnostic_nms=agnostic_nms, verbose=False)[0]
    return sonuctan_liste(sonuc)
