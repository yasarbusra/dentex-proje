"""Resmi DENTEX değerlendirmesinin Docker'sız karşılığı.

Kaynak: github.com/ibrahimethemhamamci/DENTEX, DentexChallenge-AlgorithmPhases-Evaluation-Docker/evaluation.py
Mantık birebir: her hiyerarşi düzeyi (kadran=category_id_1, numara=category_id_2 [1-8, FDI değil],
tanı=category_id_3) için ayrı COCOeval bbox; skor = üç düzeyin ortalaması.

Tahmin biçimi (bizim dental rapordan üretilir):
    [{"image_id": int, "bbox": [x, y, w, h], "score": float,
      "category_id_1": q0, "category_id_2": t0, "category_id_3": d0}, ...]   # hepsi 0 tabanlı

    python dentex_eval.py <gt.json> <tahmin.json>
"""
import copy
import json
import sys

from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

LEVELS = {"Quadrant": "categories_1", "Enumeration": "categories_2", "Diagnosis": "categories_3"}


def evaluate(gt: dict, preds: list) -> dict:
    out = {}
    for name, cat in LEVELS.items():
        key = "category_id_" + cat.split("_")[1]
        g = copy.deepcopy({"images": gt["images"], "annotations": gt["annotations"], "categories": gt[cat]})
        for a in g["annotations"]:
            a["category_id"] = a[key]
        coco = COCO()
        coco.dataset = g
        coco.createIndex()
        if not preds:
            out[name] = {"AP": 0.0, "AP50": 0.0, "AP75": 0.0, "AR": 0.0}
            continue
        dt = coco.loadRes([{"image_id": p["image_id"], "bbox": p["bbox"], "score": p["score"],
                            "category_id": p[key]} for p in preds])
        e = COCOeval(coco, dt, "bbox")
        e.evaluate(); e.accumulate(); e.summarize()
        out[name] = {"AP": e.stats[0], "AP50": e.stats[1], "AP75": e.stats[2], "AR": e.stats[8]}
    out["Aggregates"] = {m: sum(out[n][m] for n in LEVELS) / len(LEVELS) for m in ("AP", "AP50", "AP75", "AR")}
    return out


def selfcheck(gt_path):
    """GT'yi tahmin diye verince her şey 1.0 çıkmalı; tanıyı kaydırınca Diagnosis düşmeli."""
    gt = json.load(open(gt_path, encoding="utf-8"))
    perfect = [{**{k: a[k] for k in ("image_id", "bbox", "category_id_1", "category_id_2", "category_id_3")},
                "score": 1.0} for a in gt["annotations"]]
    r = evaluate(gt, perfect)
    assert all(abs(r[n]["AP50"] - 1) < 1e-6 for n in LEVELS), r
    wrong = [{**p, "category_id_3": (p["category_id_3"] + 1) % 4} for p in perfect]
    r2 = evaluate(gt, wrong)
    assert r2["Diagnosis"]["AP50"] < 0.1 and abs(r2["Quadrant"]["AP50"] - 1) < 1e-6, r2
    print("selfcheck ok")


if __name__ == "__main__":
    if sys.argv[1] == "--selfcheck":
        selfcheck(sys.argv[2])
    else:
        res = evaluate(json.load(open(sys.argv[1], encoding="utf-8")), json.load(open(sys.argv[2], encoding="utf-8")))
        print(json.dumps(res, indent=2))
