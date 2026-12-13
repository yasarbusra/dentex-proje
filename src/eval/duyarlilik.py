"""Tanı sınıfı başına duyarlılık (K6-F3).

Bir gerçek kutu, aynı tanıyı taşıyan ve güveni `conf_rapor` ve üstü olan bir bulguyla IoU >= 0,5 eşleşirse
bulunmuş sayılır (bire bir). Diş numarası şartı aranmaz. Eşleştirme K3'ün `val_analiz.eslestir`'idir.
"""
from pathlib import Path

from src.common.sabitler import TANI_ADLARI
from src.data.donustur import DENTEX_TANI
from src.report.val_analiz import eslestir


def sinif_duyarliligi(raporlar: list[dict], gt: dict, conf_rapor: float) -> dict:
    """{tanı: {"dogru", "toplam", "duyarlilik"}}; gerçek kutusu olmayan sınıfta duyarlilik None."""
    tani = {c["id"]: DENTEX_TANI[c["name"]] for c in gt["categories_3"]}
    ad = {im["id"]: Path(im["file_name"]).stem for im in gt["images"]}
    gercek = {a: [] for a in ad.values()}
    for a in gt["annotations"]:
        x, y, w, h = a["bbox"]
        gercek[ad[a["image_id"]]].append({"tani": tani[a["category_id_3"]], "kutu": [x, y, x + w, y + h]})
    bulgular = {Path(r["goruntu"]).stem: [b for b in r["bulgular"] if b["guven"] >= conf_rapor] for r in raporlar}

    say = {t: [0, 0] for t in TANI_ADLARI}
    for goruntu, kutular in gercek.items():
        bulunan = {j for _, j in eslestir(bulgular.get(goruntu, []), kutular)[0]}
        for j, k in enumerate(kutular):
            say[k["tani"]][0] += j in bulunan
            say[k["tani"]][1] += 1
    return {t: {"dogru": d, "toplam": n, "duyarlilik": d / n if n else None} for t, (d, n) in say.items()}
