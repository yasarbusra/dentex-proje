"""Tanı sınıfı başına duyarlılık (K6-F3).

Bir gerçek kutu, aynı tanıyı taşıyan ve güveni `conf_rapor` ve üstü olan bir bulguyla eşleşirse bulunmuş
sayılır. Diş numarası şartı aranmaz. İki ölçüt:

- `iou` (varsayılan): IoU >= 0,5, bire bir. Eşleştirme K3'ün `val_analiz.eslestir`'idir.
- `degiyor`: en az bir ortak piksel; bire bir değildir. DENTEX → Tufts düşüşünün ana ölçütü
  (`rapor/bolumler/K4_tufts.md` §8.2); Tufts tarafındaki karşılığı `src/tufts/eslestir.degiyor`.
"""
import math
from pathlib import Path

from src.common.sabitler import TANI_ADLARI
from src.data.donustur import DENTEX_TANI
from src.report.val_analiz import eslestir


def _pikseller(kutu):
    """Kutunun kapsadığı tamsayı piksel aralığı (Tufts değme testiyle aynı yuvarlama)."""
    return math.floor(kutu[0]), math.floor(kutu[1]), math.ceil(kutu[2]), math.ceil(kutu[3])


def _degiyor(a, b) -> bool:
    a, b = _pikseller(a), _pikseller(b)
    return max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3])


def sinif_duyarliligi(raporlar: list[dict], gt: dict, conf_rapor: float, olcut: str = "iou") -> dict:
    """{tanı: {"dogru", "toplam", "duyarlilik"}}; gerçek kutusu olmayan sınıfta duyarlilik None."""
    if olcut not in ("iou", "degiyor"):
        raise ValueError(f"bilinmeyen ölçüt: {olcut}")
    tani = {c["id"]: DENTEX_TANI[c["name"]] for c in gt["categories_3"]}
    ad = {im["id"]: Path(im["file_name"]).stem for im in gt["images"]}
    gercek = {a: [] for a in ad.values()}
    for a in gt["annotations"]:
        x, y, w, h = a["bbox"]
        gercek[ad[a["image_id"]]].append({"tani": tani[a["category_id_3"]], "kutu": [x, y, x + w, y + h]})
    bulgular = {Path(r["goruntu"]).stem: [b for b in r["bulgular"] if b["guven"] >= conf_rapor] for r in raporlar}

    say = {t: [0, 0] for t in TANI_ADLARI}
    for goruntu, kutular in gercek.items():
        tahmin = bulgular.get(goruntu, [])
        if olcut == "iou":
            bulunan = {j for _, j in eslestir(tahmin, kutular)[0]}
        else:
            bulunan = {j for j, k in enumerate(kutular)
                       if any(b["tani"] == k["tani"] and _degiyor(b["kutu"], k["kutu"]) for b in tahmin)}
        for j, k in enumerate(kutular):
            say[k["tani"]][0] += j in bulunan
            say[k["tani"]][1] += 1
    return {t: {"dogru": d, "toplam": n, "duyarlilik": d / n if n else None} for t, (d, n) in say.items()}
