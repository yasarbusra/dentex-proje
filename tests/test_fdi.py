import pytest

from src.common.fdi import fdi_to_sinif, kadran_dis_to_fdi, sinif_to_fdi


def test_gidis_donus_32():
    for s in range(32):
        assert fdi_to_sinif(sinif_to_fdi(s)) == s


def test_ornekler():
    assert fdi_to_sinif(36) == 21
    assert sinif_to_fdi(0) == 11 and sinif_to_fdi(31) == 48
    assert kadran_dis_to_fdi(3, 6) == 36


@pytest.mark.parametrize("fdi", [19, 10, 51, 0])
def test_gecersiz_fdi(fdi):
    with pytest.raises(ValueError):
        fdi_to_sinif(fdi)


def test_gecersiz_sinif():
    with pytest.raises(ValueError):
        sinif_to_fdi(32)
