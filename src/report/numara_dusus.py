"""DENTEX val → test numara düzeyi düşüşünün analizi (K3-E, test sonrası). Ayar DEĞİŞTİRMEZ, yalnız okur.

    python -m src.report.numara_dusus --val-raporlar <val S6 (--ap)> --val-gt <validation_triple.json> \
        --test-raporlar <son_islemli> --test-gt <raw/test_label> --cikti results/dentex_hata

İki soru:
1. Etiket şeması: testte derin çürük etiketi yok. Tanı düzeyinde COCOeval etiketsiz sınıfı hesaptan çıkarır (o sınıfın
   tahminleri yok sayılır); kadran ve numara düzeyinde aynı tahminler kendi kadran/numara sınıfında sayılır. Val'i
   "test gibi" (derin çürük GT'si silinmiş) ve iki seti "derin çürüksüz" (GT + tahmin silinmiş) yeniden ölçer.
2. Numara (kadran içi 1-8) başına AP50 ve gerçek kutu sayısı: numara AP'si 8 sınıfın ağırlıksız ortalamasıdır.

Değerlendirme `src.eval` ile aynıdır (aynı dönüşüm, aynı COCOeval). Val raporları dondurulmuş ağırlıklarla yeniden üretilebilir:
`python -m src.pipeline --girdi <raw/images/val> --cikti <klasör> --dis <dis_bulucu_final.pt> --tani <tani_bulucu_final.pt> --ap`

Çıktı: numara_dusus.csv (kosu, duzey, AP50) · numara_basi.csv (bolme, derin_curuk, numara, AP50, gercek_kutu).
"""
import argparse
import contextlib
import copy
import csv
import io
import json
from pathlib import Path

from pycocotools.coco import COCO
from pycocotools.cocoeval import COCOeval

from src.eval.dentex_eval import LEVELS
from src.eval.donustur import raporlari_oku, tahmine_cevir
from src.eval.test_etiket import CIKARILANLAR, haric_listesi, test_gt

DERIN = "Deep Caries"


def _coco(gt: dict, preds: list, key: str, cats: list) -> COCOeval:
    g = copy.deepcopy({"images": gt["images"], "annotations": gt["annotations"], "categories": cats})
    for a in g["annotations"]:
        a["category_id"] = a[key]
    with contextlib.redirect_stdout(io.StringIO()):  # pycocotools her adımda yazar
        c = COCO()
        c.dataset = g
        c.createIndex()
        e = COCOeval(c, c.loadRes([{"image_id": p["image_id"], "bbox": p["bbox"], "score": p["score"],
                                    "category_id": p[key]} for p in preds]), "bbox")
        e.evaluate(), e.accumulate(), e.summarize()
    return e


def ap50(gt: dict, preds: list) -> dict:
    """Düzey -> AP50 ve Genel (üçünün ortalaması); `src.eval.dentex_eval.evaluate` ile aynı sayı."""
    r = {n: _coco(gt, preds, "category_id_" + cat.split("_")[1], gt[cat]).stats[1] for n, cat in LEVELS.items()}
    r["Aggregates"] = sum(r.values()) / len(LEVELS)
    return r


def numara_basi(gt: dict, preds: list) -> dict:
    """numara (1-8) -> (AP50 ya da None, gerçek kutu sayısı)."""
    e = _coco(gt, preds, "category_id_2", gt["categories_2"])
    p = e.eval["precision"][0, :, :, 0, -1]  # IoU 0,5 · tüm alanlar · maxDet 100
    out = {}
    for k, cid in enumerate(e.params.catIds):
        v = p[:, k][p[:, k] > -1]
        out[cid + 1] = (float(v.mean()) if v.size else None, int(sum(a["category_id_2"] == cid for a in gt["annotations"])))
    return out


def derinsiz(gt: dict, preds: list | None = None):
    """Derin çürük GT kutularını (ve verilirse tahminlerini) çıkarır."""
    ids = {c["id"] for c in gt["categories_3"] if c["name"] == DERIN}
    g = {**gt, "annotations": [a for a in gt["annotations"] if a["category_id_3"] not in ids]}
    return g if preds is None else (g, [p for p in preds if p["category_id_3"] not in ids])


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m src.report.numara_dusus")
    ap.add_argument("--val-raporlar", required=True, type=Path)
    ap.add_argument("--val-gt", required=True, type=Path)
    ap.add_argument("--test-raporlar", required=True, type=Path)
    ap.add_argument("--test-gt", required=True, type=Path)
    ap.add_argument("--cikarilanlar", default=CIKARILANLAR)
    ap.add_argument("--cikti", required=True, type=Path)
    a = ap.parse_args(argv)
    vg = json.loads(a.val_gt.read_text(encoding="utf-8"))
    vp = tahmine_cevir(raporlari_oku(a.val_raporlar), vg)
    tg = test_gt(a.test_gt, haric_listesi(a.cikarilanlar))
    tp = tahmine_cevir(raporlari_oku(a.test_raporlar), tg)
    kosular = {
        "val_resmi": (vg, vp),
        "val_derin_gt_yok": (derinsiz(vg), vp),
        "val_derinsiz": derinsiz(vg, vp),
        "test_resmi": (tg, tp),
        "test_derinsiz": derinsiz(tg, tp),
    }
    a.cikti.mkdir(parents=True, exist_ok=True)
    with open(a.cikti / "numara_dusus.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kosu", "duzey", "AP50"])
        for ad, (g, p) in kosular.items():
            for duzey, d in ap50(g, p).items():
                w.writerow([ad, duzey, round(d, 4)])
                print(f"{ad:<18}{duzey:<12}{d:.4f}")
    with open(a.cikti / "numara_basi.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["bolme", "derin_curuk", "numara", "AP50", "gercek_kutu"])
        for ad in ("val_resmi", "val_derinsiz", "test_resmi", "test_derinsiz"):
            bolme, derin = ad.split("_")[0], "var" if ad.endswith("resmi") else "yok"
            for n, (d, say) in numara_basi(*kosular[ad]).items():
                w.writerow([bolme, derin, n, "" if d is None else round(d, 4), say])
    print(f"[yazıldı] {a.cikti / 'numara_dusus.csv'}, {a.cikti / 'numara_basi.csv'}")


if __name__ == "__main__":
    main()
