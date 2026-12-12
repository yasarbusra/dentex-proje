"""K5-C1/C3: gruplar.py testleri. Sentetik S9 tablosu ve sentetik göz haritaları; Tufts verisi yok."""
import warnings

import numpy as np
import pandas as pd
import pytest

from src.analysis.goz_orani import goz_orani
from src.analysis.gruplar import (
    DOGRU_GEVSEK,
    DOGRU_KATI,
    GRUPLAR,
    NEDEN_D20,
    NEDEN_V6,
    NEDEN_V7B,
    NEDEN_V7C,
    S9_SUTUNLARI,
    S12_GRUP_SUTUNLARI,
    birdisarida_getirici,
    dislanma_isaretle,
    dislanma_ozeti,
    grup_ozeti,
    kutu_grafigi,
    oranlari_hesapla,
    s9_oku,
    sentetik_ornek,
)
from src.analysis.taban import merkez_haritasi, ortalama_harita_birdisarida

N = 12  # sentetik görüntü sayısı (testler hızlı kalsın)


@pytest.fixture(scope="module")
def ornek():
    return sentetik_ornek(n_goruntu=N)


@pytest.fixture(scope="module")
def oranlar(ornek):
    tablo, haritalar = ornek
    return oranlari_hesapla(tablo, haritalar)


# --- S9 biçimi ve dışlama kuralları -----------------------------------------

def test_sentetik_tablo_s9_sutunlarini_tasir(ornek):
    tablo, _ = ornek
    assert list(tablo.columns[: len(S9_SUTUNLARI)]) == S9_SUTUNLARI
    assert set(tablo["grup"]) == set(GRUPLAR)


def test_eksik_sutun_hata(ornek):
    tablo, haritalar = ornek
    with pytest.raises(ValueError, match="eksik sütun"):
        oranlari_hesapla(tablo.drop(columns="kaynak"), haritalar)


def test_bilinmeyen_grup_hata(ornek):
    tablo, _ = ornek
    bozuk = tablo.copy()
    bozuk.loc[0, "grup"] = "dogruu"
    with pytest.raises(ValueError, match="grup"):
        dislanma_isaretle(bozuk)


def test_dislanma_nedenleri_ve_sayilari(oranlar):
    ozet = dislanma_ozeti(oranlar)
    sayilar = {(r.grup, r.dislanma_nedeni): r.n for r in ozet.itertuples()}
    assert sayilar == {
        ("dogru", NEDEN_V6): N,              # her görüntüde 1 komşu diş, en çok örtüşen değil
        ("yanlis_alarm", NEDEN_D20): 1,      # kaynak=model, dis_fdi boş
        ("kacirilan", NEDEN_V7C): 1,         # kaynak=tufts_maske, dis_fdi boş
        ("saglikli_rastgele", NEDEN_V7B): 1,  # kutu görüntü dışında
    }
    # dışlanan satırlar tabloda kalır, oranları NaN
    assert oranlar.loc[~oranlar["dahil"], "oran_uzman"].isna().all()
    assert oranlar.loc[oranlar["dahil"], ["oran_uzman", "oran_ortalama", "oran_merkez"]].notna().all().all()


def test_en_cok_ortusen_varsa_kati_tanim(oranlar):
    assert oranlar.attrs["dogru_tanimi"] == DOGRU_KATI
    dogru = oranlar[(oranlar["grup"] == "dogru") & oranlar["dahil"]]
    assert len(dogru) == 2 * N
    assert dogru["en_cok_ortusen"].astype(bool).all()


def test_en_cok_ortusen_yoksa_calisir_ve_uyarir():
    tablo, haritalar = sentetik_ornek(n_goruntu=N, en_cok_ortusen=False)
    with pytest.warns(UserWarning, match="plan sapması"):
        sonuc = oranlari_hesapla(tablo, haritalar)
    assert sonuc.attrs["dogru_tanimi"] == DOGRU_GEVSEK
    dogru = sonuc[(sonuc["grup"] == "dogru") & sonuc["dahil"]]
    assert len(dogru) == 3 * N  # komşu dişler de dahil (gevşek tanım)
    assert NEDEN_V6 not in set(sonuc["dislanma_nedeni"])
    with pytest.warns(UserWarning):
        assert grup_ozeti(sonuc, n_bootstrap=50).attrs["dogru_tanimi"] == DOGRU_GEVSEK


def test_en_cok_ortusen_varken_uyari_yok(ornek):
    tablo, haritalar = ornek
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        oranlari_hesapla(tablo, haritalar)


def test_en_cok_ortusen_csv_metin_degerleri(ornek, tmp_path):
    # CSV'den okunduğunda True/False metin ya da karışık tipte gelebilir; goruntu '0001' kalmalı
    tablo, haritalar = ornek
    yol = tmp_path / "eslesme.csv"
    tablo.to_csv(yol, index=False)
    okunan = s9_oku(yol)
    assert okunan["goruntu"].iloc[0] == "0001"
    sonuc = oranlari_hesapla(okunan, haritalar)
    assert dislanma_ozeti(sonuc)["n"].sum() == N + 3


def test_en_cok_ortusen_cozulemeyen_deger_hata(ornek):
    tablo, haritalar = ornek
    bozuk = tablo.copy()
    bozuk["en_cok_ortusen"] = bozuk["en_cok_ortusen"].astype(object)
    bozuk.loc[bozuk.index[bozuk["grup"] == "dogru"][0], "en_cok_ortusen"] = "belki"
    with pytest.raises(ValueError, match="en_cok_ortusen"):
        dislanma_isaretle(bozuk)


def test_bos_dis_fdi_metin_de_bos_sayilir(ornek):
    tablo, _ = ornek
    t = tablo.copy()
    t["dis_fdi"] = t["dis_fdi"].astype(object)
    t.loc[t.index[0], "dis_fdi"] = "  "
    sonuc = dislanma_isaretle(t)
    assert sonuc.loc[t.index[0], "dislanma_nedeni"] == NEDEN_D20


# --- Oran hesabı --------------------------------------------------------------

def test_oranlar_goz_orani_ile_ayni(ornek, oranlar):
    _, haritalar = ornek
    ortalamalar = ortalama_harita_birdisarida(haritalar)
    satir = oranlar[oranlar["dahil"]].iloc[5]
    kutu = satir[["kutu_x1", "kutu_y1", "kutu_x2", "kutu_y2"]].to_numpy(dtype=float)
    h = haritalar[satir["goruntu"]]
    assert satir["oran_uzman"] == pytest.approx(goz_orani(h, kutu))
    assert satir["oran_ortalama"] == pytest.approx(goz_orani(ortalamalar[satir["goruntu"]], kutu))
    assert satir["oran_merkez"] == pytest.approx(goz_orani(merkez_haritasi(*h.shape), kutu))


def test_birdisarida_getirici_taban_ile_ayni(ornek):
    _, haritalar = ornek
    kimlikler = sorted(haritalar)
    getir = birdisarida_getirici(haritalar, kimlikler)
    beklenen = ortalama_harita_birdisarida(haritalar)
    for k in kimlikler[:3]:
        np.testing.assert_allclose(getir(k), beklenen[k], rtol=1e-12, atol=1e-15)
    # fonksiyon (lazy yükleyici) da kabul edilir
    getir2 = birdisarida_getirici(lambda k: haritalar[k], kimlikler)
    np.testing.assert_allclose(getir2(kimlikler[0]), beklenen[kimlikler[0]], rtol=1e-12, atol=1e-15)
    with pytest.raises(KeyError):
        getir("yok")


def test_disaridan_verilen_ortalama_kullanilir(ornek):
    tablo, haritalar = ornek
    h, w = next(iter(haritalar.values())).shape
    duz = np.full((h, w), 1.0 / (h * w))
    sonuc = oranlari_hesapla(tablo, haritalar, ortalama=lambda k: duz)
    # düzgün haritada her kutunun oranı 1
    assert np.allclose(sonuc.loc[sonuc["dahil"], "oran_ortalama"], 1.0)


def test_sentetik_veride_beklenen_yon(oranlar):
    # Lekeler lezyonlu dişlerde: uzman oranı doğru > sağlıklı; merkez/ortalama haritası ayırt etmez
    med = oranlar[oranlar["dahil"]].groupby("grup")["oran_uzman"].median()
    assert med["dogru"] > 2 * med["saglikli_rastgele"]
    assert med["kacirilan"] > med["saglikli_rastgele"]


# --- S12 grup özeti -------------------------------------------------------------

def test_grup_ozeti_s12_sutunlari(oranlar):
    ozet = grup_ozeti(oranlar, n_bootstrap=200)
    assert list(ozet.columns) == S12_GRUP_SUTUNLARI
    assert list(ozet["grup"]) == GRUPLAR
    dahil = oranlar[oranlar["dahil"]]
    for r in ozet.itertuples():
        v = dahil.loc[dahil["grup"] == r.grup, "oran_uzman"]
        assert r.n == len(v)
        assert r.medyan == pytest.approx(v.median())
        assert r.ortalama == pytest.approx(v.mean())
        assert r.ci95_alt <= r.medyan <= r.ci95_ust
    assert ozet.attrs["oran_sutunu"] == "oran_uzman"


def test_grup_ozeti_diger_haritalar_ve_tekrarlanabilirlik(oranlar):
    a = grup_ozeti(oranlar, "oran_merkez", n_bootstrap=100)
    b = grup_ozeti(oranlar, "oran_merkez", n_bootstrap=100)
    pd.testing.assert_frame_equal(a, b)
    with pytest.raises(ValueError):
        grup_ozeti(oranlar, "oran_baska")


def test_grup_ozeti_bos_grup(oranlar):
    yalniz_dogru = oranlar[oranlar["grup"] == "dogru"]
    ozet = grup_ozeti(yalniz_dogru, n_bootstrap=50).set_index("grup")
    assert ozet.loc["kacirilan", "n"] == 0
    assert np.isnan(ozet.loc["kacirilan", "medyan"])


# --- K5-C3 kutu grafiği ------------------------------------------------------------

def test_kutu_grafigi_png_yazar(oranlar, tmp_path):
    pytest.importorskip("matplotlib")
    yol = tmp_path / "goz_orani_gruplar.png"
    fig = kutu_grafigi(oranlar, yol, sentetik=True)
    assert yol.exists() and yol.stat().st_size > 10_000
    ax = fig.axes[0]
    assert "SENTETİK" in fig.get_suptitle()
    assert len(fig.legends[0].get_texts()) == 3
    etiketler = [t.get_text() for t in ax.get_xticklabels()]
    assert etiketler[0].startswith("Doğru") and f"n = {2 * N}" in etiketler[0]
