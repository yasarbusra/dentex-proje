"""Deney kaydı (S11): herkes yalnız results/deneyler/<kim>.csv dosyasına yazar; K6 birleştirir."""
import csv
import datetime
import pathlib

SUTUNLAR = ["deney_id", "tarih", "kim", "ayar_dosyasi", "imgsz", "augmentasyonlar", "seed",
            "dogrulama_skoru", "metrik_adi", "agirlik_drive_yolu", "notlar"]
KISILER = tuple(f"K{i}" for i in range(1, 7))
KOK = pathlib.Path(__file__).resolve().parents[2] / "results"


def _oku(yol: pathlib.Path) -> list[dict]:
    """Kayıt dosyasını okur; başlık ya da alan sayısı S11'e uymuyorsa ValueError."""
    with open(yol, newline="", encoding="utf-8-sig") as f:  # -sig: Excel'in eklediği BOM
        okuyucu = csv.DictReader(f)
        if okuyucu.fieldnames != SUTUNLAR:
            raise ValueError(f"{yol}: başlık S11 sütunlarıyla aynı değil: {okuyucu.fieldnames}")
        satirlar = []
        for satir in okuyucu:
            if None in satir or None in satir.values():
                raise ValueError(f"{yol}, satır {okuyucu.line_num}: alan sayısı {len(SUTUNLAR)} değil")
            satirlar.append(satir)
    return satirlar


def kaydet(kim: str, kok: pathlib.Path = KOK, **alanlar) -> pathlib.Path:
    """kim: 'K1'..'K6'. Bilinmeyen alan adı hata verir (sütunlar sabit)."""
    kim = str(kim).strip().upper()
    if kim not in KISILER:
        raise ValueError(f"geçersiz kişi: {kim!r} (K1..K6 olmalı)")
    fazla = set(alanlar) - set(SUTUNLAR)
    if fazla:
        raise ValueError(f"bilinmeyen sütun: {sorted(fazla)}")
    satir = {"tarih": datetime.date.today().isoformat(), "kim": kim, **alanlar}
    yol = kok / "deneyler" / f"{kim}.csv"
    yol.parent.mkdir(parents=True, exist_ok=True)
    yeni = not yol.exists() or yol.stat().st_size == 0
    if not yeni:
        _oku(yol)  # bozuk ya da farklı sütunlu dosyaya ekleme yapma
    satir_sonu_eksik = not yeni and not yol.read_bytes().endswith(b"\n")
    with open(yol, "a", newline="", encoding="utf-8") as f:
        if satir_sonu_eksik:
            f.write("\n")  # yoksa yeni kayıt son satıra yapışır
        w = csv.DictWriter(f, fieldnames=SUTUNLAR, lineterminator="\n")
        if yeni:
            w.writeheader()
        w.writerow(satir)
    return yol


def birlestir(kok: pathlib.Path = KOK) -> pathlib.Path:
    """results/deneyler/K*.csv -> results/deneyler.csv"""
    # önce hepsini oku: bir dosya bozuksa eldeki deneyler.csv yarım yazılmasın
    satirlar = [s for p in sorted((kok / "deneyler").glob("K*.csv")) if p.stat().st_size for s in _oku(p)]
    cikti = kok / "deneyler.csv"
    with open(cikti, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SUTUNLAR, lineterminator="\n")
        w.writeheader()
        w.writerows(satirlar)
    return cikti
