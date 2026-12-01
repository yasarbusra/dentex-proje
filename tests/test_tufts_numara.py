"""Evrensel -> FDI çevirisi (K4-B). Gerçek veri gerekmez."""
import pytest

from src.common.fdi import fdi_to_sinif, sinif_to_fdi
from src.tufts.numara import evrensel_to_fdi

# Elle yazılmış tam tablo: Evrensel 1..32 -> FDI
BEKLENEN = {
    1: 18, 2: 17, 3: 16, 4: 15, 5: 14, 6: 13, 7: 12, 8: 11,
    9: 21, 10: 22, 11: 23, 12: 24, 13: 25, 14: 26, 15: 27, 16: 28,
    17: 38, 18: 37, 19: 36, 20: 35, 21: 34, 22: 33, 23: 32, 24: 31,
    25: 41, 26: 42, 27: 43, 28: 44, 29: 45, 30: 46, 31: 47, 32: 48,
}


@pytest.mark.parametrize("evrensel,fdi", sorted(BEKLENEN.items()))
def test_32_degerin_hepsi(evrensel, fdi):
    assert evrensel_to_fdi(evrensel) == fdi
    assert evrensel_to_fdi(str(evrensel)) == fdi  # JSON'da numara metin olarak gelir


def test_birebir_ve_32_fdi_sinifini_kapsar():
    fdiler = [evrensel_to_fdi(u) for u in range(1, 33)]
    assert sorted(fdi_to_sinif(f) for f in fdiler) == list(range(32))
    assert set(fdiler) == {sinif_to_fdi(s) for s in range(32)}


@pytest.mark.parametrize("harf", list("ABCDEFGHIJKLMNOPQRST") + ["a", " t "])
def test_sut_disleri_none(harf):
    assert evrensel_to_fdi(harf) is None


@pytest.mark.parametrize("gecersiz", [0, 33, "U", "", "1a", -1, "None"])
def test_gecersiz_hata(gecersiz):
    with pytest.raises(ValueError):
        evrensel_to_fdi(gecersiz)
