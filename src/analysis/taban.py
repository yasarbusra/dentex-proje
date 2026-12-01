"""Göz oranı için kıyas haritaları (proje belgesi Aşama 2 §5).

- ortalama harita (bir-dışarıda): o röntgen HARİÇ bütün haritaların ortalaması (H4 taban çizgisi)
- merkez haritası: görüntü merkezinde Gauss; en basit kıyas noktası
Haritaların hepsi aynı boyutta ve toplamı 1 olmalı. Röntgen boyutları farklıysa önce ortak bir
ara boyuta indirip (K5-B1) sonra hedef boyuta geri ölçekleyin: `boyuta_getir`.
"""
import numpy as np


def normalize(h: np.ndarray) -> np.ndarray:
    h = np.clip(h.astype(np.float64), 0, None)
    s = h.sum()
    if s <= 0:
        raise ValueError("boş harita")
    return h / s


def boyuta_getir(harita: np.ndarray, h: int, w: int) -> np.ndarray:
    import cv2
    return normalize(cv2.resize(harita.astype(np.float64), (w, h), interpolation=cv2.INTER_LINEAR))


def ortalama_harita_birdisarida(haritalar: dict) -> dict:
    """{kimlik: harita} -> {kimlik: o harita hariç ortalama}. Toplamdan çıkarma ile O(N)."""
    if len(haritalar) < 2:
        raise ValueError("en az 2 harita gerekir")
    toplam = sum(haritalar.values())
    n = len(haritalar)
    return {k: normalize((toplam - h) / (n - 1)) for k, h in haritalar.items()}


def merkez_haritasi(h: int, w: int, sigma_orani: float = 0.25) -> np.ndarray:
    y, x = np.mgrid[0:h, 0:w]
    g = np.exp(-(((x - w / 2) / (sigma_orani * w)) ** 2 + ((y - h / 2) / (sigma_orani * h)) ** 2) / 2)
    return normalize(g)
