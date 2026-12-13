"""K5-F1, F2, F4, F5 (src/analysis/s9_analiz.py) — sentetik S9 ve haritalarla."""
import warnings

import numpy as np
import pandas as pd
import pytest

from src.analysis import s9_analiz as s9
from src.analysis.gruplar import (
    DOGRU_GEVSEK,
    DOGRU_KATI,
    NEDEN_D20,
    NEDEN_V6,
    S12_GRUP_SUTUNLARI,
    oranlari_hesapla,
    sentetik_ornek,
)
from src.analysis.istatistik import holm, kume_bootstrap, mann_whitney, wilcoxon_eslesmis

NB = 200  # testlerde hız için; gerçek koşu 1000


def _oranlar(en_cok_ortusen=True):
    tablo, haritalar = sentetik_ornek(en_cok_ortusen=en_cok_ortusen)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        return s9.s9_oranlari(tablo, haritalar)


def _tekrarli_ornek():
    """Görüntü 784 benzeri: bir `dogru` satırı aynı kutuyla iki kez daha (daha düşük ve daha yüksek güvenle)."""
    tablo, haritalar = sentetik_ornek(en_cok_ortusen=True)
    ilk = tablo.index[(tablo["grup"] == "dogru") & (tablo["en_cok_ortusen"] == True)][0]  # noqa: E712
    ek = pd.DataFrame([{**tablo.loc[ilk], "guven": 0.10}, {**tablo.loc[ilk], "guven": 0.99}])
    return pd.concat([tablo, ek], ignore_index=True), haritalar, tablo.loc[ilk, "goruntu"]


@pytest.fixture(scope="module")
def kati():
    return _oranlar(True)


@pytest.fixture(scope="module")
def gevsek():
    return _oranlar(False)


def _h4_dosyasi():
    """K5-F3 h4_benzerlik_testleri.csv biçiminde sahte tablo (3 doğrulayıcı + 3 keşif satırı)."""
    satirlar = []
    for i, (h, olcut) in enumerate([("H4-CC", "cc"), ("H4-SIM", "sim"), ("H4-KL", "kl")]):
        ortak = {"olcut": olcut, "daha_iyi": "yuksek", "test": "wilcoxon_isaretli_sira_eslesmis_cift_yonlu",
                 "istatistik": 10.0 + i, "etki_buyuklugu": -0.5, "medyan_fark": -0.1, "n1": 30, "n2": 30,
                 "n_sifir_fark": 0}
        satirlar.append({"hipotez": h, "aile": "dogrulayici", "karsilastirma": "model_vs_ortalama_harita",
                         "p_ham": [0.01, 0.04, 0.03][i], **ortak})
        satirlar.append({"hipotez": f"{h}-merkez", "aile": "kesif", "karsilastirma": "model_vs_merkez_harita",
                         "p_ham": 1e-9, **ortak})
    return pd.DataFrame(satirlar)


# --- F1 ---------------------------------------------------------------------------------------

def test_grup_dosyasi_s12_surum2_tek_dosya_12_satir(kati, tmp_path):
    yazilan = s9.grup_ozetlerini_yaz(kati, tmp_path, n_bootstrap=NB)
    okunan = pd.read_csv(tmp_path / "goz_orani_gruplar.csv")
    assert list(okunan.columns) == S12_GRUP_SUTUNLARI + ["harita"]  # D-24: harita sonda
    assert len(okunan) == 12
    assert list(okunan["harita"]) == ["uzman"] * 4 + ["ortalama"] * 4 + ["merkez"] * 4
    assert list(okunan["grup"]) == ["dogru", "yanlis_alarm", "kacirilan", "saglikli_rastgele"] * 3
    assert sorted(p.name for p in tmp_path.glob("*.csv")) == sorted(yazilan) == [
        "goz_orani_dis.csv", "goz_orani_dislanma.csv", "goz_orani_gruplar.csv", "goz_orani_gruplar_kunye.csv"]


def test_grup_dosyasi_harita_satirlari_dogru_sutundan(kati, tmp_path):
    s9.grup_ozetlerini_yaz(kati, tmp_path, n_bootstrap=NB)
    t = pd.read_csv(tmp_path / "goz_orani_gruplar.csv").set_index(["harita", "grup"])
    d = kati[kati["dahil"] & (kati["grup"] == "dogru")]
    for harita, sutun in [("uzman", "oran_uzman"), ("ortalama", "oran_ortalama"), ("merkez", "oran_merkez")]:
        assert t.loc[(harita, "dogru"), "n"] == len(d)
        assert t.loc[(harita, "dogru"), "medyan"] == pytest.approx(d[sutun].median())


def test_s9_csv_den_en_cok_ortusen_ana_tanim(tmp_path):
    """S9 sürüm 2: sütun CSV'den 'True'/'False'/boş okunur; ana tanım (V6) kullanılır, sapma yok."""
    from src.analysis.gruplar import s9_oku

    tablo, haritalar = sentetik_ornek(en_cok_ortusen=True)
    tablo.to_csv(tmp_path / "eslesme.csv", index=False)
    okunan = s9_oku(tmp_path / "eslesme.csv")
    with warnings.catch_warnings():
        warnings.simplefilter("error", UserWarning)  # gevşek tanım uyarısı çıkmamalı
        oranlar = s9.s9_oranlari(okunan, haritalar)
    assert s9.dogru_tanimi(oranlar) == DOGRU_KATI and s9.plan_sapmasi(oranlar) == ""
    assert (oranlar["dislanma_nedeni"] == NEDEN_V6).sum() == (tablo["en_cok_ortusen"] == False).sum()  # noqa: E712
    h3 = s9.h3_testi(oranlar, n_bootstrap=NB)["test"]
    assert h3["plan_sapmasi"] == "" and h3["n1"] == int((tablo["en_cok_ortusen"] == True).sum())  # noqa: E712


def test_kunye_gevsekte_v6_sapmasi_katida_bos(kati, gevsek, tmp_path):
    s9.grup_ozetlerini_yaz(kati, tmp_path / "k", n_bootstrap=NB)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        s9.grup_ozetlerini_yaz(gevsek, tmp_path / "g", n_bootstrap=NB)
    k = pd.read_csv(tmp_path / "k" / "goz_orani_gruplar_kunye.csv", keep_default_na=False)
    g = pd.read_csv(tmp_path / "g" / "goz_orani_gruplar_kunye.csv", keep_default_na=False)
    assert len(k) == len(g) == 3
    assert (k["plan_sapmasi"] == "").all() and (k["dogru_tanimi"] == DOGRU_KATI).all()
    assert (g["plan_sapmasi"] == s9.SAPMA_V6).all() and (g["dogru_tanimi"] == DOGRU_GEVSEK).all()
    dis = pd.read_csv(tmp_path / "g" / "goz_orani_dis.csv", keep_default_na=False)
    assert (dis["plan_sapmasi"] == s9.SAPMA_V6).all()


def test_dislanma_sayilari_yaziliyor(kati, tmp_path):
    s9.grup_ozetlerini_yaz(kati, tmp_path, n_bootstrap=NB)
    d = pd.read_csv(tmp_path / "goz_orani_dislanma.csv")
    nedenler = set(d["dislanma_nedeni"])
    assert {NEDEN_D20, NEDEN_V6} <= nedenler
    assert d["n"].sum() == int((~kati["dahil"]).sum())


def test_oranlari_hesapla_ciktisi_olmayan_tablo_reddedilir(kati, tmp_path):
    duz = pd.DataFrame(kati)  # attrs kopyalanır; açıkça sil
    duz.attrs = {}
    with pytest.raises(ValueError, match="oranlari_hesapla"):
        s9.grup_ozetlerini_yaz(duz, tmp_path, n_bootstrap=NB)
    assert not list(tmp_path.glob("*.csv"))  # tanımsız çıktı yazılmaz


# --- V6 uygulama ayrıntısı: aynı kutu tekrarı (test_plani.md §6.1) -----------------------------

def test_ayni_kutu_tekrari_teke_iner_en_yuksek_guven_kalir():
    tablo, haritalar, kimlik = _tekrarli_ornek()
    ham = oranlari_hesapla(tablo, haritalar)
    ayik = s9.tekrarlari_ayikla(ham)
    assert int((ayik["dislanma_nedeni"] == s9.NEDEN_TEKRAR).sum()) == 2
    kalan = ayik[ayik["dahil"] & (ayik["grup"] == "dogru") & (ayik["goruntu"] == kimlik)]
    assert kalan.duplicated(["goruntu", *s9.KUTU_SUTUNLARI]).sum() == 0
    assert 0.99 in set(kalan["guven"]) and 0.10 not in set(kalan["guven"])
    assert int(ayik["dahil"].sum()) == int(ham["dahil"].sum()) - 2
    assert ayik.attrs["dogru_tanimi"] == ham.attrs["dogru_tanimi"]


@pytest.mark.parametrize("grup", ["yanlis_alarm", "kacirilan", "saglikli_rastgele"])
def test_tekrar_ayiklama_butun_gruplarda(kati, grup):
    ilk = kati.index[kati["dahil"] & (kati["grup"] == grup)][0]
    cift = pd.concat([kati, kati.loc[[ilk, ilk]]], ignore_index=True)
    cift.attrs = dict(kati.attrs)
    ayik = s9.tekrarlari_ayikla(cift)
    tekrar = ayik[ayik["dislanma_nedeni"] == s9.NEDEN_TEKRAR]
    assert len(tekrar) == 2 and set(tekrar["grup"]) == {grup}
    kalan = ayik[ayik["dahil"]]
    assert kalan.duplicated(["grup", "goruntu", *s9.KUTU_SUTUNLARI]).sum() == 0


def test_farkli_gruplarda_ayni_kutu_ayiklanmaz(kati):
    ilk = kati.index[kati["dahil"] & (kati["grup"] == "dogru")][0]
    baska = kati.loc[[ilk]].assign(grup="kacirilan", kaynak="tufts_maske", guven=np.nan)
    t = pd.concat([kati, baska], ignore_index=True)
    t.attrs = dict(kati.attrs)
    assert (s9.tekrarlari_ayikla(t)["dislanma_nedeni"] == s9.NEDEN_TEKRAR).sum() == 0


def test_tekrar_dislanmasi_sayiliyor_ve_h3_n1_dusuyor(tmp_path):
    tablo, haritalar, _ = _tekrarli_ornek()
    oranlar = s9.s9_oranlari(tablo, haritalar)
    s9.grup_ozetlerini_yaz(oranlar, tmp_path, n_bootstrap=NB)
    d = pd.read_csv(tmp_path / "goz_orani_dislanma.csv")
    assert d.loc[d["dislanma_nedeni"] == s9.NEDEN_TEKRAR, "n"].tolist() == [2]
    tekrarsiz = s9.s9_oranlari(sentetik_ornek()[0], haritalar)
    assert s9.h3_testi(oranlar, n_bootstrap=NB)["test"]["n1"] == s9.h3_testi(tekrarsiz, n_bootstrap=NB)["test"]["n1"]


def test_ayiklanmamis_tablo_reddedilir(tmp_path):
    tablo, haritalar = sentetik_ornek()
    ham = oranlari_hesapla(tablo, haritalar)
    for fonk in (lambda: s9.grup_ozetlerini_yaz(ham, tmp_path, n_bootstrap=NB),
                 lambda: s9.h3_testi(ham, n_bootstrap=NB), lambda: s9.h4_dis_testi(ham, n_bootstrap=NB)):
        with pytest.raises(ValueError, match="ayıklanmamış"):
            fonk()
    assert not list(tmp_path.glob("*.csv"))


# --- F2: H3 -----------------------------------------------------------------------------------

def test_h3_mann_whitney_ve_bootstrap_ile_ayni(kati):
    sonuc = s9.h3_testi(kati, n_bootstrap=NB)
    d = kati[kati["dahil"] & kati["grup"].isin(["dogru", "yanlis_alarm"])]
    mw = mann_whitney(d.loc[d.grup == "dogru", "oran_uzman"], d.loc[d.grup == "yanlis_alarm", "oran_uzman"])
    bs = kume_bootstrap(d, "oran_uzman", n=NB, grup_sutunu="grup", gruplar=("dogru", "yanlis_alarm"))
    t, a = sonuc["test"], sonuc["ayrinti"]
    assert t["istatistik"] == mw["U"] and t["p_ham"] == mw["p"]
    assert t["etki_buyuklugu"] == mw["r_rank_biserial"]
    assert (t["n1"], t["n2"]) == (mw["n_a"], mw["n_b"])
    assert (a["ci95_alt"], a["ci95_ust"]) == (bs["ga_alt"], bs["ga_ust"])
    assert t["plan_sapmasi"] == ""
    # sentetik haritada doğru dişlerde güçlü leke, yanlış alarmda zayıf
    assert t["etki_buyuklugu"] > 0 and a["ci95_alt"] > 0


def test_h3_gevsekte_plan_sapmasi_ve_daha_cok_dogru(kati, gevsek):
    k = s9.h3_testi(kati, n_bootstrap=NB)["test"]
    g = s9.h3_testi(gevsek, n_bootstrap=NB)["test"]
    assert g["plan_sapmasi"] == s9.SAPMA_V6
    assert g["n1"] > k["n1"]  # V6 ile dışlanan komşu dişler gevşekte girer
    assert g["n2"] == k["n2"]


# --- F4: H4-dis -------------------------------------------------------------------------------

def test_h4_dis_goruntu_medyani_uzerinde_wilcoxon(kati):
    sonuc = s9.h4_dis_testi(kati, n_bootstrap=NB)
    d = kati[kati["dahil"] & (kati["kaynak"] == "model") & kati["grup"].isin(["dogru", "yanlis_alarm"])]
    fark = d["oran_uzman"] - d["oran_ortalama"]
    med = fark.groupby(d["goruntu"]).median()
    w = wilcoxon_eslesmis(med.to_numpy())
    t = sonuc["test"]
    assert t["istatistik"] == w["W"] and t["p_ham"] == w["p"]
    assert t["n1"] == t["n2"] == d["goruntu"].nunique()
    assert sonuc["ayrinti"]["n_dis"] == len(d)
    assert sonuc["ayrinti"]["bootstrap_tahmin"] == pytest.approx(fark.median())


def test_h4_dis_yalnizca_model_satirlari_ve_d20_disi(kati):
    d = s9.h4_dis_verisi(kati)
    assert set(d["kaynak"]) == {"model"}
    assert set(d["grup"]) <= {"dogru", "yanlis_alarm"}
    assert d["dis_fdi"].notna().all()  # D-20 satırı yok


# --- F5 ---------------------------------------------------------------------------------------

def test_testler_s12_sutunlari_aile_ve_holm(kati):
    h3 = s9.h3_testi(kati, n_bootstrap=NB)
    h4d = s9.h4_dis_testi(kati, n_bootstrap=NB)
    testler, ayrinti = s9.testler_tablosu(h3, h4d, _h4_dosyasi())
    assert list(testler.columns) == s9.S12_TEST_SUTUNLARI + ["plan_sapmasi"]
    assert list(testler["hipotez"]) == s9.DOGRULAYICI_AILE
    assert not testler["hipotez"].str.contains("merkez").any()  # keşif aileye girmez
    assert testler["p_holm"].tolist() == holm(testler["p_ham"].tolist())
    assert list(ayrinti["hipotez"]) == s9.DOGRULAYICI_AILE
    assert list(ayrinti.columns) == s9.AYRINTI_SUTUNLARI


def test_testleri_yaz_ve_tekrarlanabilirlik(kati, tmp_path):
    def kos(klasor):
        t, a = s9.testler_tablosu(s9.h3_testi(kati, n_bootstrap=NB), s9.h4_dis_testi(kati, n_bootstrap=NB),
                                  _h4_dosyasi())
        return s9.testleri_yaz(t, a, klasor)
    y1, y2 = kos(tmp_path / "a"), kos(tmp_path / "b")
    for p1, p2 in zip(y1, y2):
        assert p1.read_bytes() == p2.read_bytes()
    assert pd.read_csv(y1[0]).columns.tolist()[:8] == s9.S12_TEST_SUTUNLARI


def test_h4_dosyasinda_eksik_dogrulayici_satir_hata(kati):
    h4 = _h4_dosyasi()
    h4 = h4[h4["hipotez"] != "H4-SIM"]
    with pytest.raises(ValueError, match="doğrulayıcı H4"):
        s9.testler_tablosu(s9.h3_testi(kati, n_bootstrap=NB), s9.h4_dis_testi(kati, n_bootstrap=NB), h4)


def test_nan_p_hata(kati):
    h3 = s9.h3_testi(kati, n_bootstrap=NB)
    h3["test"]["p_ham"] = float("nan")
    with pytest.raises(ValueError, match="NaN"):
        s9.testler_tablosu(h3, s9.h4_dis_testi(kati, n_bootstrap=NB), _h4_dosyasi())


@pytest.mark.parametrize("p, alt, ust, beklenen", [
    (0.01, 0.1, 0.5, False),   # anlamlı, GA 0'ı dışlıyor → uyumlu
    (0.01, -0.1, 0.5, True),   # anlamlı, GA 0'ı içeriyor → çelişki
    (0.30, -0.1, 0.5, False),  # anlamsız, GA 0'ı içeriyor → uyumlu
    (0.30, 0.1, 0.5, True),    # anlamsız, GA 0'ı dışlıyor → çelişki
    (0.01, -0.5, -0.1, False),
])
def test_celiski(p, alt, ust, beklenen):
    assert s9.celiski(p, alt, ust) is beklenen


def test_gevsekte_yalnizca_h3_ve_h4_dis_sapmali(gevsek):
    t, a = s9.testler_tablosu(s9.h3_testi(gevsek, n_bootstrap=NB), s9.h4_dis_testi(gevsek, n_bootstrap=NB),
                              _h4_dosyasi())
    sapmali = dict(zip(t["hipotez"], t["plan_sapmasi"] != ""))
    assert sapmali == {"H3": True, "H4-CC": False, "H4-SIM": False, "H4-KL": False, "H4-dis": True}
    assert np.array_equal(a["plan_sapmasi"].to_numpy(), t["plan_sapmasi"].to_numpy())
