"""K5-C1/C3: S9 eşleşme tablosundan dört grup için diş bazında göz oranları ve özetleri.

Girdi  : S9 `results/tufts/eslesme.csv` (docs/ARAYUZLER.md):
         goruntu, grup, dentex_tani, dis_fdi, kutu_x1, kutu_y1, kutu_x2, kutu_y2, guven, kaynak
         + isteğe bağlı `en_cok_ortusen` (K5 önerisi, BULGULAR 2026-12-07; K6 onayı bekleniyor).
Çıktı  : her satır için oran_uzman, oran_ortalama, oran_merkez (oranlari_hesapla);
         S12 `goz_orani_gruplar.csv` sütunlarıyla grup özeti (grup_ozeti);
         grup başına kutu grafiği (kutu_grafigi).

Önceden kayıtlı kararlar (results/analiz/test_plani.md):
- V6: `dogru` grubuna lezyon başına yalnızca en çok örtüşen diş girer (`en_cok_ortusen`).
  Sütun yoksa bütün `dogru` satırları alınır (gevşek tanım); bu bir PLAN SAPMASIDIR, uyarı verilir
  ve tablonun `attrs["dogru_tanimi"]` alanına yazılır.
- V7a / D-20: `kaynak=model` ve `dis_fdi` boş → diş kutusu yok, dışlanır.
- V7b: Kutu görüntünün tamamen dışında (`goz_orani` → nan) → dışlanır.
- V7c: `kaynak=tufts_maske` ve `dis_fdi` boş → lezyon hiçbir dişe değmiyor, dışlanır.
- V4: Görüntü numarasına göre dışlama yok. V5: ham harita, eşikleme yok.
Dışlanan satırlar silinmez: `dahil=False` ve `dislanma_nedeni` ile tabloda kalır, sayıları
`dislanma_ozeti` ile raporlanır.
"""
from __future__ import annotations

import warnings
from collections.abc import Callable, Mapping

import numpy as np
import pandas as pd

from src.analysis.goz_orani import goz_orani
from src.analysis.istatistik import N_BOOTSTRAP, SEED, kume_bootstrap
from src.analysis.taban import merkez_haritasi, normalize

S9_SUTUNLARI = [
    "goruntu", "grup", "dentex_tani", "dis_fdi",
    "kutu_x1", "kutu_y1", "kutu_x2", "kutu_y2", "guven", "kaynak",
]
GRUPLAR = ["dogru", "yanlis_alarm", "kacirilan", "saglikli_rastgele"]
KAYNAKLAR = {"model", "tufts_maske"}
S12_GRUP_SUTUNLARI = ["grup", "n", "medyan", "ortalama", "ci95_alt", "ci95_ust"]
ORAN_SUTUNLARI = ["oran_uzman", "oran_ortalama", "oran_merkez"]

# dislanma_nedeni değerleri
NEDEN_D20 = "dis_kutusu_yok_D20"
NEDEN_V7C = "dise_degmeyen_lezyon_V7c"
NEDEN_V6 = "en_cok_ortusen_degil_V6"
NEDEN_V7B = "kutu_goruntu_disinda_V7b"

DOGRU_KATI = "en_cok_ortusen (V6)"
DOGRU_GEVSEK = "gevsek: en_cok_ortusen sutunu yok (V6 plan sapmasi)"

_DOGRU_DEGERLER = {"true", "1", "1.0", "evet", "dogru", "doğru"}
_YANLIS_DEGERLER = {"false", "0", "0.0", "hayir", "hayır", "yanlis", "yanlış"}

HaritaKaynagi = Mapping[str, np.ndarray] | Callable[[str], np.ndarray]


def s9_oku(yol) -> pd.DataFrame:
    """S9 CSV'sini okur; `goruntu` metin olarak kalır (ör. '0449' sayıya dönüşmesin)."""
    return pd.read_csv(yol, dtype={"goruntu": str})


def _bool_coz(deger) -> bool | None:
    if isinstance(deger, (bool, np.bool_)):
        return bool(deger)
    if deger is None or (isinstance(deger, float) and np.isnan(deger)):
        return None
    metin = str(deger).strip().lower()
    if metin in _DOGRU_DEGERLER:
        return True
    if metin in _YANLIS_DEGERLER:
        return False
    return None


def _bos_mu(seri: pd.Series) -> pd.Series:
    return seri.isna() | (seri.astype(str).str.strip() == "")


def _getir(kaynak: HaritaKaynagi, kimlik: str) -> np.ndarray:
    return kaynak(kimlik) if callable(kaynak) else kaynak[kimlik]


def birdisarida_getirici(uzman: HaritaKaynagi, kimlikler) -> Callable[[str], np.ndarray]:
    """Bir-dışarıda ortalama haritayı bellek dostu üretir: toplam bir kez, her görüntü için
    normalize((toplam − kendisi) / (N − 1)). `taban.ortalama_harita_birdisarida` ile aynı sonuç,
    ama N haritayı aynı anda tutmaz (1000 × 1615 × 840 float64 ≈ 10.8 GB olurdu).
    `kimlikler`: ortalamaya giren bütün göz haritaları (Tufts'ta `tufts_listele()`; V3'e göre
    boş harita veren görüntüler çağıran tarafından çıkarılır)."""
    kimlikler = [str(k) for k in kimlikler]
    if len(kimlikler) < 2:
        raise ValueError("en az 2 harita gerekir")
    toplam = None
    for k in kimlikler:
        h = _getir(uzman, k)
        toplam = h.astype(np.float64).copy() if toplam is None else toplam + h
    n = len(kimlikler)
    kume = set(kimlikler)

    def getir(kimlik: str) -> np.ndarray:
        if kimlik not in kume:
            raise KeyError(f"{kimlik} ortalamaya giren haritalar arasında değil")
        return normalize((toplam - _getir(uzman, kimlik)) / (n - 1))

    return getir


def _dogrula(tablo: pd.DataFrame) -> None:
    eksik = [s for s in S9_SUTUNLARI if s not in tablo.columns]
    if eksik:
        raise ValueError(f"S9 tablosunda eksik sütun: {eksik}")
    bilinmeyen = set(tablo["grup"].dropna().unique()) - set(GRUPLAR)
    if bilinmeyen or tablo["grup"].isna().any():
        raise ValueError(f"bilinmeyen ya da boş grup değeri: {sorted(map(str, bilinmeyen))}")
    bilinmeyen = set(tablo["kaynak"].dropna().unique()) - KAYNAKLAR
    if bilinmeyen or tablo["kaynak"].isna().any():
        raise ValueError(f"bilinmeyen ya da boş kaynak değeri: {sorted(map(str, bilinmeyen))}")


def dislanma_isaretle(tablo: pd.DataFrame) -> pd.DataFrame:
    """Haritaya bakmadan uygulanan kurallar (V6, V7a, V7c). `dahil`, `dislanma_nedeni` ekler.
    `en_cok_ortusen` yoksa uyarı verir; tanım `attrs["dogru_tanimi"]`'na yazılır."""
    _dogrula(tablo)
    t = tablo.copy()
    t["goruntu"] = t["goruntu"].astype(str)
    neden = pd.Series("", index=t.index, dtype=object)

    fdi_bos = _bos_mu(t["dis_fdi"])
    neden.loc[fdi_bos & (t["kaynak"] == "model")] = NEDEN_D20
    neden.loc[fdi_bos & (t["kaynak"] == "tufts_maske")] = NEDEN_V7C

    dogru = t["grup"] == "dogru"
    if "en_cok_ortusen" in t.columns:
        cozulen = t.loc[dogru, "en_cok_ortusen"].map(_bool_coz)
        belirsiz = cozulen.isna()
        if belirsiz.any():
            ornek = t.loc[cozulen[belirsiz].index, "en_cok_ortusen"].head(3).tolist()
            raise ValueError(
                f"`dogru` satırlarında en_cok_ortusen çözülemedi ({int(belirsiz.sum())} satır, ör. {ornek})"
            )
        degil = cozulen.index[~cozulen.astype(bool)]
        neden.loc[degil.intersection(neden.index[neden == ""])] = NEDEN_V6
        t.attrs["dogru_tanimi"] = DOGRU_KATI
    else:
        warnings.warn(
            "S9'da `en_cok_ortusen` sütunu yok: `dogru` grubu gevşek tanımla (lezyonun değdiği "
            "bütün dişler) kuruldu. Bu, test_plani.md V6'ya göre plan sapmasıdır; H3 için "
            "sütun beklenmeli ya da sapma testler.csv'de işaretlenmeli.",
            UserWarning,
            stacklevel=2,
        )
        t.attrs["dogru_tanimi"] = DOGRU_GEVSEK

    t["dislanma_nedeni"] = neden
    t["dahil"] = neden == ""
    return t


def oranlari_hesapla(
    tablo: pd.DataFrame,
    uzman: HaritaKaynagi,
    ortalama: HaritaKaynagi | None = None,
    merkez_sigma_orani: float = 0.25,
) -> pd.DataFrame:
    """S9 tablosunun her dahil satırı için `oran_uzman`, `oran_ortalama`, `oran_merkez`.

    uzman, ortalama: {kimlik: HxW harita} sözlüğü ya da kimlik → harita fonksiyonu
      (Colab'da `goz_haritasi_yukle` ve `birdisarida_getirici(...)`). Haritaların toplamı 1.
    ortalama=None ise yalnızca tablodaki görüntülerden bir-dışarıda ortalama kurulur (prova/test
      içindir; gerçek analizde bütün Tufts haritalarıyla kurulmuş getirici verilmeli).
    Merkez haritası her görüntü boyutu için bir kez hesaplanır.
    Dışlanan satırların oranları NaN kalır. Kutu görüntü dışındaysa (V7b) satır dışlanır.
    """
    t = dislanma_isaretle(tablo)
    for s in ORAN_SUTUNLARI:
        t[s] = np.nan

    if ortalama is None:
        ortalama = birdisarida_getirici(uzman, sorted(t["goruntu"].unique()))

    merkezler: dict[tuple[int, int], np.ndarray] = {}
    kutu_sutunlari = ["kutu_x1", "kutu_y1", "kutu_x2", "kutu_y2"]
    for kimlik, satirlar in t[t["dahil"]].groupby("goruntu", sort=True):
        h_uzman = _getir(uzman, kimlik)
        h_ort = _getir(ortalama, kimlik)
        if h_ort.shape != h_uzman.shape:
            raise ValueError(f"{kimlik}: ortalama harita boyutu {h_ort.shape} ≠ uzman {h_uzman.shape}")
        if h_uzman.shape not in merkezler:
            merkezler[h_uzman.shape] = merkez_haritasi(*h_uzman.shape, sigma_orani=merkez_sigma_orani)
        h_merkez = merkezler[h_uzman.shape]
        for idx, kutu in zip(satirlar.index, satirlar[kutu_sutunlari].to_numpy(dtype=float)):
            t.at[idx, "oran_uzman"] = goz_orani(h_uzman, kutu)
            t.at[idx, "oran_ortalama"] = goz_orani(h_ort, kutu)
            t.at[idx, "oran_merkez"] = goz_orani(h_merkez, kutu)

    disarida = t["dahil"] & t["oran_uzman"].isna()
    t.loc[disarida, "dislanma_nedeni"] = NEDEN_V7B
    t.loc[disarida, "dahil"] = False
    return t


def dislanma_ozeti(oranlar: pd.DataFrame) -> pd.DataFrame:
    """Grup × dışlanma nedeni sayıları (V7: her dışlamanın sayısı grup başına raporlanır)."""
    d = oranlar[~oranlar["dahil"]]
    ozet = d.groupby(["grup", "dislanma_nedeni"]).size().rename("n").reset_index()
    return ozet.sort_values(["grup", "dislanma_nedeni"], key=_grup_sirasi).reset_index(drop=True)


def _grup_sirasi(seri: pd.Series) -> pd.Series:
    if seri.name == "grup":
        return seri.map({g: i for i, g in enumerate(GRUPLAR)})
    return seri


def grup_ozeti(
    oranlar: pd.DataFrame,
    oran_sutunu: str = "oran_uzman",
    n_bootstrap: int = N_BOOTSTRAP,
    seed: int = SEED,
) -> pd.DataFrame:
    """S12 `goz_orani_gruplar.csv` sütunlarıyla (grup, n, medyan, ortalama, ci95_alt, ci95_ust)
    dört grup özeti. GA: medyan için görüntü düzeyinde küme bootstrap (D-14). Grup boşsa n=0,
    diğerleri NaN. `attrs`: oran_sutunu, dogru_tanimi."""
    if oran_sutunu not in ORAN_SUTUNLARI:
        raise ValueError(f"oran_sutunu şunlardan biri olmalı: {ORAN_SUTUNLARI}")
    if oranlar.attrs.get("dogru_tanimi") == DOGRU_GEVSEK:
        warnings.warn("`dogru` grubu gevşek tanımla kuruldu (V6 plan sapması); özet bunu taşıyor.",
                      UserWarning, stacklevel=2)
    satirlar = []
    for g in GRUPLAR:
        v = oranlar[(oranlar["grup"] == g) & oranlar["dahil"]]
        v = v[v[oran_sutunu].notna()]
        if len(v) == 0:
            satirlar.append({"grup": g, "n": 0, "medyan": np.nan, "ortalama": np.nan,
                             "ci95_alt": np.nan, "ci95_ust": np.nan})
            continue
        b = kume_bootstrap(v, oran_sutunu, kume_sutunu="goruntu", n=n_bootstrap, seed=seed)
        satirlar.append({
            "grup": g,
            "n": len(v),
            "medyan": float(v[oran_sutunu].median()),
            "ortalama": float(v[oran_sutunu].mean()),
            "ci95_alt": b["ga_alt"],
            "ci95_ust": b["ga_ust"],
        })
    ozet = pd.DataFrame(satirlar, columns=S12_GRUP_SUTUNLARI)
    ozet.attrs["oran_sutunu"] = oran_sutunu
    ozet.attrs["dogru_tanimi"] = oranlar.attrs.get("dogru_tanimi")
    return ozet


# --- K5-C3: kutu grafiği ------------------------------------------------------

# Kategorik palet (dataviz varsayılan paleti, sıra sabit; doğrulayıcıdan geçti, açık zemin).
# Kontrast uyarısı nedeniyle kimlik yalnızca renkle verilmez: lejant + eksen etiketleri.
HARITA_RENKLERI = {"oran_uzman": "#257de0", "oran_ortalama": "#f47230", "oran_merkez": "#00b894"}
HARITA_ADLARI = {"oran_uzman": "Uzman göz haritası", "oran_ortalama": "Ortalama harita (bir-dışarıda)",
                 "oran_merkez": "Merkez haritası"}
GRUP_ADLARI = {"dogru": "Doğru", "yanlis_alarm": "Yanlış alarm", "kacirilan": "Kaçırılan",
               "saglikli_rastgele": "Rastgele sağlıklı"}
# Grafikte iç kod yerine okunur tanım; CSV'lerdeki `dogru_tanimi` değeri değişmez.
DOGRU_ACIKLAMA = {DOGRU_KATI: "lezyonla en çok örtüşen diş",
                  DOGRU_GEVSEK: "lezyonun değdiği bütün dişler (plan sapması)"}
_MUREKKEP, _IKINCIL, _IZGARA = "#191919", "#666666", "#e5e5e5"


def kutu_grafigi(oranlar: pd.DataFrame, yol=None, baslik: str | None = None, sentetik: bool = False):
    """Dört grup × üç harita (uzman, ortalama, merkez) için göz oranı kutu grafiği.

    y = 1 çizgisi: düzgün (rastgele) bakışta beklenen oran. Grup etiketinin altında dahil diş sayısı.
    sentetik=True ise başlığa ve köşeye "SENTETİK VERİ" yazılır (şablonun gerçek sonuç sanılmaması için).
    Tufts görüntüsü içermez; yalnızca sayıların özeti (D-17'ye uygun).
    `yol` verilirse PNG kaydedilir. Figure nesnesini döndürür.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    d = oranlar[oranlar["dahil"]]
    fig, ax = plt.subplots(figsize=(9, 5.6), dpi=150)
    fig.subplots_adjust(left=0.08, right=0.87, top=0.80, bottom=0.15)
    genislik, aralik = 0.24, 0.03
    for j, sutun in enumerate(ORAN_SUTUNLARI):
        veriler = [d.loc[d["grup"] == g, sutun].dropna().to_numpy() for g in GRUPLAR]
        konumlar = np.arange(len(GRUPLAR)) + (j - 1) * (genislik + aralik)
        dolu = [i for i, v in enumerate(veriler) if len(v)]
        if not dolu:
            continue
        renk = HARITA_RENKLERI[sutun]
        ax.boxplot(
            [veriler[i] for i in dolu],
            positions=konumlar[dolu],
            widths=genislik,
            patch_artist=True,
            boxprops={"facecolor": renk, "edgecolor": renk, "linewidth": 1},
            medianprops={"color": "#ffffff", "linewidth": 2},
            whiskerprops={"color": renk, "linewidth": 1},
            capprops={"color": renk, "linewidth": 1},
            flierprops={"marker": "o", "markersize": 3, "markerfacecolor": renk,
                        "markeredgecolor": "#ffffff", "markeredgewidth": 0.5, "alpha": 0.8},
        )
        ax.plot([], [], marker="s", linestyle="", markersize=9, color=renk, label=HARITA_ADLARI[sutun])

    ax.axhline(1.0, color=_IKINCIL, linewidth=1, linestyle=(0, (4, 3)), zorder=0)
    ax.annotate("oran = 1\nrastgele bakış", xy=(1.0, 1.0), xycoords=("axes fraction", "data"),
                xytext=(6, 0), textcoords="offset points", ha="left", va="center",
                fontsize=8, color=_IKINCIL, annotation_clip=False)

    etiketler = [f"{GRUP_ADLARI[g]}\nn = {int(((d['grup'] == g) & d['oran_uzman'].notna()).sum())}"
                 for g in GRUPLAR]
    ax.set_xticks(np.arange(len(GRUPLAR)), etiketler)
    ax.set_xlim(-0.6, len(GRUPLAR) - 0.4)
    ax.set_ylim(bottom=0)
    ax.set_ylabel("Diş bazında göz oranı", color=_IKINCIL)
    ax.tick_params(colors=_IKINCIL, labelsize=9, length=0)
    ax.yaxis.grid(True, color=_IZGARA, linewidth=0.8)
    ax.set_axisbelow(True)
    for kenar in ("top", "right", "left"):
        ax.spines[kenar].set_visible(False)
    ax.spines["bottom"].set_color(_IZGARA)

    tanim = oranlar.attrs.get("dogru_tanimi")
    alt_baslik = f"Doğru: {DOGRU_ACIKLAMA.get(tanim, tanim)}" if tanim else None
    if alt_baslik and not sentetik:
        alt_baslik = "Tufts dış test · " + alt_baslik
    if baslik is None:
        baslik = "Göz oranı — dört grup, üç harita"
    if sentetik:
        baslik = "SENTETİK VERİ (şablon) — " + baslik
        fig.text(0.99, 0.012, "SENTETİK VERİ — gerçek sonuç değildir", ha="right", va="bottom",
                 fontsize=7, color=_IKINCIL)
    fig.suptitle(baslik, x=0.08, y=0.965, ha="left", va="top", fontsize=12, color=_MUREKKEP)
    if alt_baslik:
        fig.text(0.08, 0.905, alt_baslik, fontsize=8, color=_IKINCIL, va="bottom")
    fig.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.072, 0.9),
               ncol=3, frameon=False, fontsize=8, labelcolor=_IKINCIL, handletextpad=0.3,
               columnspacing=1.2)
    if yol is not None:
        fig.savefig(yol, facecolor="#ffffff")
    return fig


# --- Sentetik örnek (yalnızca testler ve şablon grafik için; gerçek veri değildir) ---------------

def sentetik_ornek(n_goruntu: int = 30, seed: int = SEED, en_cok_ortusen: bool = True):
    """S9 biçiminde sentetik tablo ve {kimlik: uzman haritası} sözlüğü üretir.

    Görüntü 84 × 162 (Tufts 840 × 1615'in 1/10'u); üstte ve altta 16'şar diş kutusu.
    Uzman haritası = zayıf düzgün zemin + lezyonlu dişlerde (dogru, kacirilan) güçlü,
    yanlis_alarm dişlerinde zayıf Gauss lekeleri; saglikli_rastgele dişlerde leke yok.
    Ayrıca kurallar için birer örnek: `dogru` için en çok örtüşmeyen komşu diş (V6),
    diş kutusu olmayan model bulgusu (D-20), dişe değmeyen kaçırılan lezyon (V7c),
    görüntü dışındaki kutu (V7b).
    """
    rng = np.random.default_rng(seed)
    h, w = 84, 162
    dis_w = w / 16
    kutular = [(i * dis_w, 4.0, (i + 1) * dis_w, 40.0) for i in range(16)] + \
              [(i * dis_w, 44.0, (i + 1) * dis_w, 80.0) for i in range(16)]
    fdi = [18 - i if i < 8 else 21 + (i - 8) for i in range(16)] + \
          [48 - i if i < 8 else 31 + (i - 8) for i in range(16)]
    yy, xx = np.mgrid[0:h, 0:w]

    def leke(kutu, guc):
        cx, cy = (kutu[0] + kutu[2]) / 2, (kutu[1] + kutu[3]) / 2
        return guc * np.exp(-(((xx - cx) / 4.0) ** 2 + ((yy - cy) / 8.0) ** 2) / 2)

    satirlar, haritalar = [], {}
    for g in range(n_goruntu):
        kimlik = f"{g + 1:04d}"
        sec = rng.permutation(32)
        roller = {"dogru": sec[:2], "yanlis_alarm": sec[2:3], "kacirilan": sec[3:4],
                  "saglikli_rastgele": sec[4:6]}
        harita = np.full((h, w), 0.2) + rng.random((h, w)) * 0.05
        for i in roller["dogru"]:
            harita += leke(kutular[i], 3.0 + rng.random())
        for i in roller["kacirilan"]:
            harita += leke(kutular[i], 2.0 + rng.random())
        for i in roller["yanlis_alarm"]:
            harita += leke(kutular[i], 0.8 * rng.random())
        haritalar[kimlik] = harita / harita.sum()

        for grup, idxler in roller.items():
            for i in idxler:
                satirlar.append({
                    "goruntu": kimlik, "grup": grup,
                    "dentex_tani": "" if grup == "saglikli_rastgele" else "periapikal_lezyon",
                    "dis_fdi": fdi[i], "kutu_x1": kutular[i][0], "kutu_y1": kutular[i][1],
                    "kutu_x2": kutular[i][2], "kutu_y2": kutular[i][3],
                    "guven": round(float(rng.uniform(0.3, 0.95)), 3) if grup in ("dogru", "yanlis_alarm") else np.nan,
                    "kaynak": "model" if grup in ("dogru", "yanlis_alarm") else "tufts_maske",
                    "en_cok_ortusen": True if grup == "dogru" else np.nan,
                })
        # V6: lezyonun değdiği ama en çok örtüşmediği komşu diş
        komsu = (int(roller["dogru"][0]) + 1) % 32
        satirlar.append({**satirlar[-6], "dis_fdi": fdi[komsu], "kutu_x1": kutular[komsu][0],
                         "kutu_y1": kutular[komsu][1], "kutu_x2": kutular[komsu][2],
                         "kutu_y2": kutular[komsu][3], "en_cok_ortusen": False})

    ilk = satirlar[0]
    satirlar += [
        {**ilk, "grup": "yanlis_alarm", "dis_fdi": np.nan, "en_cok_ortusen": np.nan},          # D-20
        {**ilk, "grup": "kacirilan", "kaynak": "tufts_maske", "dis_fdi": np.nan, "guven": np.nan,
         "en_cok_ortusen": np.nan, "kutu_x1": 0.0, "kutu_y1": 0.0, "kutu_x2": 8.0, "kutu_y2": 3.0},  # V7c
        {**ilk, "grup": "saglikli_rastgele", "kaynak": "tufts_maske", "guven": np.nan, "en_cok_ortusen": np.nan,
         "kutu_x1": w + 10.0, "kutu_y1": 5.0, "kutu_x2": w + 20.0, "kutu_y2": 30.0},        # V7b
    ]
    tablo = pd.DataFrame(satirlar)
    if not en_cok_ortusen:
        tablo = tablo.drop(columns="en_cok_ortusen")
    return tablo, haritalar


if __name__ == "__main__":
    # K5-C3 şablon grafiği: python -m src.analysis.gruplar
    tablo, haritalar = sentetik_ornek()
    kutu_grafigi(oranlari_hesapla(tablo, haritalar), "results/analiz/goz_orani_gruplar_sablon.png",
                 sentetik=True)
    print("yazıldı: results/analiz/goz_orani_gruplar_sablon.png")
