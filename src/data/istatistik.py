"""Veri istatistikleri (K1-D4, S3): YOLO etiketlerinden sınıf dağılımı ve görüntü boyutları.

Çıktı: results/veri/sinif_dagilimi.csv, results/veri/goruntu_boyutlari.csv
"""
import collections
import csv
from pathlib import Path

from src.common.fdi import sinif_to_fdi
from src.common.sabitler import TANI_ADLARI

SETLER = {"dis_numara": ("fdi", ("train", "val")), "tani": ("tani", ("train", "val", "test"))}


def sinif_dagilimi(yolo: Path) -> list[dict]:
    satirlar = []
    for set_ad, (tur, bolmeler) in SETLER.items():
        for bolme in bolmeler:
            kutu, goruntu = collections.Counter(), collections.Counter()
            for f in (yolo / set_ad / "labels" / bolme).glob("*.txt"):
                siniflar = [int(l.split()[0]) for l in f.read_text().splitlines() if l.strip()]
                kutu.update(siniflar)
                goruntu.update(set(siniflar))
            for s in sorted(kutu):
                ad = str(sinif_to_fdi(s)) if tur == "fdi" else TANI_ADLARI[s]
                satirlar.append({"set": set_ad, "bolme": bolme, "sinif_turu": tur, "sinif": ad,
                                 "kutu_sayisi": kutu[s], "goruntu_sayisi": goruntu[s]})
    return satirlar


def goruntu_boyutlari(yolo: Path) -> list[dict]:
    from PIL import Image  # yalnız başlık okunur, görüntü belleğe alınmaz
    satirlar = []
    for set_ad, (_, bolmeler) in SETLER.items():
        for bolme in bolmeler:
            for p in sorted((yolo / set_ad / "images" / bolme).glob("*.png")):
                with Image.open(p) as im:
                    satirlar.append({"set": f"{set_ad}/{bolme}", "goruntu": p.name,
                                     "genislik": im.width, "yukseklik": im.height})
    return satirlar


def _yaz(yol: Path, satirlar: list[dict]):
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
        w.writeheader()
        w.writerows(satirlar)


def istatistik(yolo: Path, cikti: Path):
    cikti.mkdir(parents=True, exist_ok=True)
    sd = sinif_dagilimi(yolo)
    _yaz(cikti / "sinif_dagilimi.csv", sd)
    _yaz(cikti / "goruntu_boyutlari.csv", goruntu_boyutlari(yolo))
    tani_train = {r["sinif"]: r["kutu_sayisi"] for r in sd if r["set"] == "tani" and r["bolme"] == "train"}
    print("[istatistik] tanı train kutu:", tani_train,
          f"| en büyük/en küçük = {max(tani_train.values()) / min(tani_train.values()):.1f}", flush=True)
