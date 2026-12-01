"""Akıl sağlığı testi (K6-C3): gerçek etiketler tahmin olarak verilince AP50 = 1."""
from src.eval.dentex_eval import evaluate


def _gt():
    kat = lambda n: [{"id": i, "name": str(i)} for i in range(n)]
    imgs = [{"id": i, "width": 1000, "height": 500, "file_name": f"{i}.png"} for i in range(2)]
    # annotation id 1'den başlar: pycocotools id=0'ı "eşleşmemiş" işareti sayar, 0 id'li kutu hiç eşleşmez
    ann = [{"id": k + 1, "image_id": k % 2, "bbox": [100 * k, 50, 80, 120], "area": 9600, "iscrowd": 0,
            "category_id_1": k % 4, "category_id_2": k % 8, "category_id_3": k % 4} for k in range(8)]
    return {"images": imgs, "annotations": ann, "categories_1": kat(4), "categories_2": kat(8), "categories_3": kat(4)}


def _tahmin(gt, kaydir=0):
    return [{"image_id": a["image_id"], "bbox": a["bbox"], "score": 1.0, "category_id_1": a["category_id_1"],
             "category_id_2": a["category_id_2"], "category_id_3": (a["category_id_3"] + kaydir) % 4}
            for a in gt["annotations"]]


def test_mukemmel_tahmin_ap1():
    gt = _gt()
    r = evaluate(gt, _tahmin(gt))
    assert all(abs(r[n]["AP50"] - 1) < 1e-6 for n in ("Quadrant", "Enumeration", "Diagnosis"))


def test_yanlis_tani_yalniz_tani_skorunu_dusurur():
    gt = _gt()
    r = evaluate(gt, _tahmin(gt, kaydir=1))
    assert r["Diagnosis"]["AP50"] < 0.1 and abs(r["Quadrant"]["AP50"] - 1) < 1e-6


def test_bos_tahmin_sifir():
    assert evaluate(_gt(), [])["Aggregates"]["AP50"] == 0.0
