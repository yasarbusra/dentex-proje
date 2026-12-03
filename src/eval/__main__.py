"""Rapor klasörünü DENTEX ölçütleriyle değerlendirir (K6-C5).

    python -m src.eval --bolme val --raporlar <rapor klasörü> --gt /content/data/raw/validation_triple.json
"""
import argparse
import json
from pathlib import Path

from src.eval.dentex_eval import evaluate
from src.eval.donustur import raporlari_oku, tahmine_cevir


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser(prog="python -m src.eval", description=__doc__.splitlines()[0])
    ap.add_argument("--bolme", required=True, choices=["val"], help="test seti yalnız K6'nın nihai koşusunda (K6-F)")
    ap.add_argument("--raporlar", required=True, type=Path, help="S6 rapor JSON'larının klasörü")
    ap.add_argument("--gt", required=True, type=Path, help="validation_triple.json")
    ap.add_argument("--cikti", type=Path, help="sonuçların yazılacağı JSON")
    a = ap.parse_args(argv)

    gt = json.loads(a.gt.read_text(encoding="utf-8"))
    if not all(im["file_name"].startswith("val_") for im in gt["images"]):
        ap.error(f"{a.gt} doğrulama etiketi değil (görüntü adları val_ ile başlamalı)")
    raporlar = raporlari_oku(a.raporlar)
    tahminler = tahmine_cevir(raporlar, gt)
    sonuc = evaluate(gt, tahminler)
    eslesmeyen = sum(b["dis"] is None for r in raporlar for b in r["bulgular"])
    print(f"\n{len(raporlar)} rapor, {len(tahminler)} bulgu ({eslesmeyen} tanesinde diş yok)")
    for duzey, d in sonuc.items():
        print(f"{duzey:<12}" + "  ".join(f"{m} {d[m]:.4f}" for m in ("AP", "AP50", "AP75", "AR")))
    if a.cikti:
        a.cikti.write_text(json.dumps(sonuc, indent=2), encoding="utf-8")
    return sonuc


if __name__ == "__main__":
    main()
