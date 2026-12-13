"""Tanı bulucu sınıf başına sonuçlar ve karışıklık matrisi (K3-C1, K3-C2). YALNIZ val (plan §3: eşik/ayar seçimi val'de).

    python -m src.report.sinif_analizi --goruntuler <raw/images/val> --gt <validation_triple.json> \
        --agirlik <tani_bulucu_final.pt> --cikti results/tani_bulucu

Çıktılar: sinif_sonuclari.csv (sinif, ap50, ap50_95, kesinlik, duyarlilik) · karisiklik_matrisi.csv (satır = gerçek,
sütun = tahmin, son satır/sütun "arka plan", sayı; conf_rapor'da) · karisiklik_matrisi.png (Ultralytics, normalize).
Val seti K1'in dönüştürücüsüyle kurulur (src.data.donustur; yalnız çağrılır): Colab'daki tani/val ile aynı etiketler.
"""
import argparse
import csv
import json
import shutil
import tempfile
from pathlib import Path

import yaml

from src.common.sabitler import TANI_ADLARI
from src.data.donustur import _set_yaz, coco_etiketleri, tani_eslemesi

ARKA_PLAN = "arka plan"


def val_seti_kur(goruntuler: Path, gt: dict, hedef: Path) -> Path:
    """validation_triple.json -> hedef/{images,labels}/val + hedef/<ad>.yaml (yalnız val bölmesi)."""
    es = tani_eslemesi(gt)
    et = coco_etiketleri(gt, lambda a: es[a["category_id_3"]])
    # Ultralytics yaml'da train anahtarı ister; boş bölme, val() onu okumaz
    _set_yaz(hedef, {"train": [], "val": sorted(et)}, goruntuler, et, TANI_ADLARI)
    return hedef / f"{hedef.name}.yaml"


def karisiklik_satirlari(matris, adlar=TANI_ADLARI) -> list[dict]:
    """Ultralytics matrisi [tahmin, gerçek] (son indeks arka plan) -> satır = gerçek, sütun = tahmin."""
    etiket = [*adlar, ARKA_PLAN]
    return [{"gercek": etiket[g], **{etiket[t]: int(matris[t][g]) for t in range(len(etiket))}}
            for g in range(len(etiket))]


def _csv(yol: Path, satirlar: list[dict]):
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
        w.writeheader()
        w.writerows(satirlar)


def sinif_analizi(goruntuler: Path, gt: dict, agirlik: str, cikti: Path, conf_rapor: float,
                  imgsz: int = 1024) -> list[dict]:
    """AP/kesinlik/duyarlılık conf_ap=0.001 ile; karışıklık matrisi conf_rapor ile (raporda görünen bulgular).
    0.001'de matrisin arka plan satırı binlerce düşük güvenli kutuyla dolar, okunamaz."""
    from ultralytics import YOLO
    cikti.mkdir(parents=True, exist_ok=True)
    model = YOLO(agirlik)
    with tempfile.TemporaryDirectory() as gecici:
        veri_yaml = val_seti_kur(goruntuler, gt, Path(gecici) / "tani_val")
        ortak = dict(data=str(veri_yaml), split="val", imgsz=imgsz, project=gecici, exist_ok=True, verbose=False)
        m = model.val(conf=0.001, plots=False, name="ap", **ortak)
        k = model.val(conf=conf_rapor, plots=True, name="karisiklik", **ortak)
        shutil.copyfile(Path(gecici) / "karisiklik" / "confusion_matrix_normalized.png",
                        cikti / "karisiklik_matrisi.png")
    satirlar = [{"sinif": m.names[int(c)], "ap50": round(float(m.box.ap50[j]), 4),
                 "ap50_95": round(float(m.box.ap[j]), 4), "kesinlik": round(float(m.box.p[j]), 4),
                 "duyarlilik": round(float(m.box.r[j]), 4)} for j, c in enumerate(m.box.ap_class_index)]
    _csv(cikti / "sinif_sonuclari.csv", satirlar)
    _csv(cikti / "karisiklik_matrisi.csv", karisiklik_satirlari(k.confusion_matrix.matrix))
    print(f"[yazıldı] {cikti} | mAP50 {m.box.map50:.4f} mAP50-95 {m.box.map:.4f} | karışıklık conf {conf_rapor}")
    return satirlar


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m src.report.sinif_analizi")
    ap.add_argument("--goruntuler", required=True, type=Path, help="raw/images/val")
    ap.add_argument("--gt", required=True, type=Path, help="validation_triple.json")
    ap.add_argument("--agirlik", required=True)
    ap.add_argument("--cikti", required=True, type=Path)
    ap.add_argument("--esik-tani", default="configs/esik_tani.yaml", help="conf_rapor ve imgsz buradan")
    a = ap.parse_args(argv)
    et = yaml.safe_load(Path(a.esik_tani).read_text(encoding="utf-8"))
    sinif_analizi(a.goruntuler, json.loads(a.gt.read_text(encoding="utf-8")), a.agirlik, a.cikti,
                  et["conf_rapor"], et.get("imgsz", 1024))


if __name__ == "__main__":
    main()
