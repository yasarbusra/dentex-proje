"""Aşama 2 ana ölçütü: diş bazında göz oranı (proje belgesi Aşama 2 §4).

oran = (kutu içindeki göz yoğunluğu) / (kutu alanı / görüntü alanı)
Harita toplamı 1 olmalı (normalizasyon K4'ün yükleyicisinde yapılır, burada yalnız kontrol edilir).
1'den büyük = uzman bu dişe rastgele bakıştan fazla bakmış.
Kutu orijinal röntgen koordinatında [x1, y1, x2, y2]; görüntü sınırına kırpılır.
Yuvarlama: x1, y1 aşağı (floor); x2, y2 yukarı (ceil) -> kutunun dokunduğu her piksel dahil.
"""
import math

import numpy as np


def goz_orani(harita: np.ndarray, kutu) -> float:
    assert abs(harita.sum() - 1) < 1e-6, "göz haritası normalize değil (toplam 1 olmalı)"
    H, W = harita.shape
    x1, y1 = max(0, math.floor(kutu[0])), max(0, math.floor(kutu[1]))
    x2, y2 = min(W, math.ceil(kutu[2])), min(H, math.ceil(kutu[3]))
    if x2 <= x1 or y2 <= y1:
        return float("nan")  # kutu tamamen görüntü dışında
    ic = harita[y1:y2, x1:x2].sum()
    alan_orani = (x2 - x1) * (y2 - y1) / (H * W)
    return float(ic / alan_orani)
