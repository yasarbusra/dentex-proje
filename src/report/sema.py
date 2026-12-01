"""Dental rapor JSON'u doğrulayıcı (K3-A3, S6). Tüketenler (K4, K5, K6) okurken bunu çağırır.

    from src.report.sema import rapor_dogrula
    rapor_dogrula(json.load(f))   # hatalıysa ValueError, mesajda hangi alan olduğu yazar
"""
from src.common.fdi import fdi_to_sinif
from src.common.sabitler import TANI_ADLARI

UST_ALANLAR = {"goruntu": str, "genislik": int, "yukseklik": int, "model": dict, "bulgular": list}
BULGU_ALANLARI = {"dis", "tani", "guven", "kutu", "dis_kutusu", "eslesme_iou", "dusuk_guven"}


def _sayi(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _kutu(k, w, h, ad):
    if not (isinstance(k, list) and len(k) == 4 and all(_sayi(v) for v in k)):
        raise ValueError(f"{ad}: 4 sayılık liste olmalı, gelen {k!r}")
    x1, y1, x2, y2 = k
    if not (x1 < x2 and y1 < y2):
        raise ValueError(f"{ad}: x1<x2 ve y1<y2 olmalı, gelen {k}")
    if x1 < 0 or y1 < 0 or x2 > w or y2 > h:
        raise ValueError(f"{ad}: görüntü dışında ({w}x{h}), gelen {k}")


def rapor_dogrula(sozluk) -> None:
    if not isinstance(sozluk, dict):
        raise ValueError("rapor bir sözlük olmalı")
    for alan, tip in UST_ALANLAR.items():
        if alan not in sozluk:
            raise ValueError(f"eksik alan: {alan}")
        if not isinstance(sozluk[alan], tip) or isinstance(sozluk[alan], bool):
            raise ValueError(f"{alan}: {tip.__name__} olmalı")
    w, h = sozluk["genislik"], sozluk["yukseklik"]
    if w <= 0 or h <= 0:
        raise ValueError(f"görüntü boyutu pozitif olmalı: {w}x{h}")

    for i, b in enumerate(sozluk["bulgular"]):
        ad = f"bulgular[{i}]"
        if not isinstance(b, dict) or set(b) != BULGU_ALANLARI:
            eksik = BULGU_ALANLARI - set(b) if isinstance(b, dict) else BULGU_ALANLARI
            fazla = set(b) - BULGU_ALANLARI if isinstance(b, dict) else set()
            raise ValueError(f"{ad}: alanlar uymuyor (eksik {sorted(eksik)}, fazla {sorted(fazla)})")
        if b["tani"] not in TANI_ADLARI:
            raise ValueError(f"{ad}.tani: {b['tani']!r} TANI_ADLARI içinde değil")
        if not (_sayi(b["guven"]) and 0 <= b["guven"] <= 1):
            raise ValueError(f"{ad}.guven: 0-1 arası sayı olmalı")
        if not isinstance(b["dusuk_guven"], bool):
            raise ValueError(f"{ad}.dusuk_guven: bool olmalı")
        _kutu(b["kutu"], w, h, f"{ad}.kutu")

        if b["dis"] is None:
            if b["dis_kutusu"] is not None or b["eslesme_iou"] is not None or not b["dusuk_guven"]:
                raise ValueError(f"{ad}: dis None ise dis_kutusu ve eslesme_iou None, dusuk_guven True olmalı")
            continue
        if not isinstance(b["dis"], int) or isinstance(b["dis"], bool):
            raise ValueError(f"{ad}.dis: int ya da None olmalı")
        try:
            fdi_to_sinif(b["dis"])
        except ValueError:
            raise ValueError(f"{ad}.dis: geçerli FDI değil ({b['dis']})") from None
        _kutu(b["dis_kutusu"], w, h, f"{ad}.dis_kutusu")
        if not (_sayi(b["eslesme_iou"]) and 0 <= b["eslesme_iou"] <= 1):
            raise ValueError(f"{ad}.eslesme_iou: 0-1 arası sayı olmalı")
