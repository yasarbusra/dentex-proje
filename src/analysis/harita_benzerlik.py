"""K5-F3 (H4 harita benzerliği) ve K5-G1 (öğrenci kıyası, keşif) — test planı §3, §4, V1–V3.

Kural: G = uzman göz haritası (referans, ilk argüman), M = model dikkat haritası ya da taban harita.
Ölçütler `benzerlik.py`'den (CC, SIM, KL; KL'de ε = 2.2e-16, test planı §6). Birim görüntüdür.

- S10 okuma: `ZipHaritaOkuyucu` — `<KOK>/outputs/dikkat_eigencam_tufts.zip` içindeki `eigencam/<kimlik>.npy`
  dosyalarını arşivi açmadan okur. `model_haritasi_dogrula` S10 sözleşmesini denetler (boyut = röntgen
  boyutu, negatif değer yok, sonlu, toplam 1); bozuksa hata verir (sözleşme ihlali sessizce düzeltilmez).
- `harita_benzerlik_tablosu`: S12 `harita_benzerlik.csv` (`goruntu, olcut, model, ortalama_harita,
  merkez_harita, fark`), görüntü × ölçüt başına bir satır; `fark = model − ortalama_harita`
  (KL'de negatif fark = model daha benzer).
- `h4_testleri`: doğrulayıcı H4-CC/SIM/KL (model↔uzman vs ortalama↔uzman, eşleşmiş çift yönlü Wilcoxon)
  + keşif olarak merkez haritasıyla aynı kıyas. Yalnızca HAM p; Holm, bütün aile (H3, H4-dis) gelince
  K5-F5'te `holm` ile uygulanır.
- `ogrenci_kiyasi` / `g1_testleri`: K5-G1 keşif analizi (V2). Öğrenci↔uzman ile model↔uzman. Boş öğrenci
  haritası (`BosGozHaritasi`) V3'e göre dışlanır ve sayılır; yerine harita konmaz. Sonuç "tek bir
  gözlemcinin uzmanla uyumu" olarak raporlanır.
"""
from __future__ import annotations

import collections
import io
import re
import zipfile
from collections.abc import Callable, Iterable, Mapping

import numpy as np
import pandas as pd

from src.analysis.benzerlik import cc, kl, sim
from src.analysis.istatistik import wilcoxon_eslesmis
from src.analysis.taban import merkez_haritasi
from src.tufts.yukle import BosGozHaritasi

OLCUTLER = ("cc", "sim", "kl")
OLCUT_FONK = {"cc": cc, "sim": sim, "kl": kl}
DAHA_IYI = {"cc": "yuksek", "sim": "yuksek", "kl": "dusuk"}
S12_BENZERLIK_SUTUNLARI = ["goruntu", "olcut", "model", "ortalama_harita", "merkez_harita", "fark"]
H4_HIPOTEZ = {"cc": "H4-CC", "sim": "H4-SIM", "kl": "H4-KL"}
TEST_SUTUNLARI = ["hipotez", "aile", "karsilastirma", "olcut", "daha_iyi", "test", "istatistik", "p_ham",
                  "etki_buyuklugu", "medyan_fark", "n1", "n2", "n_sifir_fark"]
G1_SUTUNLARI = ["goruntu", "olcut", "ogrenci", "model", "fark"]

NEDEN_MODEL_YOK = "model_haritasi_yok"
NEDEN_OGRENCI_BOS = "ogrenci_haritasi_bos_V3"

HaritaKaynagi = Mapping[str, np.ndarray] | Callable[[str], np.ndarray]


def _getir(kaynak: HaritaKaynagi, kimlik: str) -> np.ndarray:
    return kaynak(kimlik) if callable(kaynak) else kaynak[kimlik]


def _var_mi(kaynak, kimlik: str) -> bool:
    if isinstance(kaynak, Mapping):
        return kimlik in kaynak
    if hasattr(kaynak, "__contains__"):
        return kimlik in kaynak
    return True


# --- S10 okuma ve denetim -------------------------------------------------------------

class ZipHaritaOkuyucu:
    """Zip arşivindeki `<klasor>/<kimlik>.npy` dosyalarını açmadan okur (S10, K2-I teslimi).

    Arşivde klasörün önünde başka yol parçası olabilir (ör. `cikti/eigencam/12.npy`); yalnızca son
    `<klasor>/<ad>.npy` kısmına bakılır. Aynı kimlik iki kez varsa hata verir.
    Kullanım: `okuyucu = ZipHaritaOkuyucu(drive_kok() / "outputs" / "dikkat_eigencam_tufts.zip")`,
    `okuyucu("12")`, `"12" in okuyucu`, `okuyucu.kimlikler()`.
    """

    def __init__(self, yol, klasor: str = "eigencam"):
        self.yol = yol
        self._zip = zipfile.ZipFile(yol)
        desen = re.compile(rf"(?:^|/){re.escape(klasor)}/([^/]+)\.npy$")
        self._adlar: dict[str, str] = {}
        for ad in self._zip.namelist():
            m = desen.search(ad)
            if not m:
                continue
            kimlik = m.group(1)
            if kimlik in self._adlar:
                raise ValueError(f"arşivde {kimlik}.npy iki kez var: {self._adlar[kimlik]}, {ad}")
            self._adlar[kimlik] = ad
        if not self._adlar:
            raise ValueError(f"arşivde '{klasor}/<kimlik>.npy' biçiminde dosya yok: {yol}")

    def kimlikler(self) -> list[str]:
        return sorted(self._adlar)

    def __contains__(self, kimlik) -> bool:
        return str(kimlik) in self._adlar

    def __len__(self) -> int:
        return len(self._adlar)

    def __call__(self, kimlik: str) -> np.ndarray:
        return np.load(io.BytesIO(self._zip.read(self._adlar[str(kimlik)])), allow_pickle=False)

    def kapat(self) -> None:
        self._zip.close()


def model_haritasi_dogrula(harita: np.ndarray, beklenen_boyut: tuple[int, int], tol: float = 1e-3,
                           kimlik: str = "?") -> np.ndarray:
    """S10 sözleşmesi: HxW = röntgen boyutu, sonlu, negatif yok, toplamı 1 (float32 için tol=1e-3).
    Geçerse float64 döner; geçmezse ValueError (K2'ye bildirilecek bir sözleşme ihlali)."""
    h = np.asarray(harita)
    if h.shape != tuple(beklenen_boyut):
        raise ValueError(f"{kimlik}: model haritası boyutu {h.shape} ≠ röntgen {tuple(beklenen_boyut)} (S10)")
    h = h.astype(np.float64)
    if not np.isfinite(h).all():
        raise ValueError(f"{kimlik}: model haritasında NaN/sonsuz değer var (S10)")
    if (h < 0).any():
        raise ValueError(f"{kimlik}: model haritasında negatif değer var (S10)")
    toplam = h.sum()
    if abs(toplam - 1.0) > tol:
        raise ValueError(f"{kimlik}: model haritasının toplamı {toplam:.6f}, 1 olmalı (S10)")
    return h


# --- K5-F3: H4 harita benzerliği --------------------------------------------------------

def harita_benzerlik_tablosu(
    kimlikler: Iterable[str],
    uzman: HaritaKaynagi,
    model: HaritaKaynagi,
    ortalama: HaritaKaynagi,
    merkez_sigma_orani: float = 0.25,
) -> tuple[pd.DataFrame, collections.Counter]:
    """S12 `harita_benzerlik.csv` tablosu ve dışlama sayıları.

    Her görüntü için CC/SIM/KL: model↔uzman (`model`), ortalama↔uzman (`ortalama_harita`),
    merkez↔uzman (`merkez_harita`); `fark = model − ortalama_harita`.
    Model haritası olmayan görüntü dışlanır ve sayılır. Model haritası S10'a uymuyorsa hata verir.
    """
    satirlar, dislanan = [], collections.Counter()
    merkezler: dict[tuple[int, int], np.ndarray] = {}
    for k in kimlikler:
        k = str(k)
        if not _var_mi(model, k):
            dislanan[NEDEN_MODEL_YOK] += 1
            continue
        g = _getir(uzman, k)
        m = model_haritasi_dogrula(_getir(model, k), g.shape, kimlik=k)
        o = _getir(ortalama, k)
        if g.shape not in merkezler:
            merkezler[g.shape] = merkez_haritasi(*g.shape, sigma_orani=merkez_sigma_orani)
        c = merkezler[g.shape]
        for olcut in OLCUTLER:
            f = OLCUT_FONK[olcut]
            deger_model, deger_ort = f(g, m), f(g, o)
            satirlar.append({"goruntu": k, "olcut": olcut, "model": deger_model, "ortalama_harita": deger_ort,
                             "merkez_harita": f(g, c), "fark": deger_model - deger_ort})
    return pd.DataFrame(satirlar, columns=S12_BENZERLIK_SUTUNLARI), dislanan


def _genis(tablo: pd.DataFrame, olcut: str, sutunlar: list[str]) -> pd.DataFrame:
    """Bir ölçütün satırları, görüntü sırası sabit (eşleşme görüntü kimliğiyle)."""
    return tablo[tablo["olcut"] == olcut].set_index("goruntu")[sutunlar].sort_index()


def _test_satiri(hipotez, aile, karsilastirma, olcut, x, y) -> dict:
    w = wilcoxon_eslesmis(x, y)
    return {"hipotez": hipotez, "aile": aile, "karsilastirma": karsilastirma, "olcut": olcut,
            "daha_iyi": DAHA_IYI[olcut], "test": "wilcoxon_isaretli_sira_eslesmis_cift_yonlu",
            "istatistik": w["W"], "p_ham": w["p"], "etki_buyuklugu": w["r_rank_biserial"],
            "medyan_fark": w["medyan_fark"], "n1": w["n"], "n2": w["n"], "n_sifir_fark": w["n_sifir_fark"]}


def h4_testleri(tablo: pd.DataFrame) -> pd.DataFrame:
    """H4-CC/SIM/KL (doğrulayıcı): model↔uzman vs ortalama↔uzman, eşleşmiş çift yönlü Wilcoxon.
    Keşif: model↔uzman vs merkez↔uzman (test planı §4 madde 2). Holm YOK (K5-F5'te bütün aileye).
    `medyan_fark` = medyan(model − karşılaştırma); KL'de negatif = model daha benzer.
    `etki_buyuklugu` = eşleşmiş rank-biserial r (pozitif: model değeri büyük)."""
    satirlar = []
    for olcut in OLCUTLER:
        d = _genis(tablo, olcut, ["model", "ortalama_harita", "merkez_harita"])
        satirlar.append(_test_satiri(H4_HIPOTEZ[olcut], "dogrulayici", "model_vs_ortalama_harita", olcut,
                                     d["model"], d["ortalama_harita"]))
    for olcut in OLCUTLER:
        d = _genis(tablo, olcut, ["model", "merkez_harita"])
        satirlar.append(_test_satiri(f"{H4_HIPOTEZ[olcut]}-merkez", "kesif", "model_vs_merkez_harita", olcut,
                                     d["model"], d["merkez_harita"]))
    return pd.DataFrame(satirlar, columns=TEST_SUTUNLARI)


def betimsel_ozet(tablo: pd.DataFrame) -> pd.DataFrame:
    """Ölçüt başına model, ortalama ve merkez değerlerinin ve farkın medyanı ve n'i."""
    return (tablo.groupby("olcut")[["model", "ortalama_harita", "merkez_harita", "fark"]]
            .median().assign(n=tablo.groupby("olcut").size()).reindex(list(OLCUTLER)))


# --- K5-G1: öğrenci kıyası (keşif, V2) ----------------------------------------------------

def ogrenci_kiyasi(
    kimlikler: Iterable[str],
    uzman: HaritaKaynagi,
    ogrenci: HaritaKaynagi,
    model: HaritaKaynagi,
    bos_hata: tuple[type[Exception], ...] = (BosGozHaritasi,),
) -> tuple[pd.DataFrame, collections.Counter]:
    """Her görüntü için CC/SIM/KL: öğrenci↔uzman (`ogrenci`) ve model↔uzman (`model`);
    `fark = model − ogrenci`. Boş öğrenci haritası (V3) ve model haritası olmayan görüntü dışlanır,
    sayıları döner. Tek bir öğrenciye ait veri: sonuç bir grubu temsil etmez (V2)."""
    satirlar, dislanan = [], collections.Counter()
    for k in kimlikler:
        k = str(k)
        if not _var_mi(model, k):
            dislanan[NEDEN_MODEL_YOK] += 1
            continue
        try:
            s = _getir(ogrenci, k)
        except bos_hata:
            dislanan[NEDEN_OGRENCI_BOS] += 1
            continue
        g = _getir(uzman, k)
        m = model_haritasi_dogrula(_getir(model, k), g.shape, kimlik=k)
        if s.shape != g.shape:
            raise ValueError(f"{k}: öğrenci haritası boyutu {s.shape} ≠ uzman {g.shape}")
        for olcut in OLCUTLER:
            f = OLCUT_FONK[olcut]
            deger_ogr, deger_model = f(g, s), f(g, m)
            satirlar.append({"goruntu": k, "olcut": olcut, "ogrenci": deger_ogr, "model": deger_model,
                             "fark": deger_model - deger_ogr})
    return pd.DataFrame(satirlar, columns=G1_SUTUNLARI), dislanan


def g1_testleri(tablo: pd.DataFrame) -> pd.DataFrame:
    """Keşif Wilcoxon (eşleşmiş, çift yönlü): model↔uzman vs öğrenci↔uzman. Holm ailesine girmez."""
    satirlar = []
    for olcut in OLCUTLER:
        d = _genis(tablo, olcut, ["model", "ogrenci"])
        satirlar.append(_test_satiri(f"G1-{olcut.upper()}", "kesif", "model_vs_ogrenci", olcut,
                                     d["model"], d["ogrenci"]))
    return pd.DataFrame(satirlar, columns=TEST_SUTUNLARI)
