import math

import numpy as np

from src.analysis.goz_orani import goz_orani
from src.analysis.taban import merkez_haritasi, normalize, ortalama_harita_birdisarida


def test_duz_harita_oran_1():
    assert abs(goz_orani(normalize(np.ones((100, 200))), [0, 0, 50, 50]) - 1) < 1e-9


def test_tum_yogunluk_kutuda():
    h = np.zeros((100, 200)); h[10:20, 10:20] = 1
    assert abs(goz_orani(normalize(h), [10, 10, 20, 20]) - 100 * 200 / 100) < 1e-9


def test_tum_yogunluk_disarida():
    h = np.zeros((100, 200)); h[10:20, 10:20] = 1
    assert goz_orani(normalize(h), [100, 50, 150, 90]) == 0.0


def test_tasan_kutu_kirpilir():
    u = normalize(np.ones((100, 200)))
    assert abs(goz_orani(u, [-50, -50, 50, 50]) - 1) < 1e-9
    assert math.isnan(goz_orani(u, [300, 300, 400, 400]))


def test_birdisarida_ortalama():
    a, b, c = (normalize(np.random.RandomState(i).rand(4, 4)) for i in range(3))
    r = ortalama_harita_birdisarida({"a": a, "b": b, "c": c})
    assert np.allclose(r["a"], normalize((b + c) / 2))


def test_merkez_haritasi_toplam_1():
    m = merkez_haritasi(50, 80)
    assert abs(m.sum() - 1) < 1e-9 and m.argmax() == np.ravel_multi_index((25, 40), m.shape)
