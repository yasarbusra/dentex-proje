"""Akıl sağlığı testi (K6-C3): gerçek etiketler tahmin olarak verilince AP50 = 1."""
import json

import pytest

from src.data.donustur import DENTEX_TANI
from src.eval.__main__ import main
from src.eval.dentex_eval import evaluate
from src.eval.donustur import tahmine_cevir

DUZEYLER = ("Quadrant", "Enumeration", "Diagnosis")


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


# --- S6 raporlarından uçtan uca (K6-C2/C3) ---

def _gercek_bicimli_gt():
    """validation_triple.json ile aynı yapı: 0 tabanlı kategori id'leri, DENTEX'in kendi tanı sırası."""
    kat = lambda adlar: [{"id": i, "name": a} for i, a in enumerate(adlar)]
    imgs = [{"id": i + 1, "width": 1000, "height": 500, "file_name": f"val_{i}.png"} for i in range(2)]
    ann = [{"id": k + 1, "image_id": k % 2 + 1, "bbox": [110 * k, 50, 80, 120], "area": 9600, "iscrowd": 0,
            "category_id_1": k % 4, "category_id_2": k, "category_id_3": k % 4} for k in range(8)]
    return {"images": imgs, "annotations": ann, "categories_1": kat("1234"), "categories_2": kat("12345678"),
            "categories_3": kat(["Impacted", "Caries", "Periapical Lesion", "Deep Caries"])}


def _raporlar(gt):
    """Gerçek etiketlerin S6 raporu hali."""
    adlar = {c["id"]: DENTEX_TANI[c["name"]] for c in gt["categories_3"]}
    raporlar = []
    for im in gt["images"]:
        bulgular = []
        for a in (a for a in gt["annotations"] if a["image_id"] == im["id"]):
            x, y, w, h = a["bbox"]
            kutu = [x, y, x + w, y + h]
            bulgular.append({"dis": (a["category_id_1"] + 1) * 10 + a["category_id_2"] + 1,
                             "tani": adlar[a["category_id_3"]], "guven": 1.0, "kutu": kutu, "dis_kutusu": kutu,
                             "eslesme_iou": 1.0, "dusuk_guven": False})
        raporlar.append({"goruntu": im["file_name"], "genislik": im["width"], "yukseklik": im["height"],
                         "model": {}, "bulgular": bulgular})
    return raporlar


def test_gt_raporlari_ap1():
    gt = _gercek_bicimli_gt()
    r = evaluate(gt, tahmine_cevir(_raporlar(gt), gt))
    assert all(abs(r[n][m] - 1) < 1e-6 for n in DUZEYLER for m in ("AP", "AP50"))


def test_donusum_alanlari():
    gt = _gercek_bicimli_gt()
    rapor = _raporlar(gt)
    rapor[0]["bulgular"] = [{"dis": 36, "tani": "derin çürük", "guven": 0.8, "kutu": [10, 20, 40, 70],
                             "dis_kutusu": [10, 20, 40, 70], "eslesme_iou": 0.9, "dusuk_guven": False}]
    rapor[0]["goruntu"] = "val_0"  # uzantısız ad da kabul edilir
    assert tahmine_cevir(rapor, gt)[0] == {"image_id": 1, "bbox": [10, 20, 30, 50], "score": 0.8,
                                           "category_id_1": 2, "category_id_2": 5, "category_id_3": 3}


def test_dissiz_bulgu_yalniz_tani_duzeyinde_sayilir():
    gt = _gercek_bicimli_gt()
    raporlar = _raporlar(gt)
    for r in raporlar:
        for b in r["bulgular"]:
            b.update(dis=None, dis_kutusu=None, eslesme_iou=None, dusuk_guven=True)
    s = evaluate(gt, tahmine_cevir(raporlar, gt))
    assert abs(s["Diagnosis"]["AP50"] - 1) < 1e-6
    assert s["Quadrant"]["AP50"] == 0 and s["Enumeration"]["AP50"] == 0


@pytest.mark.parametrize("boz, mesaj", [
    (lambda r: r.pop(), "raporu yok"),
    (lambda r: r.append(r[0]), "iki rapor"),
    (lambda r: r[0].update(goruntu="val_99.png"), "olmayan görüntü"),
    (lambda r: r[0].update(genislik=1280), "rapor boyutu"),
])
def test_uyumsuz_rapor_kumesi_hata(boz, mesaj):
    gt = _gercek_bicimli_gt()
    raporlar = _raporlar(gt)
    boz(raporlar)
    with pytest.raises(ValueError, match=mesaj):
        tahmine_cevir(raporlar, gt)


def _dosyalara_yaz(klasor, gt):
    for r in _raporlar(gt):
        (klasor / f"{r['goruntu'][:-4]}.json").write_text(json.dumps(r), encoding="utf-8")
    yol = klasor.parent / "gt.json"
    yol.write_text(json.dumps(gt), encoding="utf-8")
    return yol


def test_komut_satiri(tmp_path):
    (tmp_path / "raporlar").mkdir()
    gt_yolu = _dosyalara_yaz(tmp_path / "raporlar", _gercek_bicimli_gt())
    sonuc = main(["--bolme", "val", "--raporlar", str(tmp_path / "raporlar"), "--gt", str(gt_yolu),
                  "--cikti", str(tmp_path / "sonuc.json")])
    assert abs(sonuc["Aggregates"]["AP"] - 1) < 1e-6
    assert json.loads((tmp_path / "sonuc.json").read_text())["Diagnosis"]["AP50"] == pytest.approx(1)


@pytest.mark.parametrize("bolme, onek", [("test", "val_"), ("val", "test_")])
def test_komut_satiri_test_setini_reddeder(tmp_path, bolme, onek):
    gt = _gercek_bicimli_gt()
    for i, im in enumerate(gt["images"]):
        im["file_name"] = f"{onek}{i}.png"
    (tmp_path / "raporlar").mkdir()
    gt_yolu = _dosyalara_yaz(tmp_path / "raporlar", gt)
    with pytest.raises(SystemExit):
        main(["--bolme", bolme, "--raporlar", str(tmp_path / "raporlar"), "--gt", str(gt_yolu)])
