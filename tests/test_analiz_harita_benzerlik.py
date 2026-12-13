"""K5-F3 / K5-G1: harita_benzerlik.py testleri. Sentetik haritalar ve sentetik zip; Tufts verisi yok."""
import zipfile

import numpy as np
import pandas as pd
import pytest

from src.analysis.benzerlik import cc, kl, sim
from src.analysis.harita_benzerlik import (
    NEDEN_MODEL_YOK,
    NEDEN_OGRENCI_BOS,
    S12_BENZERLIK_SUTUNLARI,
    TEST_SUTUNLARI,
    ZipHaritaOkuyucu,
    betimsel_ozet,
    g1_testleri,
    h4_testleri,
    harita_benzerlik_tablosu,
    model_haritasi_dogrula,
    ogrenci_kiyasi,
)
from src.analysis.taban import merkez_haritasi, ortalama_harita_birdisarida
from src.tufts.yukle import BosGozHaritasi

H, W, N = 30, 60, 15


def _leke(rng):
    yy, xx = np.mgrid[0:H, 0:W]
    h = np.full((H, W), 0.05)
    for _ in range(3):
        cx, cy = rng.uniform(5, W - 5), rng.uniform(5, H - 5)
        h += rng.uniform(0.5, 2) * np.exp(-(((xx - cx) / 4) ** 2 + ((yy - cy) / 4) ** 2) / 2)
    return h / h.sum()


@pytest.fixture(scope="module")
def veri():
    rng = np.random.default_rng(42)
    kimlikler = [str(i) for i in range(1, N + 1)]
    uzman = {k: _leke(rng) for k in kimlikler}
    # model: uzmana yakın (uzman + biraz gürültü), float32 ve toplamı 1 (S10 gibi)
    model = {}
    for k in kimlikler:
        m = uzman[k] + rng.random((H, W)) * uzman[k].mean() * 0.5
        model[k] = (m / m.sum()).astype(np.float32)
    ortalama = ortalama_harita_birdisarida(uzman)
    return kimlikler, uzman, model, ortalama


@pytest.fixture(scope="module")
def tablo(veri):
    kimlikler, uzman, model, ortalama = veri
    t, dislanan = harita_benzerlik_tablosu(kimlikler, uzman, model, ortalama)
    return t, dislanan


# --- S10 okuma ve denetim -------------------------------------------------------------

def test_zip_okuyucu_acmadan_okur(veri, tmp_path):
    kimlikler, _, model, _ = veri
    yol = tmp_path / "dikkat_eigencam_tufts.zip"
    with zipfile.ZipFile(yol, "w") as z:
        for k in kimlikler[:4]:
            with z.open(f"cikti/eigencam/{k}.npy", "w") as f:  # önde başka klasör olabilir
                np.save(f, model[k])
        z.writestr("cikti/README.txt", "baska dosya")
    okuyucu = ZipHaritaOkuyucu(yol)
    assert okuyucu.kimlikler() == sorted(kimlikler[:4])
    assert len(okuyucu) == 4 and "1" in okuyucu and "99" not in okuyucu
    np.testing.assert_array_equal(okuyucu("1"), model["1"])
    assert okuyucu("1").dtype == np.float32
    okuyucu.kapat()


def test_zip_okuyucu_bos_ve_cift_kayit_hata(tmp_path):
    bos = tmp_path / "bos.zip"
    with zipfile.ZipFile(bos, "w") as z:
        z.writestr("baska/1.npy", b"")
    with pytest.raises(ValueError, match="eigencam"):
        ZipHaritaOkuyucu(bos)
    cift = tmp_path / "cift.zip"
    with zipfile.ZipFile(cift, "w") as z:
        z.writestr("a/eigencam/1.npy", b"")
        z.writestr("b/eigencam/1.npy", b"")
    with pytest.raises(ValueError, match="iki kez"):
        ZipHaritaOkuyucu(cift)


def test_model_haritasi_dogrula(veri):
    _, _, model, _ = veri
    m = model_haritasi_dogrula(model["1"], (H, W))
    assert m.dtype == np.float64 and m.sum() == pytest.approx(1.0, abs=1e-6)
    with pytest.raises(ValueError, match="boyutu"):
        model_haritasi_dogrula(model["1"], (H, W + 1))
    with pytest.raises(ValueError, match="toplamı"):
        model_haritasi_dogrula(model["1"] * 2, (H, W))
    bozuk = model["1"].copy(); bozuk[0, 0] = -1e-4
    with pytest.raises(ValueError, match="negatif"):
        model_haritasi_dogrula(bozuk, (H, W))
    bozuk = model["1"].copy(); bozuk[0, 0] = np.nan
    with pytest.raises(ValueError, match="NaN"):
        model_haritasi_dogrula(bozuk, (H, W))


# --- K5-F3: S12 harita_benzerlik tablosu --------------------------------------------------

def test_tablo_s12_bicimi(tablo):
    t, dislanan = tablo
    assert list(t.columns) == S12_BENZERLIK_SUTUNLARI
    assert len(t) == 3 * N and set(t["olcut"]) == {"cc", "sim", "kl"}
    assert dislanan == {}
    assert np.allclose(t["fark"], t["model"] - t["ortalama_harita"])


def test_tablo_degerleri_benzerlik_ile_ayni(veri, tablo):
    _, uzman, model, ortalama = veri
    t, _ = tablo
    g, m, o = uzman["3"], model["3"].astype(np.float64), ortalama["3"]
    c = merkez_haritasi(H, W)
    satir = t[(t["goruntu"] == "3") & (t["olcut"] == "kl")].iloc[0]
    assert satir["model"] == pytest.approx(kl(g, m))
    assert satir["ortalama_harita"] == pytest.approx(kl(g, o))
    assert satir["merkez_harita"] == pytest.approx(kl(g, c))
    satir = t[(t["goruntu"] == "3") & (t["olcut"] == "cc")].iloc[0]
    assert satir["model"] == pytest.approx(cc(g, m))
    satir = t[(t["goruntu"] == "3") & (t["olcut"] == "sim")].iloc[0]
    assert satir["ortalama_harita"] == pytest.approx(sim(g, o))


def test_model_haritasi_olmayan_goruntu_dislanir(veri):
    kimlikler, uzman, model, ortalama = veri
    eksik = {k: v for k, v in model.items() if k not in ("2", "5")}
    t, dislanan = harita_benzerlik_tablosu(kimlikler, uzman, eksik, ortalama)
    assert dislanan == {NEDEN_MODEL_YOK: 2}
    assert set(t["goruntu"]) == set(kimlikler) - {"2", "5"}


def test_bozuk_model_haritasi_hata_verir(veri):
    kimlikler, uzman, model, ortalama = veri
    bozuk = dict(model); bozuk["4"] = model["4"] * 3
    with pytest.raises(ValueError, match="S10"):
        harita_benzerlik_tablosu(kimlikler, uzman, bozuk, ortalama)


# --- H4 testleri ------------------------------------------------------------------------

def test_h4_testleri_bicim_ve_aile(tablo):
    t, _ = tablo
    testler = h4_testleri(t)
    assert list(testler.columns) == TEST_SUTUNLARI
    dogrulayici = testler[testler["aile"] == "dogrulayici"]
    assert list(dogrulayici["hipotez"]) == ["H4-CC", "H4-SIM", "H4-KL"]
    assert set(testler.loc[testler["aile"] == "kesif", "karsilastirma"]) == {"model_vs_merkez_harita"}
    assert (testler["n1"] == N).all()
    assert "p_holm" not in testler.columns  # Holm F5'te, bütün aileye


def test_h4_yon_model_uzmana_daha_benzer(tablo):
    # sentetik model uzmana yakın: CC ve SIM'de model > ortalama, KL'de model < ortalama
    t, _ = tablo
    testler = h4_testleri(t).set_index("hipotez")
    assert testler.loc["H4-CC", "medyan_fark"] > 0 and testler.loc["H4-CC", "p_ham"] < 0.001
    assert testler.loc["H4-SIM", "medyan_fark"] > 0
    assert testler.loc["H4-KL", "medyan_fark"] < 0 and testler.loc["H4-KL", "etki_buyuklugu"] < 0
    assert testler.loc["H4-KL", "daha_iyi"] == "dusuk"


def test_h4_eslesme_goruntu_kimligiyle(tablo):
    # satır sırası karışsa da sonuç değişmez
    t, _ = tablo
    karisik = t.sample(frac=1, random_state=0).reset_index(drop=True)
    pd.testing.assert_frame_equal(h4_testleri(t), h4_testleri(karisik))


def test_betimsel_ozet(tablo):
    t, _ = tablo
    ozet = betimsel_ozet(t)
    assert list(ozet.index) == ["cc", "sim", "kl"]
    assert (ozet["n"] == N).all()
    assert ozet.loc["cc", "model"] == pytest.approx(t[t["olcut"] == "cc"]["model"].median())


# --- K5-G1: öğrenci kıyası ----------------------------------------------------------------

def test_ogrenci_kiyasi_bos_harita_dislanir_ve_sayilir(veri):
    kimlikler, uzman, model, _ = veri
    rng = np.random.default_rng(7)
    ogrenci_haritalari = {k: _leke(rng) for k in kimlikler}

    def ogrenci(k):
        if k in ("6", "9"):
            raise BosGozHaritasi("göz haritası boş (toplam 0)")
        return ogrenci_haritalari[k]

    t, dislanan = ogrenci_kiyasi(kimlikler, uzman, ogrenci, model)
    assert dislanan == {NEDEN_OGRENCI_BOS: 2}
    assert list(t.columns) == ["goruntu", "olcut", "ogrenci", "model", "fark"]
    assert len(t) == 3 * (N - 2) and not {"6", "9"} & set(t["goruntu"])
    satir = t[(t["goruntu"] == "1") & (t["olcut"] == "sim")].iloc[0]
    assert satir["ogrenci"] == pytest.approx(sim(uzman["1"], ogrenci_haritalari["1"]))
    assert satir["fark"] == pytest.approx(satir["model"] - satir["ogrenci"])


def test_ogrenci_kiyasi_baska_hata_yutulmaz(veri):
    kimlikler, uzman, model, _ = veri

    def ogrenci(k):
        raise KeyError(k)  # boş harita dışındaki hatalar görünmeli

    with pytest.raises(KeyError):
        ogrenci_kiyasi(kimlikler, uzman, ogrenci, model)


def test_g1_testleri_kesif(veri):
    kimlikler, uzman, model, _ = veri
    rng = np.random.default_rng(8)
    ogrenci_haritalari = {k: _leke(rng) for k in kimlikler}
    t, _ = ogrenci_kiyasi(kimlikler, uzman, ogrenci_haritalari, model)
    testler = g1_testleri(t)
    assert list(testler["hipotez"]) == ["G1-CC", "G1-SIM", "G1-KL"]
    assert (testler["aile"] == "kesif").all()
    assert (testler["karsilastirma"] == "model_vs_ogrenci").all()
