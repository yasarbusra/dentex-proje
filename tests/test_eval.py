"""Akıl sağlığı testi (K6-C3): gerçek etiketler tahmin olarak verilince AP50 = 1.
K6-F hazırlığı (test etiketi, duyarlılık, CSV) dosyanın sonunda; yalnız SAHTE etiketle çalışır."""
import csv
import json

import pytest

from src.data.donustur import DENTEX_TANI
from src.eval.__main__ import main
from src.eval.dentex_eval import evaluate
from src.eval.donustur import tahmine_cevir
from src.eval.duyarlilik import sinif_duyarliligi
from src.eval.test_etiket import haric_listesi, test_gt as gt_kur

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


# --- Test seti (K6-F) ---

KUTU = {"çürük": [100, 100, 180, 220], "lezyon": [300, 100, 380, 220], "küretaj": [500, 100, 580, 220]}


def _etiket(klasor, ad, sekiller):
    d = {"imagePath": f"{ad}.png", "imageWidth": 1000, "imageHeight": 500, "shapes": [
        {"label": f"1-{sinif}-{fdi}", "points": [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]}
        for sinif, fdi, (x1, y1, x2, y2) in sekiller]}
    (klasor / f"{ad}.json").write_text(json.dumps(d), encoding="utf-8")


def _rapor(ad, bulgular):
    return {"goruntu": f"{ad}.png", "genislik": 1000, "yukseklik": 500, "model": {}, "bulgular": [
        {"dis": fdi, "tani": tani, "guven": guven, "kutu": kutu, "dis_kutusu": kutu, "eslesme_iou": 1.0,
         "dusuk_guven": False} for fdi, tani, guven, kutu in bulgular]}


@pytest.fixture
def etiketler(tmp_path):
    klasor = tmp_path / "test_label"
    klasor.mkdir()
    _etiket(klasor, "test_0", [("çürük", 36, KUTU["çürük"]), ("lezyon", 46, KUTU["lezyon"]),
                               ("küretaj", 11, KUTU["küretaj"])])
    _etiket(klasor, "test_1", [])
    _etiket(klasor, "test_2", [("çürük", 16, KUTU["çürük"])])  # sızıntı listesinde
    (tmp_path / "cikarilan.txt").write_text("test_2.png\n")
    return klasor


def test_haric_listesi_bos(tmp_path):
    (tmp_path / "a.txt").write_text("yok\n")
    assert haric_listesi(tmp_path / "a.txt") == set()


def test_gt_donusumu(etiketler):
    gt = gt_kur(etiketler, {"test_2.png"})
    assert [im["file_name"] for im in gt["images"]] == ["test_0.png", "test_1.png"]  # boş görüntü de kalır
    assert len(gt["annotations"]) == 2  # küretaj dışarıda
    a = gt["annotations"][0]
    assert (a["id"], a["bbox"], a["category_id_1"], a["category_id_2"]) == (1, [100, 100, 80, 120], 2, 5)


def test_duyarlilik_esik_ve_sinif(etiketler):
    gt = gt_kur(etiketler, {"test_2.png"})
    r = [_rapor("test_0", [(36, "çürük", 0.9, KUTU["çürük"]), (46, "periapikal lezyon", 0.1, KUTU["lezyon"])]),
         _rapor("test_1", [])]
    d = sinif_duyarliligi(r, gt, 0.35)
    assert d["çürük"] == {"dogru": 1, "toplam": 1, "duyarlilik": 1.0}
    assert d["periapikal lezyon"] == {"dogru": 0, "toplam": 1, "duyarlilik": 0.0}  # eşik altı
    assert d["derin çürük"]["duyarlilik"] is None


def test_duyarlilik_degiyor(etiketler):
    gt = gt_kur(etiketler, {"test_2.png"})
    r = [_rapor("test_0", [(36, "çürük", 0.9, [179, 219, 300, 300]),  # tek piksel kesişim
                           (46, "periapikal lezyon", 0.9, [380, 100, 420, 220]),  # yalnız kenar komşu
                           (46, "periapikal lezyon", 0.1, KUTU["lezyon"])]),  # eşik altı
         _rapor("test_1", [])]
    d = sinif_duyarliligi(r, gt, 0.35, "degiyor")
    assert d["çürük"] == {"dogru": 1, "toplam": 1, "duyarlilik": 1.0}
    assert d["periapikal lezyon"]["dogru"] == 0
    assert sinif_duyarliligi(r, gt, 0.35)["çürük"]["dogru"] == 0  # IoU ölçütünde sayılmaz
    with pytest.raises(ValueError, match="ölçüt"):
        sinif_duyarliligi(r, gt, 0.35, "baska")


def test_komut_satiri_test_seti_ve_csv(etiketler, tmp_path):
    raporlar = tmp_path / "raporlar"
    raporlar.mkdir()
    for ad, bulgular in (("test_0", [(36, "çürük", 0.9, KUTU["çürük"]),
                                     (46, "periapikal lezyon", 0.8, KUTU["lezyon"])]), ("test_1", [])):
        (raporlar / f"{ad}.json").write_text(json.dumps(_rapor(ad, bulgular)), encoding="utf-8")
    (tmp_path / "esik.yaml").write_text("conf_rapor: 0.35\n")
    arg = ["--bolme", "test", "--raporlar", str(raporlar), "--gt", str(etiketler), "--cikarilanlar",
           str(tmp_path / "cikarilan.txt"), "--esik-tani", str(tmp_path / "esik.yaml"),
           "--csv", str(tmp_path / "sonuclar.csv"), "--kosu"]
    sonuc = main(arg + ["son_islemli"])
    assert sonuc["Diagnosis"]["AP50"] == pytest.approx(1) and sonuc["Enumeration"]["AP50"] == pytest.approx(1)
    main(arg + ["son_islemsiz"])
    with open(tmp_path / "sonuclar.csv", newline="", encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    assert {s["kosu"] for s in satirlar} == {"son_islemli", "son_islemsiz"}
    assert {s["goruntu_sayisi"] for s in satirlar} == {"2"}
    for duzey in ("Duyarlilik", "DuyarlilikDegiyor"):
        assert sum(s["duzey"] == duzey for s in satirlar) == 8  # 4 tanı x 2 koşu
    with pytest.raises(ValueError, match="zaten var"):
        main(arg + ["son_islemli"])


def test_gecersiz_dis_numarasi_yalniz_tani_duzeyinde(etiketler):
    _etiket(etiketler, "test_3", [("çürük", 99, KUTU["çürük"])])
    gt = gt_kur(etiketler, {"test_0.png", "test_2.png"})
    a, = gt["annotations"]
    assert (a["category_id_1"], a["category_id_2"]) == (-1, -1)
    raporlar = [_rapor("test_1", []), _rapor("test_3", [(36, "çürük", 0.9, KUTU["çürük"])])]
    assert evaluate(gt, tahmine_cevir(raporlar, gt))["Diagnosis"]["AP50"] == pytest.approx(1)
