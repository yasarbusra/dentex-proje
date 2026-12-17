"""DENTEX testi ile Tufts dış testinin periapikal lezyon duyarlılığı karşılaştırması (K4-E3).

Ölçüt DENTEX test sonucu görülmeden sabitlendi (docs/BULGULAR.md 2026-12-13, K4 -> K6):
    ana      iki veri setinde de "değiyor" kuralı (aynı tanı, güven >= conf_rapor, en az bir piksel kesişme)
    ikincil  DENTEX'te IoU >= 0,5, Tufts'ta katı ölçüt; kurallar farklı olduğu için fark HESAPLANMAZ (boş)

fark = DENTEX - Tufts (pozitif: Tufts'ta düşüş). Oranların aralığı %95 Wilson, farkınki %95 Newcombe (Wilson tabanlı).
Aralıklar lezyonları bağımsız sayar. Çalıştırma: python -m src.tufts.dusus
"""
import csv
import math
from pathlib import Path

from src.tufts.eslestir import csv_yaz

TANI = "periapikal lezyon"
Z = 1.959963984540054
SUTUNLAR = ["karsilastirma", "dentex_tani",
            "dentex_olcut", "dentex_yakalanan", "dentex_lezyon", "dentex_duyarlilik", "dentex_ga_alt", "dentex_ga_ust",
            "tufts_olcut", "tufts_yakalanan", "tufts_lezyon", "tufts_duyarlilik", "tufts_ga_alt", "tufts_ga_ust",
            "fark", "fark_ga_alt", "fark_ga_ust"]


def wilson(k: int, n: int) -> tuple[float, float]:
    if not 0 <= k <= n or n == 0:
        raise ValueError(f"geçersiz oran: {k}/{n}")
    p, payda = k / n, 1 + Z * Z / n
    orta = (p + Z * Z / (2 * n)) / payda
    yari = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / payda
    return max(0.0, orta - yari), min(1.0, orta + yari)


def fark_araligi(k1: int, n1: int, k2: int, n2: int) -> tuple[float, float, float]:
    """(p1 - p2, alt, üst): bağımsız iki oranın farkı için Newcombe aralığı."""
    p1, p2 = k1 / n1, k2 / n2
    (a1, u1), (a2, u2) = wilson(k1, n1), wilson(k2, n2)
    d = p1 - p2
    return d, d - math.hypot(p1 - a1, u2 - p2), d + math.hypot(u1 - p1, p2 - a2)


def _tek(yol, **kosul) -> dict:
    with open(yol, encoding="utf-8", newline="") as f:
        bulunan = [s for s in csv.DictReader(f) if all(s[a] == d for a, d in kosul.items())]
    if len(bulunan) != 1:
        raise ValueError(f"{yol}: {kosul} için tek satır bekleniyordu, {len(bulunan)} bulundu")
    return bulunan[0]


def dusus_tablosu(dentex_csv="results/dentex_test/sonuclar.csv", tufts_klasoru="results/tufts") -> list[dict]:
    satirlar = []
    for ad, duzey, d_olcut, dosya, t_olcut in (
            ("ana", "DuyarlilikDegiyor", "değiyor", "duyarlilik.csv", "değiyor"),
            ("ikincil", "Duyarlilik", "IoU >= 0,5", "duyarlilik_kati.csv", "katı (doğru diş)")):
        d = _tek(dentex_csv, bolme="test", kosu="son_islemli", duzey=duzey, olcut=TANI)
        t = _tek(Path(tufts_klasoru) / dosya, dentex_tani=TANI)
        a, b = (int(d["dogru"]), int(d["toplam"])), (int(t["yakalanan"]), int(t["gercek_bulgu"]))
        fark = fark_araligi(*a, *b) if ad == "ana" else None
        degerler = [ad, TANI, d_olcut, *a, a[0] / a[1], *wilson(*a), t_olcut, *b, b[0] / b[1], *wilson(*b),
                    *(fark or ("", "", ""))]
        satirlar.append({s: round(v, 4) if isinstance(v, float) else v for s, v in zip(SUTUNLAR, degerler)})
    return satirlar


if __name__ == "__main__":
    print(csv_yaz(dusus_tablosu(), "results/tufts/dusus.csv", SUTUNLAR))
