"""DENTEX JSON -> YOLO (K1-B/C, S1).

Alan adları (K1-A3, JSON açılıp doğrulandı): category_id_1 = kadran, category_id_2 = diş, category_id_3 = tanı;
hepsi 0 TABANLI (kadran 0-3, diş 0-7). FDI = kadran_dis_to_fdi(c1 + 1, c2 + 1).
Tanı eşlemesi NUMARAYLA DEĞİL ADLA yapılır (categories_3 adları -> TANI_ADLARI); DENTEX'in sırası bizimkinden farklı.

Test etiketleri HF'de farklı şemada (LabelMe, "<kod>-<ad>-<FDI>", 8 sınıf). Yalnız kesin karşılığı olan 3 sınıf alınır.
"derin çürük" test setinde YOK; "küretaj" (265 kutu) anlamı belirsiz -> dışarıda. Ekip kararı bekliyor.

Çıktı (S1):
    <veri>/yolo/dis_numara/{images,labels}/{train,val}/   + dis_numara.yaml   (%90/%10, seed=42, görüntü düzeyinde)
    <veri>/yolo/tani/{images,labels}/{train,val,test}/    + tani.yaml         (resmi 705 / 50 / 250 - sızıntı)
    <veri>/yolo/donusum_bilgisi.json
Görüntüler raw/images'tan hard link ile yerleştirilir (aynı diskte kopya yok), olmazsa kopyalanır.
"""
import collections
import datetime
import json
import os
import random
import re
import shutil
from pathlib import Path

from src.common.fdi import fdi_to_sinif, kadran_dis_to_fdi, sinif_to_fdi
from src.common.sabitler import SEED, TANI_ADLARI

DENTEX_TANI = {"Caries": "çürük", "Deep Caries": "derin çürük", "Periapical Lesion": "periapikal lezyon",
               "Impacted": "gömülü diş"}
TEST_TANI = {"çürük": "çürük", "lezyon": "periapikal lezyon", "gömülü": "gömülü diş"}


def coco_to_yolo(kutu, w, h):
    """COCO [x, y, gen, yuk] (sol üst köşe, piksel) -> YOLO (xc, yc, gen, yuk), görüntü boyutuna bölünmüş."""
    x, y, bw, bh = kutu
    return (x + bw / 2) / w, (y + bh / 2) / h, bw / w, bh / h


def _satir(sinif, kutu, w, h):
    return f"{sinif} " + " ".join(f"{v:.6f}" for v in coco_to_yolo(kutu, w, h))


def poligon_kutu(noktalar):
    xs, ys = [p[0] for p in noktalar], [p[1] for p in noktalar]
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def dis_sinifi(a) -> int:
    return fdi_to_sinif(kadran_dis_to_fdi(a["category_id_1"] + 1, a["category_id_2"] + 1))


def tani_eslemesi(coco) -> dict:
    """categories_3 id -> TANI_ADLARI sırası. Bilinmeyen ad hata verir."""
    return {c["id"]: TANI_ADLARI.index(DENTEX_TANI[c["name"]]) for c in coco["categories_3"]}


def coco_etiketleri(coco, sinif_fn):
    """COCO -> {dosya adı: (W, H, [yolo satırları])}"""
    gor = {im["id"]: im for im in coco["images"]}
    out = {im["file_name"]: (im["width"], im["height"], []) for im in coco["images"]}
    for a in coco["annotations"]:
        im = gor[a["image_id"]]
        out[im["file_name"]][2].append(_satir(sinif_fn(a), a["bbox"], im["width"], im["height"]))
    return out


def test_etiketleri(klasor: Path):
    """LabelMe -> (etiketler, atlanan ad sayacı)"""
    etiket, atlanan = {}, collections.Counter()
    for f in sorted(klasor.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        W, H, satirlar = d["imageWidth"], d["imageHeight"], []
        for s in d["shapes"]:
            m = re.fullmatch(r"(\d+)-(.+)-(\d\d)", s["label"])
            if not m:
                atlanan["biçimsiz"] += 1
            elif m.group(2) in TEST_TANI:
                satirlar.append(_satir(TANI_ADLARI.index(TEST_TANI[m.group(2)]), poligon_kutu(s["points"]), W, H))
            else:
                atlanan[m.group(2)] += 1
        etiket[d["imagePath"]] = (W, H, satirlar)
    return etiket, atlanan


def yari_kontrolu(enum_coco) -> dict:
    """Panoramikte hastanın sağı görüntünün solunda: 1x ve 4x sol yarıda olmalı.
    Kadran başına yanlış yarıdaki kutu oranı. ~%1-3 normal (orta hat dişleri); %50+ = kadran ters çevrilmiş."""
    gor = {im["id"]: im for im in enum_coco["images"]}
    kotu, top = collections.Counter(), collections.Counter()
    for a in enum_coco["annotations"]:
        q = a["category_id_1"] + 1
        sol = a["bbox"][0] + a["bbox"][2] / 2 < gor[a["image_id"]]["width"] / 2
        top[q] += 1
        kotu[q] += sol != (q in (1, 4))
    return {q: round(kotu[q] / top[q], 4) for q in sorted(top)}


def _yerlestir(kaynak: Path, hedef: Path):
    if hedef.exists():
        return
    try:
        os.link(kaynak, hedef)
    except OSError:
        shutil.copy2(kaynak, hedef)


def _set_yaz(kok: Path, bolmeler: dict, kaynak: Path, etiketler: dict, adlar: list):
    """bolmeler: {bolme: [dosya adları]} -> images/labels klasörleri + <ad>.yaml"""
    for bolme, dosyalar in bolmeler.items():
        (kok / "images" / bolme).mkdir(parents=True, exist_ok=True)
        (kok / "labels" / bolme).mkdir(parents=True, exist_ok=True)
        for ad in dosyalar:
            _yerlestir(kaynak / ad, kok / "images" / bolme / ad)
            satirlar = etiketler[ad][2]
            (kok / "labels" / bolme / (Path(ad).stem + ".txt")).write_text(
                "\n".join(satirlar) + ("\n" if satirlar else ""), encoding="utf-8")
    yaml = [f"path: {kok.resolve().as_posix()}"] + [f"{b}: images/{b}" for b in bolmeler] + ["names:"]
    yaml += [f"  {i}: '{n}'" for i, n in enumerate(adlar)]
    (kok / f"{kok.name}.yaml").write_text("\n".join(yaml) + "\n", encoding="utf-8")


def donustur(veri: Path, test_cikarilanlar: set) -> dict:
    raw, yolo = veri / "raw", veri / "yolo"
    oku = lambda ad: json.loads((raw / ad).read_text(encoding="utf-8"))
    enum, hastalik, val = (oku("train_quadrant_enumeration.json"),
                           oku("train_quadrant_enumeration_disease.json"), oku("validation_triple.json"))

    # Diş numarası seti: %90 / %10, seed=42, görüntü düzeyinde
    ad = sorted(im["file_name"] for im in enum["images"])
    random.Random(SEED).shuffle(ad)
    k = round(len(ad) * 0.9)
    dis_et = coco_etiketleri(enum, dis_sinifi)
    _set_yaz(yolo / "dis_numara", {"train": sorted(ad[:k]), "val": sorted(ad[k:])}, raw / "images" / "enum",
             dis_et, [str(sinif_to_fdi(s)) for s in range(32)])

    # Tanı seti: resmi bölme; her bölmenin görüntüsü kendi raw klasöründe
    et = {}
    for coco in (hastalik, val):
        es = tani_eslemesi(coco)
        et.update(coco_etiketleri(coco, lambda a, es=es: es[a["category_id_3"]]))
    test_et, atlanan = test_etiketleri(raw / "test_label")
    et.update(test_et)
    val_adlar = sorted(p.name for p in (raw / "images" / "val").glob("*.png"))
    test_adlar = sorted(p.name for p in (raw / "images" / "test").glob("*.png") if p.name not in test_cikarilanlar)
    bolmeler = {"train": sorted(im["file_name"] for im in hastalik["images"]), "val": val_adlar, "test": test_adlar}
    kok = yolo / "tani"
    for bolme, kaynak in (("train", "disease"), ("val", "val"), ("test", "test")):
        _set_yaz(kok, {bolme: bolmeler[bolme]}, raw / "images" / kaynak, et, TANI_ADLARI)
    yaml = [f"path: {kok.resolve().as_posix()}", "train: images/train", "val: images/val", "test: images/test",
            "names:"] + [f"  {i}: '{n}'" for i, n in enumerate(TANI_ADLARI)]
    (kok / "tani.yaml").write_text("\n".join(yaml) + "\n", encoding="utf-8")

    bilgi = {
        "kaynak_json": ["train_quadrant_enumeration.json", "train_quadrant_enumeration_disease.json",
                        "validation_triple.json", "disease/label/*.json (test, LabelMe)"],
        "alan_adlari": {"kadran": "category_id_1 (0 tabanlı)", "dis": "category_id_2 (0 tabanlı)",
                        "tani": "category_id_3 -> categories_3 adı -> TANI_ADLARI"},
        "tarih": datetime.date.today().isoformat(),
        "goruntu_sayilari": {"dis_numara_train": k, "dis_numara_val": len(ad) - k,
                             **{f"tani_{b}": len(v) for b, v in bolmeler.items()},
                             "test_cikarilan_sizinti": len(test_cikarilanlar)},
        "atlanan_kutular": sum(atlanan.values()),
        "atlanan_neden": {"test setinde DENTEX karşılığı olmayan sınıflar": dict(atlanan)},
        "yanlis_yari_orani": yari_kontrolu(enum),
    }
    (yolo / "donusum_bilgisi.json").write_text(json.dumps(bilgi, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(bilgi, ensure_ascii=False, indent=2))
    return bilgi
