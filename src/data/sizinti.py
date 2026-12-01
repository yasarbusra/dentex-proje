"""Sızıntı (çakışma) kontrolü (K1-D1/D2, S2).

Test ve doğrulama görüntülerini eğitim setleriyle karşılaştırır:
- MD5: içerik birebir aynı. Test setinde bulunan kopya testten ÇIKARILIR.
- pHash (algısal hash): yeniden kaydedilmiş/boyutlanmış kopyaları yakalar. Mesafe <= ESIK olan ve
  MD5 ile yakalanmamış çiftler "korundu" olarak raporlanır, gözle doğrulanmalı (K1-D2).
Dosya adına bakılmaz: aynı röntgen farklı adla durabilir.

Hafta 1 bulgusu (11-30): 250 testin 86'sı enum eğitim setiyle MD5 aynı (%34), 1'i tanı setiyle;
val'in 18/50'si enum'da (tanı bulucu enum'u görmediği için val korunur; uçtan uca değerlendirmede dikkat).

Çıktı: results/veri/cakisma_raporu.csv, results/veri/test_cikarilanlar.txt
"""
import csv
import hashlib
from pathlib import Path

ESIK = 5
EGITIM = ("enum", "disease")
TUTULAN = ("val", "test")


def md5_tablosu(klasor: Path) -> dict:
    return {p.name: hashlib.md5(p.read_bytes()).hexdigest() for p in sorted(klasor.glob("*.png"))}


def phash_tablosu(klasor: Path) -> dict:
    import imagehash
    from PIL import Image
    return {p.name: imagehash.phash(Image.open(p)) for p in sorted(klasor.glob("*.png"))}


def ciftler(md5: dict, phash: dict | None = None, esik: int = ESIK) -> list[dict]:
    """md5/phash: {set: {ad: değer}}. TUTULAN setlerin her görüntüsünü EGITIM setleriyle karşılaştırır."""
    satirlar = []
    for a in TUTULAN:
        for b in EGITIM:
            ters = {}
            for ad, m in md5[b].items():
                ters.setdefault(m, []).append(ad)
            for ad, m in md5[a].items():
                for diger in ters.get(m, []):
                    satirlar.append({"goruntu_a": ad, "set_a": a, "goruntu_b": diger, "set_b": b, "yontem": "md5",
                                     "mesafe": 0, "karar": "cikarildi" if a == "test" else "korundu"})
            if phash is None:
                continue
            md5_eslesen = {(r["goruntu_a"], r["goruntu_b"]) for r in satirlar if r["set_a"] == a and r["set_b"] == b}
            for ad, h in phash[a].items():
                for diger, h2 in phash[b].items():
                    d = h - h2
                    if d <= esik and (ad, diger) not in md5_eslesen:
                        satirlar.append({"goruntu_a": ad, "set_a": a, "goruntu_b": diger, "set_b": b,
                                         "yontem": "phash", "mesafe": d, "karar": "korundu"})
    return satirlar


def sizinti_raporu(gorseller: Path, cikti: Path, phash: bool = True) -> set:
    """gorseller = <veri>/raw/images. Testten çıkarılacak dosya adlarını döndürür."""
    setler = EGITIM + TUTULAN
    md5 = {s: md5_tablosu(gorseller / s) for s in setler}
    ph = {s: phash_tablosu(gorseller / s) for s in setler} if phash else None
    satirlar = ciftler(md5, ph)
    cikti.mkdir(parents=True, exist_ok=True)
    with open(cikti / "cakisma_raporu.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["goruntu_a", "set_a", "goruntu_b", "set_b", "yontem", "mesafe", "karar"])
        w.writeheader()
        w.writerows(satirlar)
    cikan = sorted({r["goruntu_a"] for r in satirlar if r["karar"] == "cikarildi"})
    (cikti / "test_cikarilanlar.txt").write_text("\n".join(cikan) + "\n" if cikan else "yok\n", encoding="utf-8")
    ozet = {}
    for r in satirlar:
        k = f'{r["set_a"]}~{r["set_b"]} ({r["yontem"]})'
        ozet[k] = ozet.get(k, 0) + 1
    print("[sizinti]", ozet, "| testten çıkan:", len(cikan), flush=True)
    return set(cikan)
