"""FDI diş numarası <-> YOLO sınıf numarası (S0). Tek kaynak: herkes bunu import eder.

sınıf = (kadran - 1) * 8 + (diş - 1)   ör. kadran 3, diş 6 -> FDI 36 -> sınıf 21
DENTEX JSON'unda category_id_1/2 0 tabanlıdır: kadran = c1 + 1, diş = c2 + 1.
"""
import operator


def _tam_sayi(deger) -> int:
    """int ve numpy tamsayılarını kabul eder; float, metin, bool ve None için ValueError."""
    if not isinstance(deger, bool):
        try:
            return operator.index(deger)
        except TypeError:
            pass
    raise ValueError(f"tam sayı bekleniyordu: {deger!r}")


def kadran_dis_to_fdi(kadran: int, dis: int) -> int:
    kadran, dis = _tam_sayi(kadran), _tam_sayi(dis)
    if not (1 <= kadran <= 4 and 1 <= dis <= 8):
        raise ValueError(f"geçersiz kadran/diş: {kadran}, {dis}")
    return kadran * 10 + dis


def fdi_to_sinif(fdi: int) -> int:
    kadran, dis = divmod(_tam_sayi(fdi), 10)
    kadran_dis_to_fdi(kadran, dis)  # doğrulama
    return (kadran - 1) * 8 + (dis - 1)


def sinif_to_fdi(sinif: int) -> int:
    sinif = _tam_sayi(sinif)
    if not 0 <= sinif <= 31:
        raise ValueError(f"geçersiz sınıf: {sinif}")
    return kadran_dis_to_fdi(sinif // 8 + 1, sinif % 8 + 1)
