"""K5-D2/D3: Aşama 2 istatistik testleri (önceden kayıtlı plan: results/analiz/test_plani.md).

- mann_whitney(a, b)         : bağımsız iki grup, çift yönlü Mann–Whitney U + rank-biserial r (H3)
- wilcoxon_eslesmis(x, y)    : eşleşmiş çiftler (ya da y=None ile 0'a karşı tek örneklem), çift yönlü
                               Wilcoxon işaretli sıra + medyan fark + eşleşmiş rank-biserial r (H4)
- holm(p_listesi)            : Holm–Bonferroni düzeltilmiş p değerleri (doğrulayıcı aile, §3)
- kume_bootstrap(tablo, ...) : görüntü düzeyinde küme bootstrap %95 GA (D-14): dişler değil,
                               röntgenler yerine koyarak yeniden örneklenir; 1000 tekrar, seed=42

Bütün testler çift yönlüdür (test planı §1). NaN değerler hesaba alınmaz ve sayısı döndürülür
(V7-b: görüntü dışındaki kutunun oranı nan).
"""
import numpy as np
from scipy import stats

ALFA = 0.05
SEED = 42
N_BOOTSTRAP = 1000


def _temiz(dizi) -> tuple[np.ndarray, int]:
    """1-B float dizisi; NaN'ler atılır. (değerler, atılan NaN sayısı) döndürür."""
    d = np.asarray(dizi, dtype=float).ravel()
    nan = np.isnan(d)
    return d[~nan], int(nan.sum())


def mann_whitney(a, b) -> dict:
    """Çift yönlü Mann–Whitney U testi ve rank-biserial etki büyüklüğü.

    r = 2·U_a / (n_a·n_b) − 1, aralığı [−1, 1]. r > 0: a'daki değerler b'dekilerden büyük olma
    eğiliminde; r = 1: a'nın her değeri b'nin her değerinden büyük.
    Not: Test dişleri bağımsız sayar; D-14 gereği sonucu kume_bootstrap GA'sı ile birlikte raporla.
    """
    a, nan_a = _temiz(a)
    b, nan_b = _temiz(b)
    if len(a) == 0 or len(b) == 0:
        raise ValueError("Mann–Whitney için iki grupta da en az bir değer olmalı")
    sonuc = stats.mannwhitneyu(a, b, alternative="two-sided", method="auto")
    u_a = float(sonuc.statistic)
    return {
        "test": "mann_whitney_u",
        "U": u_a,
        "p": float(sonuc.pvalue),
        "r_rank_biserial": 2.0 * u_a / (len(a) * len(b)) - 1.0,
        "n_a": len(a),
        "n_b": len(b),
        "medyan_a": float(np.median(a)),
        "medyan_b": float(np.median(b)),
        "medyan_fark": float(np.median(a) - np.median(b)),
        "n_nan_dislanan": nan_a + nan_b,
    }


def wilcoxon_eslesmis(x, y=None) -> dict:
    """Çift yönlü Wilcoxon işaretli sıra testi, fark = x − y (y=None ise fark = x, 0'a karşı).

    H4-CC/SIM/KL: x = model↔uzman, y = ortalama↔uzman (görüntü başına eşleşmiş).
    H4-dis: x = görüntü başına medyan(oran_uzman − oran_ortalama), y=None.
    Çiftlerden biri NaN ise çift atılır. Sıfır farklar testten atılır (zero_method="wilcox");
    medyan_fark sıfırları da içerir.
    r (eşleşmiş rank-biserial) = (T+ − T−) / (T+ + T−); r > 0: x büyük olma eğiliminde.
    Bütün farklar sıfırsa test tanımsızdır: W, p ve r NaN döner.
    """
    x = np.asarray(x, dtype=float).ravel()
    if y is None:
        d = x
    else:
        y = np.asarray(y, dtype=float).ravel()
        if x.shape != y.shape:
            raise ValueError(f"eşleşmiş test için x ve y aynı uzunlukta olmalı ({len(x)} ≠ {len(y)})")
        d = x - y
    nan = np.isnan(d)
    d = d[~nan]
    if len(d) == 0:
        raise ValueError("Wilcoxon için en az bir geçerli çift olmalı")

    sifirdan_farkli = d[d != 0]
    if len(sifirdan_farkli) == 0:
        w = p = r = float("nan")
    else:
        sonuc = stats.wilcoxon(sifirdan_farkli, zero_method="wilcox", alternative="two-sided")
        w, p = float(sonuc.statistic), float(sonuc.pvalue)
        siralar = stats.rankdata(np.abs(sifirdan_farkli))
        t_arti = siralar[sifirdan_farkli > 0].sum()
        t_eksi = siralar[sifirdan_farkli < 0].sum()
        r = float((t_arti - t_eksi) / (t_arti + t_eksi))
    return {
        "test": "wilcoxon_isaretli_sira" if y is not None else "wilcoxon_tek_orneklem",
        "W": w,
        "p": p,
        "medyan_fark": float(np.median(d)),
        "r_rank_biserial": r,
        "n": len(d),
        "n_sifir_fark": int(len(d) - len(sifirdan_farkli)),
        "n_nan_dislanan": int(nan.sum()),
    }


def holm(p_listesi) -> list[float]:
    """Holm–Bonferroni düzeltilmiş p değerleri, girdiyle aynı sırada.

    Küçükten büyüğe sıralı p_(i) için p_holm_(i) = max_{j ≤ i} min(1, (m − j + 1)·p_(j)).
    Bir hipotez p_holm < α ise reddedilir. Eşit p'lerde sıra kararlıdır (kind="stable").
    """
    p = np.asarray(p_listesi, dtype=float).ravel()
    if len(p) == 0:
        return []
    if np.isnan(p).any() or (p < 0).any() or (p > 1).any():
        raise ValueError("p değerleri [0, 1] aralığında ve NaN olmayan sayılar olmalı")
    m = len(p)
    sira = np.argsort(p, kind="stable")
    duzeltilmis = np.minimum(1.0, np.maximum.accumulate((m - np.arange(m)) * p[sira]))
    sonuc = np.empty(m)
    sonuc[sira] = duzeltilmis
    return [float(v) for v in sonuc]


def _ozet(fonk, degerler: np.ndarray) -> float:
    return float(fonk(degerler)) if len(degerler) else float("nan")


def kume_bootstrap(
    tablo,
    deger_sutunu: str,
    kume_sutunu: str = "goruntu",
    n: int = N_BOOTSTRAP,
    seed: int = SEED,
    istatistik: str = "medyan",
    grup_sutunu: str | None = None,
    gruplar: tuple | None = None,
    guven: float = 0.95,
) -> dict:
    """Görüntü düzeyinde küme bootstrap ile yüzdelik güven aralığı (D-14, test planı §1).

    tablo: sütun adıyla erişilebilen tablo (pandas DataFrame ya da {sütun: dizi} sözlüğü).
    Her tekrarda kümeler (röntgenler) yerine koyarak seçilir ve seçilen kümenin bütün satırları
    (dişleri) alınır; böylece aynı röntgendeki dişlerin bağımlılığı korunur.

    Tek grup (grup_sutunu=None): deger_sutunu'nun medyanı/ortalaması ve GA'sı.
      ör. H4-dis: deger_sutunu = oran_uzman − oran_ortalama farkı.
    İki grup (grup_sutunu ve gruplar=(a, b)): her grubun istatistiği ve fark = ist(a) − ist(b) için GA.
      Kümeler iki grup için birlikte örneklenir (aynı röntgende iki gruptan diş olabilir).
      ör. H3: gruplar=("dogru", "yanlis_alarm"). Diğer gruplardaki satırlar atılır.
      Bir tekrarda gruplardan biri boş kalırsa o tekrar geçersizdir ve sayısı döner.

    Dönen sözlükte tahmin/ga_alt/ga_ust ana büyüklüktür (iki grupta fark).
    """
    fonk = {"medyan": np.median, "ortalama": np.mean}.get(istatistik)
    if fonk is None:
        raise ValueError(f"istatistik 'medyan' ya da 'ortalama' olmalı: {istatistik!r}")
    if not 0 < guven < 1:
        raise ValueError("guven (0, 1) aralığında olmalı")
    if n < 1:
        raise ValueError("n en az 1 olmalı")

    deger = np.asarray(tablo[deger_sutunu], dtype=float).ravel()
    kume = np.asarray(tablo[kume_sutunu]).ravel()
    if len(kume) != len(deger):
        raise ValueError("değer ve küme sütunları aynı uzunlukta olmalı")

    if grup_sutunu is not None:
        if gruplar is None or len(gruplar) != 2:
            raise ValueError("grup_sutunu verildiğinde gruplar=(a, b) iki grup içermeli")
        grup = np.asarray(tablo[grup_sutunu]).ravel()
        secili = np.isin(grup, list(gruplar))
        deger, kume, grup = deger[secili], kume[secili], grup[secili]

    nan = np.isnan(deger)
    n_nan = int(nan.sum())
    deger, kume = deger[~nan], kume[~nan]
    if grup_sutunu is not None:
        grup = grup[~nan]
    if len(deger) == 0:
        raise ValueError("bootstrap için geçerli (NaN olmayan) değer yok")

    # Küme başına satır indeksleri
    etiketler, ters = np.unique(kume, return_inverse=True)
    sira = np.argsort(ters, kind="stable")
    sinirlar = np.cumsum(np.bincount(ters, minlength=len(etiketler)))[:-1]
    kume_indeksleri = np.split(sira, sinirlar)
    k = len(kume_indeksleri)

    def hesapla(idx: np.ndarray) -> tuple[float, ...]:
        v = deger[idx]
        if grup_sutunu is None:
            return (_ozet(fonk, v),)
        g = grup[idx]
        ist_a = _ozet(fonk, v[g == gruplar[0]])
        ist_b = _ozet(fonk, v[g == gruplar[1]])
        return (ist_a - ist_b, ist_a, ist_b)

    nokta = hesapla(np.arange(len(deger)))
    rng = np.random.default_rng(seed)
    tekrarlar = np.empty((n, len(nokta)))
    for t in range(n):
        secilen = rng.integers(0, k, size=k)
        tekrarlar[t] = hesapla(np.concatenate([kume_indeksleri[j] for j in secilen]))

    gecerli = ~np.isnan(tekrarlar).any(axis=1)
    alt_yuzde, ust_yuzde = 100 * (1 - guven) / 2, 100 * (1 + guven) / 2
    if gecerli.any():
        sinir = np.percentile(tekrarlar[gecerli], [alt_yuzde, ust_yuzde], axis=0)
    else:
        sinir = np.full((2, len(nokta)), np.nan)

    sonuc = {
        "istatistik": istatistik,
        "tahmin": nokta[0],
        "ga_alt": float(sinir[0, 0]),
        "ga_ust": float(sinir[1, 0]),
        "guven": guven,
        "n_kume": k,
        "n_gozlem": len(deger),
        "n_nan_dislanan": n_nan,
        "n_tekrar": n,
        "gecersiz_tekrar": int((~gecerli).sum()),
        "seed": seed,
    }
    if grup_sutunu is not None:
        sonuc["fark_tanimi"] = f"{istatistik}({gruplar[0]}) − {istatistik}({gruplar[1]})"
        sonuc["gruplar"] = {
            ad: {
                "tahmin": nokta[i + 1],
                "ga_alt": float(sinir[0, i + 1]),
                "ga_ust": float(sinir[1, i + 1]),
                "n": int((grup == ad).sum()),
            }
            for i, ad in enumerate(gruplar)
        }
    return sonuc
