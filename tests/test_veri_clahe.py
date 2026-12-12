from pathlib import Path
import cv2
import numpy as np
import yaml
from src.data.clahe import clahe_uygula, veri_seti_olustur


def test_clahe_uygula_boyut_ve_tip():
    img = np.random.randint(0, 255, (64, 96, 3), dtype=np.uint8)
    out = clahe_uygula(img, clip_limit=2.0, tile_grid_size=(8, 8))
    assert out.shape == img.shape
    assert out.dtype == np.uint8


def test_veri_seti_olustur_png_ve_etiket(tmp_path: Path):
    kaynak = tmp_path / "tani"
    hedef = tmp_path / "tani_clahe"
    for b in ("train", "val", "test"):
        (kaynak / "images" / b).mkdir(parents=True)
        (kaynak / "labels" / b).mkdir(parents=True)
        cv2.imwrite(str(kaynak / "images" / b / "ornek.png"), np.full((32, 32, 3), 120, dtype=np.uint8))
        (kaynak / "labels" / b / "ornek.txt").write_text("0 0.5 0.5 0.2 0.2\n", encoding="utf-8")
    (kaynak / "tani.yaml").write_text("path: x\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n  0: curuk\n", encoding="utf-8")
    ayar = tmp_path / "clahe.yaml"
    ayar.write_text("clipLimit: 2.0\ntileGridSize: [8, 8]\nseed: 42\n", encoding="utf-8")

    veri_seti_olustur(kaynak, hedef, ayar, ornek_klasor=None)

    assert (hedef / "images" / "val" / "ornek.png").exists()
    assert (hedef / "labels" / "val" / "ornek.txt").read_text(encoding="utf-8") == "0 0.5 0.5 0.2 0.2\n"
    y = yaml.safe_load((hedef / "tani_clahe.yaml").read_text(encoding="utf-8"))
    assert y["path"] == hedef.resolve().as_posix()
