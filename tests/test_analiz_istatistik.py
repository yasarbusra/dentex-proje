"""K5-D4: istatistik.py testleri (sentetik veri; gerçek Tufts/model verisi kullanılmaz)."""
import math

import numpy as np
import pytest

from src.analysis.istatistik import holm, kume_bootstrap, mann_whitney, wilcoxon_eslesmis


# --- Mann–Whitney -----------------------------------------------------------

def test_mann_whitney_ayni_dagilim_p_buyuk():
    rng = np.random.default_rng(42)
    a, b = rng.normal(0, 1, 200), rng.normal(0, 1, 200)
    sonuc = mann_whitney(a, b)
    assert sonuc["p"] > 0.05
    assert abs(sonuc["r_rank_biserial"]) < 0.2


def test_mann_whitney_kaydirilmis_dagilim_p_kucuk():
    rng = np.random.default_rng(42)
    a, b = rng.normal(1, 1, 200), rng.normal(0, 1, 200)
    sonuc = mann_whitney(a, b)
    assert sonuc["p"] < 1e-6
    assert sonuc["r_rank_biserial"] > 0  # a büyük → r pozitif


def test_mann_whitney_tam_ayrik_gruplar_r_bir():
    sonuc = mann_whitney([10, 11, 12], [1, 2, 3])
    assert sonuc["r_rank_biserial"] == pytest.approx(1.0)
    assert mann_whitney([1, 2, 3], [10, 11, 12])["r_rank_biserial"] == pytest.approx(-1.0)


def test_mann_whitney_nan_dislanir_ve_sayilir():
    sonuc = mann_whitney([1.0, 2.0, np.nan], [3.0, np.nan, np.nan, 4.0])
    assert (sonuc["n_a"], sonuc["n_b"], sonuc["n_nan_dislanan"]) == (2, 2, 3)


def test_mann_whitney_bos_grup_hata():
    with pytest.raises(ValueError):
        mann_whitney([np.nan], [1.0, 2.0])


# --- Wilcoxon -----------------------------------------------------------------

def test_wilcoxon_ayni_dagilim_p_buyuk():
    rng = np.random.default_rng(42)
    x = rng.normal(0, 1, 150)
    y = x + rng.normal(0, 1, 150)  # fark ortalaması 0
    assert wilcoxon_eslesmis(x, y)["p"] > 0.05


def test_wilcoxon_kaydirilmis_p_kucuk_ve_medyan_fark():
    rng = np.random.default_rng(42)
    y = rng.normal(0, 1, 150)
    x = y + 0.5 + rng.normal(0, 0.3, 150)
    sonuc = wilcoxon_eslesmis(x, y)
    assert sonuc["p"] < 1e-6
    assert sonuc["medyan_fark"] == pytest.approx(np.median(x - y))
    assert 0.3 < sonuc["medyan_fark"] < 0.7
    assert sonuc["r_rank_biserial"] > 0.9


def test_wilcoxon_tek_orneklem_sifira_karsi():
    # H4-dis: görüntü başına medyan farkları 0'a karşı
    rng = np.random.default_rng(42)
    sonuc = wilcoxon_eslesmis(rng.normal(0.4, 0.5, 100))
    assert sonuc["test"] == "wilcoxon_tek_orneklem"
    assert sonuc["p"] < 0.001


def test_wilcoxon_rank_biserial_elle():
    # farklar: +1, +2, −3 → |d| sıraları 1, 2, 3 → T+ = 3, T− = 3 → r = 0
    assert wilcoxon_eslesmis([1, 2, -3])["r_rank_biserial"] == pytest.approx(0.0)
    # farklar hepsi pozitif → r = 1
    assert wilcoxon_eslesmis([2, 3, 4], [1, 1, 1])["r_rank_biserial"] == pytest.approx(1.0)


def test_wilcoxon_nan_ve_sifir_fark():
    sonuc = wilcoxon_eslesmis([1.0, 2.0, np.nan, 5.0, 3.0], [1.0, 1.0, 0.0, 1.0, 1.0])
    assert sonuc["n_nan_dislanan"] == 1
    assert sonuc["n"] == 4
    assert sonuc["n_sifir_fark"] == 1
    assert sonuc["medyan_fark"] == pytest.approx(np.median([0.0, 1.0, 4.0, 2.0]))


def test_wilcoxon_butun_farklar_sifir_nan():
    sonuc = wilcoxon_eslesmis([1.0, 2.0], [1.0, 2.0])
    assert math.isnan(sonuc["p"]) and sonuc["medyan_fark"] == 0.0


def test_wilcoxon_uzunluk_farkli_hata():
    with pytest.raises(ValueError):
        wilcoxon_eslesmis([1, 2, 3], [1, 2])


# --- Holm ---------------------------------------------------------------------

def test_holm_elle_hesaplanmis_ornek():
    # Sıralı: 0.005·4 = 0.02 · 0.01·3 = 0.03 · 0.03·2 = 0.06 · 0.04·1 = 0.04 → max ile 0.06
    p = [0.01, 0.04, 0.03, 0.005]
    assert holm(p) == pytest.approx([0.03, 0.06, 0.06, 0.02])


def test_holm_bire_kirpilir_ve_tek_test_degismez():
    assert holm([0.3, 0.6]) == pytest.approx([0.6, 0.6])
    assert holm([0.5, 0.9, 0.8]) == pytest.approx([1.0, 1.0, 1.0])
    assert holm([0.02]) == pytest.approx([0.02])
    assert holm([]) == []


def test_holm_bes_testlik_aile():
    # test planı §3: H3, H4-CC, H4-SIM, H4-KL, H4-dis
    p = [0.001, 0.02, 0.015, 0.2, 0.012]
    # sıralı: 0.001·5=0.005 · 0.012·4=0.048 · 0.015·3=0.045→0.048 · 0.02·2=0.04→0.048 · 0.2·1=0.2
    assert holm(p) == pytest.approx([0.005, 0.048, 0.048, 0.2, 0.048])


def test_holm_gecersiz_p_hata():
    with pytest.raises(ValueError):
        holm([0.1, np.nan])
    with pytest.raises(ValueError):
        holm([1.2])


# --- Küme bootstrap ----------------------------------------------------------

def _sentetik_tablo(seed=0, n_goruntu=40):
    """Her görüntüde 1–6 diş; görüntü etkisi + grup etkisi (dogru > yanlis_alarm)."""
    rng = np.random.default_rng(seed)
    goruntu, grup, oran = [], [], []
    for g in range(n_goruntu):
        etki = rng.normal(0, 0.5)
        for _ in range(rng.integers(1, 7)):
            ad = "dogru" if rng.random() < 0.5 else "yanlis_alarm"
            goruntu.append(f"img_{g}")
            grup.append(ad)
            oran.append(1.0 + etki + (1.0 if ad == "dogru" else 0.0) + rng.normal(0, 0.3))
    return {"goruntu": goruntu, "grup": grup, "oran_uzman": np.array(oran)}


def test_bootstrap_seed_ile_tekrarlanabilir():
    tablo = _sentetik_tablo()
    s1 = kume_bootstrap(tablo, "oran_uzman", grup_sutunu="grup", gruplar=("dogru", "yanlis_alarm"))
    s2 = kume_bootstrap(tablo, "oran_uzman", grup_sutunu="grup", gruplar=("dogru", "yanlis_alarm"))
    assert s1 == s2
    s3 = kume_bootstrap(tablo, "oran_uzman", grup_sutunu="grup", gruplar=("dogru", "yanlis_alarm"), seed=7)
    assert (s3["ga_alt"], s3["ga_ust"]) != (s1["ga_alt"], s1["ga_ust"])


def test_bootstrap_varsayilanlar_test_planiyla_ayni():
    sonuc = kume_bootstrap(_sentetik_tablo(), "oran_uzman")
    assert (sonuc["n_tekrar"], sonuc["seed"], sonuc["guven"], sonuc["istatistik"]) == (1000, 42, 0.95, "medyan")


def test_bootstrap_iki_grup_fark_ga():
    tablo = _sentetik_tablo()
    s = kume_bootstrap(tablo, "oran_uzman", grup_sutunu="grup", gruplar=("dogru", "yanlis_alarm"))
    assert s["ga_alt"] <= s["tahmin"] <= s["ga_ust"]
    assert s["ga_alt"] > 0  # gerçek fark ≈ 1
    ga, gy = s["gruplar"]["dogru"], s["gruplar"]["yanlis_alarm"]
    assert s["tahmin"] == pytest.approx(ga["tahmin"] - gy["tahmin"])
    assert ga["n"] + gy["n"] == s["n_gozlem"]
    assert s["n_kume"] == 40


def test_bootstrap_kumeleri_orneklendirir_dis_degil():
    # 1 görüntüde 100 diş (değer 1), 9 görüntüde birer diş (değer 0).
    # Diş düzeyi bootstrap'ta ortalama ≈ 0.917 civarında dar kalırdı; küme bootstrap'ta
    # büyük görüntü tekrarların ~%35'inde hiç seçilmez → GA alt sınırı 0.
    tablo = {
        "goruntu": ["buyuk"] * 100 + [f"k{i}" for i in range(9)],
        "oran": np.array([1.0] * 100 + [0.0] * 9),
    }
    s = kume_bootstrap(tablo, "oran", istatistik="ortalama")
    assert s["tahmin"] == pytest.approx(100 / 109)
    assert s["ga_alt"] == pytest.approx(0.0)
    assert s["n_kume"] == 10 and s["n_gozlem"] == 109


def test_bootstrap_ayni_kumedeki_degerler_birlikte_kalir():
    # Her görüntünün bütün dişleri aynı değerde → her tekrarın ortalaması görüntü değerlerinin
    # ağırlıklı ortalamasıdır; GA görüntü değerleri aralığının dışına çıkamaz.
    tablo = {"goruntu": [0, 0, 1, 1, 1, 2], "oran": np.array([2.0, 2.0, 5.0, 5.0, 5.0, 3.0])}
    s = kume_bootstrap(tablo, "oran", istatistik="ortalama", n=200)
    assert 2.0 <= s["ga_alt"] <= s["ga_ust"] <= 5.0


def test_bootstrap_nan_ve_diger_gruplar_dislanir():
    tablo = {
        "goruntu": ["a", "a", "b", "b", "c", "c"],
        "grup": ["dogru", "kacirilan", "dogru", "yanlis_alarm", "yanlis_alarm", "dogru"],
        "oran_uzman": np.array([2.0, 9.0, np.nan, 1.0, 1.5, 3.0]),
    }
    s = kume_bootstrap(tablo, "oran_uzman", grup_sutunu="grup", gruplar=("dogru", "yanlis_alarm"), n=200)
    assert s["n_nan_dislanan"] == 1
    assert s["n_gozlem"] == 4  # "kacirilan" satırı ve NaN atıldı
    assert s["gruplar"]["dogru"]["n"] == 2
    # Tek gruplu kümeler seçildiğinde bazı tekrarlar geçersiz kalabilir; sayısı raporlanır
    assert 0 <= s["gecersiz_tekrar"] < 200


def test_bootstrap_pandas_dataframe_kabul_eder():
    pd = pytest.importorskip("pandas")
    tablo = _sentetik_tablo()
    df = pd.DataFrame(tablo)
    s_df = kume_bootstrap(df, "oran_uzman", grup_sutunu="grup", gruplar=("dogru", "yanlis_alarm"))
    s_dict = kume_bootstrap(tablo, "oran_uzman", grup_sutunu="grup", gruplar=("dogru", "yanlis_alarm"))
    assert s_df == s_dict


def test_bootstrap_gecersiz_girdi_hata():
    tablo = _sentetik_tablo()
    with pytest.raises(ValueError):
        kume_bootstrap(tablo, "oran_uzman", istatistik="mod")
    with pytest.raises(ValueError):
        kume_bootstrap(tablo, "oran_uzman", grup_sutunu="grup", gruplar=("dogru",))
