"""K5-F1, F2, F4, F5: S9 ile dört grup göz oranları, H3, H4-dis ve doğrulayıcı aileye Holm.

Önceden kayıtlı plan: results/analiz/test_plani.md (§1, §2 V6–V7, §3). Girdi `gruplar.oranlari_hesapla`
çıktısıdır (S9 + uzman, bir-dışarıda ortalama ve merkez haritasıyla diş bazında göz oranları).

- F1 `grup_ozetlerini_yaz`: S12 sürüm 2 `goz_orani_gruplar.csv` (D-24): `grup, n, medyan, ortalama,
  ci95_alt, ci95_ust, harita`; dört grup × üç harita (`uzman`, `ortalama`, `merkez`) tek dosyada 12 satır.
  S12 sütunları sabit olduğu için `dogru` tanımı ve plan sapması yan dosyada
  (`goz_orani_gruplar_kunye.csv`); dışlama sayıları
  `goz_orani_dislanma.csv`; diş bazında bütün oranlar `goz_orani_dis.csv` (yalnızca sayı ve kimlik, D-17).
- F2 `h3_testi`: `oran_uzman`, `dogru` vs `yanlis_alarm`; çift yönlü Mann–Whitney U + grup medyan farkı
  için görüntü düzeyinde küme bootstrap %95 GA (1000 tekrar, seed 42).
- F4 `h4_dis_testi`: modelin tanı koyduğu dişler (`kaynak=model`, `dogru` + `yanlis_alarm`, dahil olanlar);
  her görüntüde medyan(`oran_uzman − oran_ortalama`), bu görüntü medyanlarında tek örneklem çift yönlü
  Wilcoxon (0'a karşı) + diş düzeyi medyan fark için küme bootstrap %95 GA (D-14).
- F5 `testler_tablosu`: doğrulayıcı aile H3, H4-CC, H4-SIM, H4-KL, H4-dis (H4-CC/SIM/KL K5-F3'ün
  `h4_benzerlik_testleri.csv` dosyasındaki `aile=dogrulayici` satırlarından). Holm yalnızca bu 5 teste;
  keşif testleri aileye girmez. S12 `testler.csv` sütunları + test planının istediği `plan_sapmasi`
  sütunu (test_plani.md başlık notu); ayrıntılar (GA, medyan fark, çelişki) `testler_ayrinti.csv`.

Uygulama ayrıntısı (test_plani.md §6.1, sonuç görülmeden): her grupta aynı görüntüde aynı kutuya düşen birden çok
dahil satır (ör. aynı dişe konmuş birden çok model bulgusu, görüntü 784) teke indirilir; en yüksek güvenli satır
kalır, ötekiler `ayni_kutu_tekrari` nedeniyle dışlanır ve grup başına sayılır. `s9_oranlari` bunu `oranlari_hesapla`'dan
sonra uygular; F1–F4 fonksiyonları ayıklanmamış tabloyu reddeder.

V6: S9'da `en_cok_ortusen` yoksa `dogru` gevşek tanımla kurulur (`gruplar.dislanma_isaretle` uyarır).
Bu dosyadaki her çıktı bunu `plan_sapmasi` olarak taşır. Sütun gelince aynı kod ana tanımı kullanır ve
`plan_sapmasi` boş kalır. `dogru` grubunu kullanan H3 ve H4-dis etkilenir; H4-CC/SIM/KL etkilenmez.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

from src.analysis.gruplar import (
    DOGRU_GEVSEK,
    GRUPLAR,
    ORAN_SUTUNLARI,
    S9_SUTUNLARI,
    S12_GRUP_SUTUNLARI,
    HaritaKaynagi,
    dislanma_ozeti,
    grup_ozeti,
    oranlari_hesapla,
)
from src.analysis.istatistik import ALFA, N_BOOTSTRAP, SEED, holm, kume_bootstrap, mann_whitney, wilcoxon_eslesmis

S12_TEST_SUTUNLARI = ["hipotez", "test", "istatistik", "p_ham", "p_holm", "etki_buyuklugu", "n1", "n2"]
TESTLER_SUTUNLARI = S12_TEST_SUTUNLARI + ["plan_sapmasi"]
AYRINTI_SUTUNLARI = [
    "hipotez", "veri", "etki_turu", "medyan_fark", "bootstrap_buyukluk", "bootstrap_tahmin",
    "ci95_alt", "ci95_ust", "gecersiz_tekrar", "n_goruntu", "n_dis", "n_sifir_fark",
    "h0_reddedildi_holm", "celiski", "dogru_tanimi", "plan_sapmasi",
]
DOGRULAYICI_AILE = ["H3", "H4-CC", "H4-SIM", "H4-KL", "H4-dis"]
H4_HARITA = ["H4-CC", "H4-SIM", "H4-KL"]

GRUP_DOSYASI = "goz_orani_gruplar.csv"
S12_GRUP_SUTUNLARI_V2 = S12_GRUP_SUTUNLARI + ["harita"]  # S12 sürüm 2, D-24
HARITA_ADI = {"oran_uzman": "uzman", "oran_ortalama": "ortalama", "oran_merkez": "merkez"}
KUNYE_SUTUNLARI = ["dosya", "harita", "oran_sutunu", "dogru_tanimi", "plan_sapmasi", "n_bootstrap", "seed"]

SAPMA_V6 = ("V6: S9'da en_cok_ortusen sütunu yok; dogru grubu gevşek tanımla (lezyona değen bütün model "
            "bulguları) kuruldu")

NEDEN_TEKRAR = "ayni_kutu_tekrari"
KUTU_SUTUNLARI = ["kutu_x1", "kutu_y1", "kutu_x2", "kutu_y2"]

TEST_H3 = "mann_whitney_u_cift_yonlu"
TEST_H4_DIS = "wilcoxon_isaretli_sira_tek_orneklem_cift_yonlu_goruntu_medyani"


# --- yardımcılar ---------------------------------------------------------------------------

def dogru_tanimi(oranlar: pd.DataFrame) -> str:
    """`oranlari_hesapla` çıktısının `attrs["dogru_tanimi"]` değeri; yoksa hata (tanımsız çıktı yazılmaz)."""
    tanim = oranlar.attrs.get("dogru_tanimi")
    if not tanim:
        raise ValueError("oranlar `gruplar.oranlari_hesapla` çıktısı olmalı (attrs['dogru_tanimi'] yok)")
    return tanim


def plan_sapmasi(oranlar: pd.DataFrame) -> str:
    """`dogru` gevşek tanımla kurulduysa V6 sapma metni, değilse boş metin."""
    return SAPMA_V6 if dogru_tanimi(oranlar) == DOGRU_GEVSEK else ""


def _dahil(oranlar: pd.DataFrame) -> pd.DataFrame:
    for s in ["dahil", "dislanma_nedeni", *ORAN_SUTUNLARI]:
        if s not in oranlar.columns:
            raise ValueError(f"oranlar tablosunda `{s}` yok (oranlari_hesapla çıktısı olmalı)")
    _ayiklandi_mi(oranlar)
    return oranlar[oranlar["dahil"]]


def _ayiklandi_mi(oranlar: pd.DataFrame) -> None:
    if not oranlar.attrs.get("v6_tekrar_ayiklandi"):
        raise ValueError("oranlar `s9_oranlari` (ya da `tekrarlari_ayikla`) çıktısı olmalı: aynı kutu tekrarları "
                         "ayıklanmamış (test_plani.md §6.1)")


def tekrarlari_ayikla(oranlar: pd.DataFrame) -> pd.DataFrame:
    """Uygulama ayrıntısı (test_plani.md §6.1): **her grupta** aynı görüntüde aynı kutuya düşen dahil satırlardan
    yalnızca biri kalır: en yüksek `guven`li olan (güveni olmayan gruplarda ve eşitlikte tablodaki ilk satır);
    ötekiler `dahil=False`, `dislanma_nedeni=ayni_kutu_tekrari`. Farklı gruplardaki aynı kutu birbirini
    etkilemez. Kopya döndürür; attrs korunur."""
    dogru_tanimi(oranlar)
    t = oranlar.copy()
    aday = t[t["dahil"]]
    sirali = aday.assign(_guven=aday["guven"].astype(float).fillna(-np.inf)).sort_values(
        "_guven", ascending=False, kind="stable")
    tekrar = sirali.index[sirali.duplicated(["grup", "goruntu", *KUTU_SUTUNLARI], keep="first")]
    t.loc[tekrar, "dahil"] = False
    t.loc[tekrar, "dislanma_nedeni"] = NEDEN_TEKRAR
    t.attrs = {**oranlar.attrs, "v6_tekrar_ayiklandi": True}
    return t


def s9_oranlari(tablo: pd.DataFrame, uzman: HaritaKaynagi, ortalama: HaritaKaynagi | None = None,
                merkez_sigma_orani: float = 0.25) -> pd.DataFrame:
    """`gruplar.oranlari_hesapla` + `tekrarlari_ayikla`: F1–F4'ün girdisi."""
    return tekrarlari_ayikla(oranlari_hesapla(tablo, uzman, ortalama, merkez_sigma_orani))


def celiski(p: float, ga_alt: float, ga_ust: float, alfa: float = ALFA) -> bool:
    """Test planı §3 (H3, H4-dis): p < α ama GA 0'ı içeriyor ya da p ≥ α ama GA 0'ı dışlıyor."""
    if any(np.isnan(v) for v in (p, ga_alt, ga_ust)):
        return False
    ga_sifiri_disliyor = ga_alt > 0 or ga_ust < 0
    return bool((p < alfa) != ga_sifiri_disliyor)


# --- F1: dört grup tabloları -----------------------------------------------------------------

def grup_ozetleri(oranlar: pd.DataFrame, n_bootstrap: int = N_BOOTSTRAP, seed: int = SEED) -> pd.DataFrame:
    """S12 sürüm 2 tablosu: uzman, ortalama, merkez için dört grup özeti alt alta (12 satır), sonda `harita`."""
    dogru_tanimi(oranlar)
    _ayiklandi_mi(oranlar)
    parcalar = []
    for s in ORAN_SUTUNLARI:
        ozet = grup_ozeti(oranlar, s, n_bootstrap=n_bootstrap, seed=seed)
        ozet["harita"] = HARITA_ADI[s]
        parcalar.append(ozet)
    return pd.concat(parcalar, ignore_index=True)[S12_GRUP_SUTUNLARI_V2]


def dis_tablosu(oranlar: pd.DataFrame) -> pd.DataFrame:
    """Diş bazında oranlar ve dışlama nedenleri (yalnızca sayı ve kimlik); `dogru_tanimi` sütunu ekli."""
    ek = [s for s in ["en_cok_ortusen"] if s in oranlar.columns]
    sutunlar = S9_SUTUNLARI + ek + ["dahil", "dislanma_nedeni", *ORAN_SUTUNLARI]
    t = oranlar[sutunlar].copy()
    t["dogru_tanimi"] = dogru_tanimi(oranlar)
    t["plan_sapmasi"] = plan_sapmasi(oranlar)
    return t


def grup_ozetlerini_yaz(oranlar: pd.DataFrame, klasor, n_bootstrap: int = N_BOOTSTRAP,
                        seed: int = SEED) -> dict:
    """F1 çıktılarını `klasor`'e yazar; {dosya adı: DataFrame} döndürür.

    S12 dosyası (sürüm 2): goz_orani_gruplar.csv, 12 satır, sonda `harita`.
    Yan dosyalar: goz_orani_gruplar_kunye.csv (harita başına tanım ve plan sapması), goz_orani_dislanma.csv
    (grup × neden sayıları), goz_orani_dis.csv (diş bazında oranlar).
    """
    tanim, sapma = dogru_tanimi(oranlar), plan_sapmasi(oranlar)
    yazilan: dict[str, pd.DataFrame] = {GRUP_DOSYASI: grup_ozetleri(oranlar, n_bootstrap=n_bootstrap, seed=seed)}
    yazilan["goz_orani_gruplar_kunye.csv"] = pd.DataFrame(
        [{"dosya": GRUP_DOSYASI, "harita": HARITA_ADI[s], "oran_sutunu": s, "dogru_tanimi": tanim,
          "plan_sapmasi": sapma, "n_bootstrap": n_bootstrap, "seed": seed} for s in ORAN_SUTUNLARI],
        columns=KUNYE_SUTUNLARI)
    dislanma = dislanma_ozeti(oranlar)
    dislanma["dogru_tanimi"] = tanim
    yazilan["goz_orani_dislanma.csv"] = dislanma
    yazilan["goz_orani_dis.csv"] = dis_tablosu(oranlar)

    klasor = pathlib.Path(klasor)
    klasor.mkdir(parents=True, exist_ok=True)
    for ad, tablo in yazilan.items():
        tablo.to_csv(klasor / ad, index=False)
    return yazilan


# --- F2: H3 ------------------------------------------------------------------------------------

def h3_testi(oranlar: pd.DataFrame, n_bootstrap: int = N_BOOTSTRAP, seed: int = SEED) -> dict:
    """H3: `oran_uzman`, `dogru` vs `yanlis_alarm` (birim diş). Çift yönlü Mann–Whitney U +
    medyan(dogru) − medyan(yanlis_alarm) için görüntü düzeyinde küme bootstrap %95 GA.
    `{"test": S12 satırı (p_holm yok), "ayrinti": ayrıntı satırı}` döndürür."""
    d = _dahil(oranlar)
    d = d[d["grup"].isin(["dogru", "yanlis_alarm"]) & d["oran_uzman"].notna()]
    a = d.loc[d["grup"] == "dogru", "oran_uzman"]
    b = d.loc[d["grup"] == "yanlis_alarm", "oran_uzman"]
    mw = mann_whitney(a, b)
    bs = kume_bootstrap(d, "oran_uzman", kume_sutunu="goruntu", n=n_bootstrap, seed=seed,
                        grup_sutunu="grup", gruplar=("dogru", "yanlis_alarm"))
    sapma = plan_sapmasi(oranlar)
    return {
        "test": {"hipotez": "H3", "test": TEST_H3, "istatistik": mw["U"], "p_ham": mw["p"],
                 "etki_buyuklugu": mw["r_rank_biserial"], "n1": mw["n_a"], "n2": mw["n_b"],
                 "plan_sapmasi": sapma},
        "ayrinti": {"hipotez": "H3", "veri": "oran_uzman; dogru (n1) vs yanlis_alarm (n2); birim diş",
                    "etki_turu": "rank-biserial r (pozitif: dogru büyük)", "medyan_fark": mw["medyan_fark"],
                    "bootstrap_buyukluk": bs["fark_tanimi"], "bootstrap_tahmin": bs["tahmin"],
                    "ci95_alt": bs["ga_alt"], "ci95_ust": bs["ga_ust"], "gecersiz_tekrar": bs["gecersiz_tekrar"],
                    "n_goruntu": bs["n_kume"], "n_dis": bs["n_gozlem"], "n_sifir_fark": np.nan,
                    "dogru_tanimi": dogru_tanimi(oranlar), "plan_sapmasi": sapma},
    }


# --- F4: H4-dis --------------------------------------------------------------------------------

def h4_dis_verisi(oranlar: pd.DataFrame) -> pd.DataFrame:
    """Modelin tanı koyduğu, dahil dişler (`kaynak=model`, `dogru` + `yanlis_alarm`) ve
    `fark = oran_uzman − oran_ortalama`."""
    d = _dahil(oranlar)
    d = d[(d["kaynak"] == "model") & d["grup"].isin(["dogru", "yanlis_alarm"])].copy()
    d["fark"] = d["oran_uzman"] - d["oran_ortalama"]
    return d[d["fark"].notna()]


def h4_dis_testi(oranlar: pd.DataFrame, n_bootstrap: int = N_BOOTSTRAP, seed: int = SEED) -> dict:
    """H4-dis: görüntü başına medyan(oran_uzman − oran_ortalama) üzerinde 0'a karşı çift yönlü Wilcoxon
    (birim görüntü) + diş düzeyi medyan fark için görüntü düzeyinde küme bootstrap %95 GA."""
    d = h4_dis_verisi(oranlar)
    if d.empty:
        raise ValueError("H4-dis için modelin tanı koyduğu dahil diş yok")
    goruntu_medyani = d.groupby("goruntu")["fark"].median()
    w = wilcoxon_eslesmis(goruntu_medyani.to_numpy())
    bs = kume_bootstrap(d, "fark", kume_sutunu="goruntu", n=n_bootstrap, seed=seed)
    sapma = plan_sapmasi(oranlar)
    return {
        "test": {"hipotez": "H4-dis", "test": TEST_H4_DIS, "istatistik": w["W"], "p_ham": w["p"],
                 "etki_buyuklugu": w["r_rank_biserial"], "n1": w["n"], "n2": w["n"], "plan_sapmasi": sapma},
        "ayrinti": {"hipotez": "H4-dis",
                    "veri": "kaynak=model, dogru + yanlis_alarm; görüntü medyanı(oran_uzman − oran_ortalama); "
                            "birim görüntü (n1 = n2 = görüntü)",
                    "etki_turu": "eşleşmiş rank-biserial r (pozitif: uzman oranı büyük)",
                    "medyan_fark": w["medyan_fark"], "bootstrap_buyukluk": "medyan(oran_uzman − oran_ortalama), diş",
                    "bootstrap_tahmin": bs["tahmin"], "ci95_alt": bs["ga_alt"], "ci95_ust": bs["ga_ust"],
                    "gecersiz_tekrar": bs["gecersiz_tekrar"], "n_goruntu": w["n"], "n_dis": bs["n_gozlem"],
                    "n_sifir_fark": w["n_sifir_fark"], "dogru_tanimi": dogru_tanimi(oranlar),
                    "plan_sapmasi": sapma},
    }


# --- F5: doğrulayıcı aile ve Holm ----------------------------------------------------------------

def _h4_harita_satirlari(h4_testler: pd.DataFrame) -> tuple[list[dict], list[dict]]:
    """K5-F3 `h4_benzerlik_testleri.csv`'den yalnızca doğrulayıcı H4-CC/SIM/KL satırları."""
    gerekli = {"hipotez", "aile", "test", "istatistik", "p_ham", "etki_buyuklugu", "medyan_fark", "n1", "n2"}
    eksik = gerekli - set(h4_testler.columns)
    if eksik:
        raise ValueError(f"h4_benzerlik_testleri tablosunda eksik sütun: {sorted(eksik)}")
    d = h4_testler[h4_testler["aile"] == "dogrulayici"]
    if sorted(d["hipotez"]) != sorted(H4_HARITA):
        raise ValueError(f"doğrulayıcı H4 satırları tam olarak {H4_HARITA} olmalı, bulunan: {list(d['hipotez'])}")
    testler, ayrintilar = [], []
    for _, r in d.set_index("hipotez").loc[H4_HARITA].reset_index().iterrows():
        testler.append({"hipotez": r["hipotez"], "test": r["test"], "istatistik": r["istatistik"],
                        "p_ham": r["p_ham"], "etki_buyuklugu": r["etki_buyuklugu"], "n1": r["n1"], "n2": r["n2"],
                        "plan_sapmasi": ""})
        ayrintilar.append({"hipotez": r["hipotez"],
                           "veri": f"{r.get('olcut', '')}: model↔uzman vs ortalama↔uzman; birim görüntü "
                                   "(h4_benzerlik_testleri.csv, K5-F3)",
                           "etki_turu": "eşleşmiş rank-biserial r (pozitif: model değeri büyük)",
                           "medyan_fark": r["medyan_fark"], "bootstrap_buyukluk": "", "bootstrap_tahmin": np.nan,
                           "ci95_alt": np.nan, "ci95_ust": np.nan, "gecersiz_tekrar": np.nan,
                           "n_goruntu": r["n1"], "n_dis": np.nan, "n_sifir_fark": r.get("n_sifir_fark", np.nan),
                           "dogru_tanimi": "", "plan_sapmasi": ""})
    return testler, ayrintilar


def testler_tablosu(h3: dict, h4_dis: dict, h4_testler: pd.DataFrame,
                    alfa: float = ALFA) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Doğrulayıcı aile (H3, H4-CC, H4-SIM, H4-KL, H4-dis) için Holm; `(testler, ayrinti)` döndürür.
    `testler`: S12 sütunları + `plan_sapmasi`. Keşif testleri (merkez, G1) bu tabloya girmez."""
    h4_test, h4_ayr = _h4_harita_satirlari(h4_testler)
    testler = pd.DataFrame([h3["test"], *h4_test, h4_dis["test"]])
    ayrinti = pd.DataFrame([h3["ayrinti"], *h4_ayr, h4_dis["ayrinti"]])
    if list(testler["hipotez"]) != DOGRULAYICI_AILE:
        raise ValueError(f"aile sırası {DOGRULAYICI_AILE} olmalı: {list(testler['hipotez'])}")
    p = testler["p_ham"].astype(float)
    if p.isna().any():
        raise ValueError(f"p değeri NaN olan test var: {list(testler.loc[p.isna(), 'hipotez'])}")
    testler["p_holm"] = holm(p.to_list())
    ayrinti["h0_reddedildi_holm"] = (testler["p_holm"] < alfa).to_numpy()
    ayrinti["celiski"] = [celiski(ph, lo, hi, alfa) if h in ("H3", "H4-dis") else False
                          for h, ph, lo, hi in zip(testler["hipotez"], testler["p_holm"],
                                                   ayrinti["ci95_alt"], ayrinti["ci95_ust"])]
    return testler[TESTLER_SUTUNLARI], ayrinti[AYRINTI_SUTUNLARI]


def testleri_yaz(testler: pd.DataFrame, ayrinti: pd.DataFrame, klasor) -> list[pathlib.Path]:
    """`testler.csv` (S12 + plan_sapmasi) ve `testler_ayrinti.csv` yazar."""
    klasor = pathlib.Path(klasor)
    klasor.mkdir(parents=True, exist_ok=True)
    yollar = [klasor / "testler.csv", klasor / "testler_ayrinti.csv"]
    testler.to_csv(yollar[0], index=False)
    ayrinti.to_csv(yollar[1], index=False)
    return yollar


__all__ = [
    "AYRINTI_SUTUNLARI", "DOGRULAYICI_AILE", "GRUP_DOSYASI", "GRUPLAR", "SAPMA_V6", "S12_GRUP_SUTUNLARI_V2",
    "S12_TEST_SUTUNLARI",
    "TESTLER_SUTUNLARI", "celiski", "dis_tablosu", "dogru_tanimi", "grup_ozetleri", "grup_ozetlerini_yaz",
    "h3_testi", "h4_dis_testi", "h4_dis_verisi", "plan_sapmasi", "s9_oranlari", "tekrarlari_ayikla",
    "testler_tablosu", "testleri_yaz",
]
