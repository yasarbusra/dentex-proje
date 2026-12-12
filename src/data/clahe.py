"""K1-E1 & K1-E2: Tanı veri setine CLAHE uygular ve 4 önce/sonra görseli üretir."""
import argparse
import random
import shutil
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import yaml


def clahe_uygula(goruntu_bgr, clip_limit: float = 2.0, tile_grid_size=(8, 8)):
    lab = cv2.cvtColor(goruntu_bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=float(clip_limit), tileGridSize=tuple(tile_grid_size))
    l_yeni = clahe.apply(l)
    return cv2.cvtColor(cv2.merge((l_yeni, a, b)), cv2.COLOR_LAB2BGR)


def veri_seti_olustur(kaynak: Path, hedef: Path, ayar_yaml: Path, ornek_klasor: Path | None = None):
    ayar = yaml.safe_load(ayar_yaml.read_text(encoding="utf-8"))
    clip_limit = ayar.get("clipLimit", 2.0)
    tile_grid = tuple(ayar.get("tileGridSize", [8, 8]))
    seed = ayar.get("seed", 42)

    for bolme in ("train", "val", "test"):
        k_img = kaynak / "images" / bolme
        k_lbl = kaynak / "labels" / bolme
        h_img = hedef / "images" / bolme
        h_lbl = hedef / "labels" / bolme
        h_img.mkdir(parents=True, exist_ok=True)
        h_lbl.mkdir(parents=True, exist_ok=True)

        for lbl in k_lbl.glob("*.txt"):
            shutil.copy2(lbl, h_lbl / lbl.name)

        imgs = sorted(k_img.glob("*.png"))
        for p in imgs:
            img = cv2.imread(str(p), cv2.IMREAD_COLOR)
            out = clahe_uygula(img, clip_limit, tile_grid)
            cv2.imwrite(str(h_img / p.name), out)
        print(f"[clahe] {bolme}: {len(imgs)} görüntü işlendi", flush=True)

    # tani_clahe.yaml
    kaynak_yaml = yaml.safe_load((kaynak / "tani.yaml").read_text(encoding="utf-8"))
    kaynak_yaml["path"] = hedef.resolve().as_posix()
    (hedef / "tani_clahe.yaml").write_text(
        yaml.safe_dump(kaynak_yaml, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )

    # 4 adet val önce/sonra görseli
    if ornek_klasor is not None:
        ornek_klasor.mkdir(parents=True, exist_ok=True)
        val_imgs = sorted((kaynak / "images" / "val").glob("*.png"))
        secilenler = random.Random(seed).sample(val_imgs, min(4, len(val_imgs)))
        for idx, p in enumerate(secilenler, 1):
            once = cv2.cvtColor(cv2.imread(str(p), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
            sonra = cv2.cvtColor(cv2.imread(str(hedef / "images" / "val" / p.name), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
            fig, axes = plt.subplots(1, 2, figsize=(14, 4), dpi=120)
            axes[0].imshow(once); axes[0].set_title(f"Orijinal ({p.name})"); axes[0].axis("off")
            axes[1].imshow(sonra); axes[1].set_title(f"CLAHE (clip={clip_limit}, grid={tile_grid})"); axes[1].axis("off")
            plt.tight_layout()
            plt.savefig(ornek_klasor / f"clahe_ornek_{idx}_{p.stem}.png", bbox_inches="tight")
            plt.close(fig)
        print(f"[clahe] {len(secilenler)} karşılaştırma görseli yazıldı: {ornek_klasor}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kaynak", type=Path, default=Path("/content/data/yolo/tani"))
    ap.add_argument("--hedef", type=Path, default=Path("/content/data/yolo/tani_clahe"))
    ap.add_argument("--ayar", type=Path, default=Path("configs/clahe.yaml"))
    ap.add_argument("--ornekler", type=Path, default=Path("results/veri/clahe_ornekler"))
    a = ap.parse_args()
    veri_seti_olustur(a.kaynak, a.hedef, a.ayar, a.ornekler)
