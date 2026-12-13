"""Rapor klasörünü DENTEX ölçütleriyle değerlendirir (K6-C5).

    python -m src.eval --bolme val --raporlar <rapor klasörü> --gt /content/data/raw/validation_triple.json

`--bolme test` yalnız nihai koşuda (K6-F) kullanılır; `--gt` test_label klasörüdür.
"""
import argparse
import csv
import json
from pathlib import Path

import yaml

from src.eval.dentex_eval import evaluate
from src.eval.donustur import raporlari_oku, tahmine_cevir
from src.eval.duyarlilik import sinif_duyarliligi
from src.eval.test_etiket import CIKARILANLAR, haric_listesi, test_gt

SUTUNLAR = ("bolme", "kosu", "duzey", "olcut", "deger", "dogru", "toplam", "goruntu_sayisi")
DUYARLILIK = {"Duyarlilik": "iou", "DuyarlilikDegiyor": "degiyor"}  # CSV/JSON düzeyi -> ölçüt


def csv_ekle(yol: Path, bolme: str, kosu: str, sonuc: dict, goruntu_sayisi: int):
    """Sonuçları uzun biçimde ekler. Aynı (bolme, kosu) ikinci kez yazılamaz."""
    eski = []
    if yol.exists():
        with open(yol, newline="", encoding="utf-8") as f:
            eski = list(csv.DictReader(f))
    if any((s["bolme"], s["kosu"]) == (bolme, kosu) for s in eski):
        raise ValueError(f"{yol}: '{bolme} / {kosu}' satırları zaten var")
    ortak = {"bolme": bolme, "kosu": kosu, "goruntu_sayisi": goruntu_sayisi}
    satirlar = [{**ortak, "duzey": duzey, "olcut": olcut, "deger": round(float(deger), 4)}
                for duzey, d in sonuc.items() if duzey not in DUYARLILIK for olcut, deger in d.items()]
    satirlar += [{**ortak, "duzey": duzey, "olcut": tani, "dogru": d["dogru"], "toplam": d["toplam"],
                  "deger": "" if d["duyarlilik"] is None else round(d["duyarlilik"], 4)}
                 for duzey in DUYARLILIK for tani, d in sonuc[duzey].items()]
    yol.parent.mkdir(parents=True, exist_ok=True)
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SUTUNLAR)
        w.writeheader()
        w.writerows(eski + satirlar)


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(prog="python -m src.eval", description=__doc__.splitlines()[0])
    ap.add_argument("--bolme", required=True, choices=["val", "test"], help="test yalnız K6'nın nihai koşusunda (K6-F)")
    ap.add_argument("--raporlar", required=True, type=Path, help="S6 rapor JSON'larının klasörü")
    ap.add_argument("--gt", required=True, type=Path, help="val: validation_triple.json · test: test_label klasörü")
    ap.add_argument("--cikarilanlar", default=CIKARILANLAR, help="test: sızıntı nedeniyle çıkarılan görüntüler")
    ap.add_argument("--esik-tani", default="configs/esik_tani.yaml", help="duyarlılık için conf_rapor")
    ap.add_argument("--csv", type=Path, help="sonuçların ekleneceği CSV")
    ap.add_argument("--kosu", help="CSV'deki koşu adı, ör. son_islemli")
    ap.add_argument("--cikti", type=Path, help="sonuçların yazılacağı JSON")
    a = ap.parse_args(argv)

    if a.csv and not a.kosu:
        ap.error("--csv ile --kosu da verilmeli")
    if a.bolme == "test":
        if not a.gt.is_dir():
            ap.error(f"test etiketi bir klasör olmalı: {a.gt}")
        gt = test_gt(a.gt, haric_listesi(a.cikarilanlar))
    else:
        gt = json.loads(a.gt.read_text(encoding="utf-8"))
    if not all(im["file_name"].startswith(f"{a.bolme}_") for im in gt["images"]):
        ap.error(f"{a.gt} {a.bolme} etiketi değil (görüntü adları {a.bolme}_ ile başlamalı)")
    raporlar = raporlari_oku(a.raporlar)
    tahminler = tahmine_cevir(raporlar, gt)
    sonuc = evaluate(gt, tahminler)
    eslesmeyen = sum(b["dis"] is None for r in raporlar for b in r["bulgular"])
    print(f"\n{len(raporlar)} rapor, {len(tahminler)} bulgu ({eslesmeyen} tanesinde diş yok)")
    for duzey, d in sonuc.items():
        print(f"{duzey:<12}" + "  ".join(f"{m} {d[m]:.4f}" for m in ("AP", "AP50", "AP75", "AR")))
    conf_rapor = yaml.safe_load(Path(a.esik_tani).read_text(encoding="utf-8"))["conf_rapor"]
    for duzey, olcut in DUYARLILIK.items():
        sonuc[duzey] = sinif_duyarliligi(raporlar, gt, conf_rapor, olcut)
        kural = "IoU >= 0.5" if olcut == "iou" else "değiyor"
        print(f"duyarlılık (conf >= {conf_rapor}, {kural}):")
        for tani, d in sonuc[duzey].items():
            oran = "-" if d["duyarlilik"] is None else f"{d['duyarlilik']:.4f}"
            print(f"  {tani:<20}{oran}  ({d['dogru']}/{d['toplam']})")
    if a.csv:
        csv_ekle(a.csv, a.bolme, a.kosu, sonuc, len(gt["images"]))
    if a.cikti:
        a.cikti.write_text(json.dumps(sonuc, indent=2), encoding="utf-8")
    return sonuc


if __name__ == "__main__":
    main()
