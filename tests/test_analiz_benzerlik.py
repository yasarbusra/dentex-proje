"""K5-E2: benzerlik.py testleri (sentetik haritalar; Tufts verisi yok)."""
import math

import numpy as np
import pytest

from src.analysis.benzerlik import EPS, benzerlikler, cc, kl, sim
from src.analysis.taban import merkez_haritasi


def _harita(seed=0, h=40, w=80):
    rng = np.random.default_rng(seed)
    x = rng.random((h, w)) + 0.01
    return x / x.sum()


# --- Plandaki üç senaryo ------------------------------------------------------

def test_ayni_harita():
    g = _harita()
    assert cc(g, g) == pytest.approx(1.0)
    assert sim(g, g) == pytest.approx(1.0)
    assert kl(g, g) == pytest.approx(0.0, abs=1e-5)


def test_ayrik_haritalar_sim_sifir():
    g = np.zeros((10, 20)); g[:, :10] = 1
    m = np.zeros((10, 20)); m[:, 10:] = 1
    assert sim(g, m) == pytest.approx(0.0)
    assert kl(g, m) > 10  # M'nin sıfır olduğu yerde G büyük → ε ile sonlu ama çok büyük


def test_ters_harita_cc_negatif():
    g = _harita()
    ters = g.max() - g
    assert cc(g, ters) == pytest.approx(-1.0)
    m = merkez_haritasi(40, 80)
    assert cc(m, m.max() - m) < 0


# --- Tanımlar ve elle hesap ------------------------------------------------------

def test_cc_numpy_ile_ayni_ve_simetrik():
    g, m = _harita(1), _harita(2)
    beklenen = np.corrcoef(g.ravel(), m.ravel())[0, 1]
    assert cc(g, m) == pytest.approx(beklenen)
    assert cc(g, m) == pytest.approx(cc(m, g))


def test_sim_elle():
    g = np.array([[0.5, 0.5, 0.0, 0.0]])
    m = np.array([[0.25, 0.25, 0.25, 0.25]])
    assert sim(g, m) == pytest.approx(0.5)  # min: 0.25 + 0.25 + 0 + 0


def test_kl_elle():
    # Σ 0.5·log(ε + 0.5/(ε + 0.25)) · 2 ≈ log 2; G = 0 olan hücreler katkı vermez
    g = np.array([[0.5, 0.5, 0.0, 0.0]])
    m = np.array([[0.25, 0.25, 0.25, 0.25]])
    beklenen = 2 * 0.5 * math.log(EPS + 0.5 / (EPS + 0.25))
    assert kl(g, m) == pytest.approx(beklenen)
    assert kl(g, m) == pytest.approx(math.log(2), rel=1e-6)


def test_kl_epsilon_makine_epsilonu_ve_tufts_boyutunda_kl_sifir():
    # test_plani.md §6 (2026-12-12): ε = 1e-7 Tufts boyutunda (1615 × 840) KL(G, G)'yi ≈ −0.13 yapıyordu
    assert EPS == np.finfo(np.float64).eps
    h, w = 840, 1615
    duz = np.full((h, w), 1.0 / (h * w))
    assert kl(duz, duz) == pytest.approx(0.0, abs=1e-9)
    assert kl(duz, duz, eps=1e-7) < -0.1  # eski değerin sorunu


def test_kl_simetrik_degil_ve_sira_uzman_model():
    g = np.array([[0.5, 0.5, 0.0, 0.0]])
    m = np.array([[0.25, 0.25, 0.25, 0.25]])
    assert kl(m, g) > kl(g, m)  # M'de G'nin sıfır olduğu yerlere kütle var → ters yönde çok büyük


def test_daha_benzer_harita_daha_iyi_skor():
    rng = np.random.default_rng(3)
    g = _harita(4)
    yakin = g + rng.random(g.shape) * g.mean() * 0.2
    uzak = _harita(5)
    assert cc(g, yakin) > cc(g, uzak)
    assert sim(g, yakin) > sim(g, uzak)
    assert kl(g, yakin) < kl(g, uzak)


def test_sim_ve_kl_olcekten_bagimsiz():
    # E1: ikisi de toplamı 1'e normalize edilerek hesaplanır
    g, m = _harita(6), _harita(7)
    assert sim(g * 255, m * 3) == pytest.approx(sim(g, m))
    assert kl(g * 255, m * 3) == pytest.approx(kl(g, m))
    assert cc(g * 255, m * 3) == pytest.approx(cc(g, m))


def test_benzerlikler_uc_olcut():
    g, m = _harita(8), _harita(9)
    sonuc = benzerlikler(g, m)
    assert set(sonuc) == {"cc", "sim", "kl"}
    assert sonuc == {"cc": cc(g, m), "sim": sim(g, m), "kl": kl(g, m)}


# --- Hatalı girdiler --------------------------------------------------------------

def test_boyut_farkli_hata():
    with pytest.raises(ValueError, match="boyut"):
        cc(_harita(h=40, w=80), _harita(h=40, w=81))


def test_negatif_ve_nan_hata():
    g = _harita()
    m = g.copy(); m[0, 0] = -1e-3
    with pytest.raises(ValueError, match="negatif"):
        sim(g, m)
    m = g.copy(); m[0, 0] = np.nan
    with pytest.raises(ValueError, match="NaN"):
        kl(g, m)


def test_bos_harita_hata_ve_sabit_harita_cc_nan():
    g = _harita()
    with pytest.raises(ValueError, match="boş"):
        sim(g, np.zeros_like(g))
    assert math.isnan(cc(g, np.full_like(g, 1.0 / g.size)))
