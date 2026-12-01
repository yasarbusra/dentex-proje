"""FDI diş numarası <-> YOLO sınıf numarası (S0). Tek kaynak: herkes bunu import eder.

sınıf = (kadran - 1) * 8 + (diş - 1)   ör. kadran 3, diş 6 -> FDI 36 -> sınıf 21
DENTEX JSON'unda category_id_1/2 0 tabanlıdır: kadran = c1 + 1, diş = c2 + 1.
"""


def kadran_dis_to_fdi(kadran: int, dis: int) -> int:
    if not (1 <= kadran <= 4 and 1 <= dis <= 8):
        raise ValueError(f"geçersiz kadran/diş: {kadran}, {dis}")
    return kadran * 10 + dis


def fdi_to_sinif(fdi: int) -> int:
    kadran, dis = divmod(fdi, 10)
    kadran_dis_to_fdi(kadran, dis)  # doğrulama
    return (kadran - 1) * 8 + (dis - 1)


def sinif_to_fdi(sinif: int) -> int:
    if not 0 <= sinif <= 31:
        raise ValueError(f"geçersiz sınıf: {sinif}")
    return kadran_dis_to_fdi(sinif // 8 + 1, sinif % 8 + 1)
