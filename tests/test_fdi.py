import numpy as np
import pytest

from src.common.fdi import fdi_to_sinif, kadran_dis_to_fdi, sinif_to_fdi


def test_gidis_donus_32():
    for s in range(32):
        assert fdi_to_sinif(sinif_to_fdi(s)) == s


def test_32_fdi_numarasi():
    fdiler = [k * 10 + d for k in range(1, 5) for d in range(1, 9)]
    assert [fdi_to_sinif(f) for f in fdiler] == list(range(32))
    assert [sinif_to_fdi(fdi_to_sinif(f)) for f in fdiler] == fdiler


def test_numpy_tamsayisi():
    assert type(fdi_to_sinif(np.int64(36))) is int
    assert type(sinif_to_fdi(np.int32(21))) is int
    assert type(kadran_dis_to_fdi(np.int64(3), np.int64(6))) is int


@pytest.mark.parametrize("deger", [36.0, 36.5, 1.5, "36", None, True])
def test_tam_sayi_olmayan_girdi(deger):
    for fonksiyon in (fdi_to_sinif, sinif_to_fdi, lambda x: kadran_dis_to_fdi(x, 1), lambda x: kadran_dis_to_fdi(1, x)):
        with pytest.raises(ValueError):
            fonksiyon(deger)


def test_ornekler():
    assert fdi_to_sinif(36) == 21
    assert sinif_to_fdi(0) == 11 and sinif_to_fdi(31) == 48
    assert kadran_dis_to_fdi(3, 6) == 36


@pytest.mark.parametrize("fdi", [19, 10, 51, 0])
def test_gecersiz_fdi(fdi):
    with pytest.raises(ValueError):
        fdi_to_sinif(fdi)


@pytest.mark.parametrize("sinif", [-1, 32])
def test_gecersiz_sinif(sinif):
    with pytest.raises(ValueError):
        sinif_to_fdi(sinif)


@pytest.mark.parametrize("kadran, dis", [(0, 1), (5, 1), (1, 0), (1, 9)])
def test_gecersiz_kadran_dis(kadran, dis):
    with pytest.raises(ValueError):
        kadran_dis_to_fdi(kadran, dis)
