"""Deney kaydı (S11): herkes yalnız results/deneyler/<kim>.csv dosyasına yazar; K6 birleştirir."""
import csv
import datetime
import pathlib

SUTUNLAR = ["deney_id", "tarih", "kim", "ayar_dosyasi", "imgsz", "augmentasyonlar", "seed",
            "dogrulama_skoru", "metrik_adi", "agirlik_drive_yolu", "notlar"]
KOK = pathlib.Path(__file__).resolve().parents[2] / "results"


def kaydet(kim: str, kok: pathlib.Path = KOK, **alanlar) -> pathlib.Path:
    """kim: 'K1'..'K6'. Bilinmeyen alan adı hata verir (sütunlar sabit)."""
    fazla = set(alanlar) - set(SUTUNLAR)
    if fazla:
        raise ValueError(f"bilinmeyen sütun: {sorted(fazla)}")
    satir = {"tarih": datetime.date.today().isoformat(), "kim": kim, **alanlar}
    yol = kok / "deneyler" / f"{kim}.csv"
    yol.parent.mkdir(parents=True, exist_ok=True)
    yeni = not yol.exists() or yol.stat().st_size == 0
    with open(yol, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SUTUNLAR)
        if yeni:
            w.writeheader()
        w.writerow(satir)
    return yol


def birlestir(kok: pathlib.Path = KOK) -> pathlib.Path:
    """results/deneyler/K*.csv -> results/deneyler.csv"""
    cikti = kok / "deneyler.csv"
    with open(cikti, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SUTUNLAR)
        w.writeheader()
        for p in sorted((kok / "deneyler").glob("K*.csv")):
            with open(p, encoding="utf-8") as g:
                w.writerows(csv.DictReader(g))
    return cikti
