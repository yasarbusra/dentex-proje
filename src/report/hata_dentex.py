"""DENTEX hata analizi (K3-E1) ve hata örneği görselleri (K3-E3). Ayar DEĞİŞTİRMEZ, yalnız okur.

    python -m src.report.hata_dentex --raporlar <S6 klasörü> --gt <validation_triple.json | test_label klasörü> \
        --goruntuler <röntgen klasörü> --cikti results/dentex_hata [--ornek 5]

Girdi: K6-F2'nin (ya da `src.pipeline`'ın) yazdığı S6 raporları. Bulgular rapor eşiğiyle süzülür (`--esik-tani`'deki
conf_rapor): AP için conf 0,001 ile yazılmış raporlar verilse de hata türleri raporda görünen bulgular üzerinden sayılır.
Gerçek etiket iki biçimde okunur: val = validation_triple.json (COCO), test = LabelMe klasörü ("<kod>-<ad>-<FDI>";
yalnız DENTEX karşılığı olan 3 tanı, K1'in TEST_TANI eşlemesi). Yalnız raporu olan görüntüler değerlendirilir
(sızıntı nedeniyle çıkarılan test görüntüleri böylece dışarıda kalır).

Çıktı: hata_turleri_<bolme>.csv · ornekler_<bolme>/<tür>_<n>_<görüntü>.jpg (kırpılmış; yeşil = gerçek, kırmızı = tahmin).
Eşleşme ve tür kuralları val_analiz ile aynıdır (`eslestir`, IoU ≥ 0,5, sınıftan bağımsız).
"""
import argparse
import csv
import json
import re
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

from src.data.donustur import TEST_TANI, poligon_kutu
from src.report.val_analiz import eslestir, gt_oku

TURLER = ("dogru", "dogru_dis_yanlis_tani", "dogru_tani_yanlis_numara", "ikisi_yanlis", "yanlis_alarm", "kacirilan")
GERCEK, TAHMIN = (39, 174, 96), (220, 40, 40)


def gt_test_oku(klasor: Path) -> dict:
    """LabelMe test etiketleri -> gt_oku ile aynı yapı. DENTEX karşılığı olmayan sınıflar atlanır."""
    cikti = {}
    for f in sorted(Path(klasor).glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        kutular = []
        for s in d["shapes"]:
            m = re.fullmatch(r"(\d+)-(.+)-(\d\d)", s["label"])
            if m and m.group(2) in TEST_TANI:
                x, y, w, h = poligon_kutu(s["points"])
                kutular.append({"tani": TEST_TANI[m.group(2)], "fdi": int(m.group(3)), "kutu": [x, y, x + w, y + h]})
        cikti[Path(d["imagePath"]).stem] = {"genislik": d["imageWidth"], "yukseklik": d["imageHeight"], "kutular": kutular}
    return cikti


def hata_ayir(bulgular: list[dict], gercekler: list[dict]) -> list[dict]:
    """Her bulgu ve her kaçırılan gerçek için {"tur", "bulgu", "gercek"} (val_analiz.hata_turleri'nin kayıt hali)."""
    e, fazla, kacan = eslestir(bulgular, gercekler, sinif_onemli=False)
    kayit = [{"tur": "yanlis_alarm", "bulgu": bulgular[i], "gercek": None} for i in fazla]
    kayit += [{"tur": "kacirilan", "bulgu": None, "gercek": gercekler[j]} for j in kacan]
    for i, j in e:
        tani_ok = bulgular[i]["tani"] == gercekler[j]["tani"]
        dis_ok = bulgular[i]["dis"] == gercekler[j]["fdi"]
        tur = {(True, True): "dogru", (False, True): "dogru_dis_yanlis_tani",
               (True, False): "dogru_tani_yanlis_numara", (False, False): "ikisi_yanlis"}[(tani_ok, dis_ok)]
        kayit.append({"tur": tur, "bulgu": bulgular[i], "gercek": gercekler[j]})
    return kayit


def _etiket(k: dict | None, fdi_anahtari: str) -> str:
    return "" if k is None else f'{k.get(fdi_anahtari) or "?"} · {k["tani"]}' + (
        f' · {k["guven"]:.2f}' if "guven" in k else "")


def ornek_ciz(goruntu: Path, kayit: dict, hedef: Path, pay: int = 150):
    """Gerçek (yeşil) ve tahmin (kırmızı) kutusunu çizip ikisini kapsayan bölgeyi kırpar."""
    im = Image.open(goruntu).convert("RGB")
    # Kutular çoğu zaman üst üste biner: tahmin etiketi kutunun üstüne, gerçek etiketi altına
    kutular = [(k["kutu"], renk, _etiket(k, a), ust) for k, renk, a, ust in
               ((kayit["gercek"], GERCEK, "fdi", False), (kayit["bulgu"], TAHMIN, "dis", True)) if k is not None]
    from matplotlib import font_manager  # rapor.py ile aynı yazı tipi: Türkçe harfler
    font = ImageFont.truetype(font_manager.findfont("DejaVu Sans"), max(16, im.height // 60))
    ciz = ImageDraw.Draw(im)
    for (x1, y1, x2, y2), renk, yazi, ust in kutular:
        ciz.rectangle([x1, y1, x2, y2], outline=renk, width=max(3, im.height // 400))
        ciz.text((x1, max(0, y1 - font.size - 6) if ust else y2 + 4), yazi, fill=renk, font=font)
    x1 = min(k[0][0] for k in kutular) - pay
    y1 = min(k[0][1] for k in kutular) - pay - font.size
    x2 = max(k[0][2] for k in kutular) + pay
    y2 = max(k[0][3] for k in kutular) + pay + font.size
    im.crop((max(0, int(x1)), max(0, int(y1)), min(im.width, int(x2)), min(im.height, int(y2)))).save(hedef, quality=90)


def hata_analizi(rapor_klasoru: Path, gt: dict, goruntu_klasoru: Path, cikti: Path, bolme: str,
                 conf_rapor: float, ornek: int = 5) -> dict:
    say = dict.fromkeys(TURLER, 0)
    tum = []
    for f in sorted(Path(rapor_klasoru).glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        ad = Path(r["goruntu"]).stem
        if ad not in gt:
            raise KeyError(f"{f.name}: gerçek etiketi yok ({ad})")
        bulgular = [b for b in r["bulgular"] if b["guven"] >= conf_rapor]
        for k in hata_ayir(bulgular, gt[ad]["kutular"]):
            say[k["tur"]] += 1
            tum.append({**k, "goruntu": r["goruntu"]})
    cikti.mkdir(parents=True, exist_ok=True)
    with open(cikti / f"hata_turleri_{bolme}.csv", "w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=["bolme", *TURLER])
        w.writeheader()
        w.writerow({"bolme": bolme, **say})
    if ornek:
        klasor = cikti / f"ornekler_{bolme}"
        klasor.mkdir(exist_ok=True)
        for tur in TURLER[1:]:  # doğrular örneklenmez
            # Güveni en yüksek hatalar en öğretici olanlar; kaçırılanlar kutu büyüklüğüne göre (büyük ama kaçmış)
            aday = [k for k in tum if k["tur"] == tur]
            aday.sort(key=lambda k: -(k["bulgu"]["guven"] if k["bulgu"] else
                                      (k["gercek"]["kutu"][2] - k["gercek"]["kutu"][0]) *
                                      (k["gercek"]["kutu"][3] - k["gercek"]["kutu"][1])))
            for n, k in enumerate(aday[:ornek], 1):
                ornek_ciz(Path(goruntu_klasoru) / k["goruntu"], k, klasor / f"{tur}_{n}_{Path(k['goruntu']).stem}.jpg")
    print(f"[yazıldı] {cikti} | {bolme}: {say}")
    return say


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m src.report.hata_dentex")
    ap.add_argument("--raporlar", required=True, type=Path, help="S6 JSON klasörü")
    ap.add_argument("--gt", required=True, type=Path, help="validation_triple.json (val) ya da test_label/ (test)")
    ap.add_argument("--goruntuler", required=True, type=Path)
    ap.add_argument("--cikti", required=True, type=Path)
    ap.add_argument("--ornek", type=int, default=5, help="tür başına örnek görsel (0 = yok)")
    ap.add_argument("--esik-tani", default="configs/esik_tani.yaml")
    a = ap.parse_args(argv)
    if a.gt.is_dir():
        gt, bolme = gt_test_oku(a.gt), "test"
    else:
        gt, bolme = gt_oku(json.loads(a.gt.read_text(encoding="utf-8"))), "val"
    conf = yaml.safe_load(Path(a.esik_tani).read_text(encoding="utf-8"))["conf_rapor"]
    hata_analizi(a.raporlar, gt, a.goruntuler, a.cikti, bolme, conf, a.ornek)


if __name__ == "__main__":
    main()
