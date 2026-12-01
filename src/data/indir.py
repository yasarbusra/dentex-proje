"""DENTEX'i Hugging Face'ten indirir (K1-A2).

Plan "snapshot_download ile Drive'a" diyordu. Ölçüm sonrası değişti:
- Zip'ler (~11 GB) Drive yerine Colab diskine iner (~52 MB/s, ~5 dk). Drive'dan binlerce küçük
  dosya okumak eğitimi yavaşlatıyor; her oturumda yeniden indirmek daha hızlı.
- Zip'ten yalnız etiketli görüntüler çıkarılır (1571 etiketsiz ve 693 kadran-yalnız görüntü atlanır).
- HfFileSystem ile zip'e uzaktan rastgele erişim denendi: 2-7 MB/s, bırakıldı.
Yeniden çalıştırmak güvenli: var olan dosyalar atlanır.

Çıktı (<veri> = /content/data ya da drive_kok()/"data"):
    <veri>/raw/images/{enum,disease,val,test}/*.png
    <veri>/raw/{train_quadrant_enumeration.json, train_quadrant_enumeration_disease.json, validation_triple.json}
    <veri>/raw/test_label/*.json      (LabelMe, görüntü başına)

    python -m src.data.indir --veri /content/data
"""
import argparse
import zipfile
from pathlib import Path

REPO = "ibrahimhamamci/DENTEX"

# alt küme -> (zip, zip içi görüntü öneki, etiket kaynağı)
ALT_KUMELER = {
    "enum": ("training_data.zip", "training_data/quadrant_enumeration/xrays/",
             "training_data/quadrant_enumeration/train_quadrant_enumeration.json"),
    "disease": ("training_data.zip", "training_data/quadrant-enumeration-disease/xrays/",
                "training_data/quadrant-enumeration-disease/train_quadrant_enumeration_disease.json"),
    "val": ("validation_data.zip", "validation_data/quadrant_enumeration_disease/xrays/", None),
    "test": ("test_data.zip", "disease/input/", "disease/label/"),
}


def _zip_ac(ad: str, onbellek: Path):
    from huggingface_hub import hf_hub_download
    return zipfile.ZipFile(hf_hub_download(REPO, "DENTEX/" + ad, repo_type="dataset", local_dir=onbellek))


def _atla(ad: str) -> bool:
    # val zip'inde val_0-checkpoint.png var: val_0.png ile MD5 aynı (Jupyter artığı) -> val = 50
    return "-checkpoint" in ad


def indir(veri: Path, onbellek: Path = Path("/content/hfzip")) -> Path:
    from huggingface_hub import hf_hub_download
    raw = veri / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    hf_hub_download(REPO, "DENTEX/validation_triple.json", repo_type="dataset", local_dir=onbellek)
    (raw / "validation_triple.json").write_bytes((onbellek / "DENTEX/validation_triple.json").read_bytes())
    zipler = {}
    for alt, (zad, onek, etiket) in ALT_KUMELER.items():
        zf = zipler.setdefault(zad, _zip_ac(zad, onbellek))
        hedef = raw / "images" / alt
        hedef.mkdir(parents=True, exist_ok=True)
        uyeler = [i for i in zf.infolist() if i.filename.startswith(onek) and not i.is_dir() and not _atla(i.filename)]
        if etiket and etiket.endswith(".json"):
            (raw / Path(etiket).name).write_bytes(zf.read(etiket))
        elif etiket:
            (raw / "test_label").mkdir(exist_ok=True)
            for i in zf.infolist():
                if i.filename.startswith(etiket) and i.filename.endswith(".json"):
                    (raw / "test_label" / Path(i.filename).name).write_bytes(zf.read(i))
        yapilacak = [i for i in sorted(uyeler, key=lambda i: i.header_offset)
                     if not (hedef / Path(i.filename).name).exists()]
        print(f"[indir] {alt}: {len(uyeler)} görüntü, {len(yapilacak)} indirilecek", flush=True)
        for n, i in enumerate(yapilacak, 1):
            gecici = hedef / (Path(i.filename).name + ".part")
            gecici.write_bytes(zf.read(i))
            gecici.rename(hedef / Path(i.filename).name)
            if n % 100 == 0:
                print(f"[indir] {alt}: {n}/{len(yapilacak)}", flush=True)
    return raw


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--veri", type=Path, required=True)
    indir(ap.parse_args().veri)
