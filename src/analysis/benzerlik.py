"""K5-E1: Harita benzerlik ölçütleri (Bylinskii ve ark., 2019), test planı §1 ve §3 (H4-CC/SIM/KL).

Kural: G = uzman göz haritası (referans), M = model dikkat haritası ya da taban harita
(bir-dışarıda ortalama, merkez). İki harita aynı boyutta olmalı (S8 ve S10: orijinal röntgen boyutu;
yeniden boyutlandırma burada yapılmaz). Haritalar negatif olmamalı.

- cc(g, m)  : Pearson korelasyonu, [−1, 1]; 1 = aynı desen. Ölçekten bağımsızdır.
- sim(g, m) : Σ min(G, M), iki harita toplamı 1'e normalize edildikten sonra; [0, 1]; 1 = aynı.
- kl(g, m)  : Σ G · log(ε + G / (ε + M)), ikisi de toplamı 1'e normalize; ε = makine epsilonu
              (2.2e-16, Bylinskii kodundaki değer; raporda yazılır). ≥ 0; DÜŞÜK = daha benzer.
              Simetrik değildir: sıra (uzman, model).
              ε neden 1e-7 değil: Tufts haritası 1615 × 840, toplamı 1 → ortalama piksel ≈ 7.4e-7.
              ε = 1e-7 bununla aynı büyüklükte olduğu için KL(G, G) ≈ −0.1 çıkar ve değerler haritanın
              odaklılığına bağlı biçimde sıkışır. Değişiklik veri görülmeden yapıldı
              (results/analiz/test_plani.md §6, 2026-12-12).
Bakış noktası olmadığı için NSS ve AUC-Judd yazılmaz (test planı V1; K5-E3 K6 kararını bekliyor).
"""
import numpy as np

EPS = float(np.finfo(np.float64).eps)  # 2.220446049250313e-16


def _kontrol(g: np.ndarray, m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    g = np.asarray(g, dtype=np.float64)
    m = np.asarray(m, dtype=np.float64)
    if g.shape != m.shape:
        raise ValueError(f"haritalar aynı boyutta olmalı: {g.shape} ≠ {m.shape}")
    for ad, h in (("g", g), ("m", m)):
        if not np.isfinite(h).all():
            raise ValueError(f"{ad} haritasında NaN ya da sonsuz değer var")
        if (h < 0).any():
            raise ValueError(f"{ad} haritasında negatif değer var")
    return g, m


def _olasilik(h: np.ndarray, ad: str) -> np.ndarray:
    toplam = h.sum()
    if toplam <= 0:
        raise ValueError(f"{ad} haritası boş (toplam 0)")
    return h / toplam


def cc(g: np.ndarray, m: np.ndarray) -> float:
    """Pearson korelasyon katsayısı. Haritalardan biri sabitse tanımsızdır → NaN."""
    g, m = _kontrol(g, m)
    if np.ptp(g) == 0 or np.ptp(m) == 0:  # std kayan noktada tam 0 çıkmayabilir; max == min kesin
        return float("nan")
    return float(np.mean((g - g.mean()) * (m - m.mean())) / (g.std() * m.std()))


def sim(g: np.ndarray, m: np.ndarray) -> float:
    """Benzerlik (histogram kesişimi): Σ min(G, M), ikisi de toplamı 1'e normalize."""
    g, m = _kontrol(g, m)
    return float(np.minimum(_olasilik(g, "g"), _olasilik(m, "m")).sum())


def kl(g: np.ndarray, m: np.ndarray, eps: float = EPS) -> float:
    """KL ıraksaması Σ G · log(ε + G / (ε + M)); G = uzman, M = model/taban. Düşük = daha benzer."""
    g, m = _kontrol(g, m)
    gp, mp = _olasilik(g, "g"), _olasilik(m, "m")
    return float(np.sum(gp * np.log(eps + gp / (eps + mp))))


def benzerlikler(g: np.ndarray, m: np.ndarray) -> dict:
    """Üç ölçüt birlikte: {"cc", "sim", "kl"} (S12 `harita_benzerlik.csv` `olcut` değerleri)."""
    return {"cc": cc(g, m), "sim": sim(g, m), "kl": kl(g, m)}
