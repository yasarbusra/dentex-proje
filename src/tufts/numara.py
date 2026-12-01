"""Tufts diş numarası (Evrensel sistem) -> FDI (K4-B, S8).

Tufts diş etiketleri Evrensel Numaralandırma Sistemi'ndedir (docs/TUFTS_VERI_YAPISI.md §5):
kalıcı dişler 1-32, süt dişleri A-T. Projenin tek FDI kaynağı src/common/fdi.py'dir (D-03);
burada yalnız Evrensel numara kadran + diş numarasına çevrilir, FDI'yi ortak fonksiyon üretir.

    Evrensel 1-8   -> kadran 1, diş 9 - u    (1 -> 18, 8 -> 11)   hastanın sağ üstü
    Evrensel 9-16  -> kadran 2, diş u - 8    (9 -> 21, 16 -> 28)  sol üst
    Evrensel 17-24 -> kadran 3, diş 25 - u   (17 -> 38, 24 -> 31) sol alt
    Evrensel 25-32 -> kadran 4, diş u - 24   (25 -> 41, 32 -> 48) sağ alt

Süt dişleri DENTEX'te yok ve proje kapsamı dışında: FDI karşılığı None döner.
"""
from src.common.fdi import kadran_dis_to_fdi

SUT_DISLERI = frozenset("ABCDEFGHIJKLMNOPQRST")


def evrensel_to_fdi(etiket) -> int | None:
    """'1'..'32' (ya da int) -> FDI numarası; 'A'..'T' -> None; başka her şey ValueError."""
    s = str(etiket).strip().upper()
    if s in SUT_DISLERI:
        return None
    if not s.isdigit():
        raise ValueError(f"geçersiz Evrensel diş etiketi: {etiket!r}")
    u = int(s)
    if 1 <= u <= 8:
        return kadran_dis_to_fdi(1, 9 - u)
    if 9 <= u <= 16:
        return kadran_dis_to_fdi(2, u - 8)
    if 17 <= u <= 24:
        return kadran_dis_to_fdi(3, 25 - u)
    if 25 <= u <= 32:
        return kadran_dis_to_fdi(4, u - 24)
    raise ValueError(f"geçersiz Evrensel diş numarası: {etiket!r} (1-32 olmalı)")
