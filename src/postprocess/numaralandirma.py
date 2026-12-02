"""Diş numaralandırma son işlemi (K2-B, sözleşme S4).

    from src.postprocess.numaralandirma import son_islem
    duzeltilmis = son_islem(dis_tahmin(...))

Girdi/çıktı elemanı (S4):
    {"fdi": 36, "guven": 0.91, "kutu": [x1, y1, x2, y2], "ikinci_fdi": None, "duzeltildi": False}

Kurallar (plans/K2.md, K2-B2..B4)
---------------------------------
Kural 1 — Tekrar yok: bir görüntüde her FDI numarası en fazla bir kez geçer.
Kural 2 — Sıra: aynı kadranda numara orta hattan dışa doğru artar.
          FDI kadran 1 ve 4 görüntünün SOLUNDADIR -> dışa doğru = x azalır.
          Kadran 2 ve 3 görüntünün SAĞINDADIR   -> dışa doğru = x artar.
Kural 3 — Eksik diş: komşu iki kutu merkezi arasındaki mesafe, kadrandaki komşu
          mesafelerinin medyanı x `bosluk_carpani`'ndan (başlangıç 1.5) büyükse orada
          eksik diş vardır; o noktada numaralar arasında atlama beklenir.

Yöntem ve gerekçe (K2-B2'deki teknik not)
-----------------------------------------
Ultralytics her kutu için tek sınıf verir; "ikinci en olası numara" hazır gelmez.
Bu yüzden plandaki (b) seçeneği kullanıldı: kutular dışa doğru sıralanır ve her kadranda
1..8 arasından KESİN ARTAN bir numara dizisi seçilir. Bu tek adım Kural 1 ve 2'yi birlikte
sağlar (kesin artan dizide tekrar olamaz). Seçim dinamik programlamayla yapılır ve şu
öncelik sırasıyla en iyisi alınır:
  1) Değiştirilen kutuların güven toplamı en küçük olsun
     -> modelin emin olduğu numaralar korunur, emin olmadığı numara değişir.
  2) Kural 3: normal boşlukta komşu numaralar ardışık olsun (fark 1); büyük boşlukta
     (eksik diş) atlama serbesttir.
  3) Toplam numara kayması en küçük olsun.
Bir kadranda 8'den fazla kutu varsa (anatomik olarak imkânsız) en düşük güvenliler atılır;
bu yüzden çıktı listesi girdiden kısa olabilir.
`ikinci_fdi` girdide doluysa korunur; bu sürümde karar için kullanılmaz.
Kadranın kendisi (ör. 35 mi 45 mi) değiştirilmez: model kadranı yanlış verdiyse düzeltilmez.

Bu dosyanın sahibi K2'dir.
"""
from __future__ import annotations

import copy
import math
from statistics import median

SOLDAKI_KADRANLAR = (1, 4)  # görüntünün solu: dışa doğru x azalır
VARSAYILAN_BOSLUK_CARPANI = 1.5


def _merkez(kutu):
    x1, y1, x2, y2 = kutu
    return (x1 + x2) / 2, (y1 + y2) / 2


def _buyuk_bosluklar(sirali, carpan):
    """Dışa doğru sıralı kutularda i ile i+1 arası büyük boşluk mu? (len-1 uzunlukta liste)"""
    merkezler = [_merkez(d["kutu"]) for d in sirali]
    mesafe = [math.dist(a, b) for a, b in zip(merkezler, merkezler[1:])]
    if len(mesafe) < 2:  # tek mesafe kendi medyanıdır: büyük sayılmaz
        return [False] * len(mesafe)
    esik = median(mesafe) * carpan
    return [m > esik for m in mesafe]


def _kadran_numarala(sirali, buyuk):
    """sirali: dışa doğru sıralı kutular (en çok 8). Dönen: her kutu için 1..8 diş numarası."""
    n = len(sirali)
    tahmin = [d["fdi"] % 10 for d in sirali]
    guven = [float(d["guven"]) for d in sirali]
    sonsuz = (math.inf, math.inf, math.inf)

    def maliyet(i, k):
        degisti = k != tahmin[i]
        return (guven[i] if degisti else 0.0, 0, abs(k - tahmin[i]))

    # dp[i][k]: ilk i+1 kutu, i. kutuya k numarası verildiğinde en iyi (maliyet, önceki k)
    dp = [[(sonsuz, None) for _ in range(9)] for _ in range(n)]
    for k in range(1, 9):
        dp[0][k] = (maliyet(0, k), None)
    for i in range(1, n):
        for k in range(1, 9):
            en_iyi = (sonsuz, None)
            for onceki in range(1, k):  # kesin artan: Kural 1 + 2
                m0 = dp[i - 1][onceki][0]
                if m0 == sonsuz:
                    continue
                ceza = 0 if buyuk[i - 1] or k - onceki == 1 else 1  # Kural 3
                mk = maliyet(i, k)
                toplam = (m0[0] + mk[0], m0[1] + ceza, m0[2] + mk[2])
                if toplam < en_iyi[0]:
                    en_iyi = (toplam, onceki)
            dp[i][k] = en_iyi

    k = min(range(1, 9), key=lambda j: dp[n - 1][j][0])
    sonuc = [0] * n
    for i in range(n - 1, -1, -1):
        sonuc[i] = k
        k = dp[i][k][1]
    return sonuc


def son_islem(dis_tahminleri: list[dict], bosluk_carpani: float = VARSAYILAN_BOSLUK_CARPANI) -> list[dict]:
    """S4 listesini alır, numaraları Kural 1-3'e göre düzeltilmiş YENİ bir liste döner.

    Girdi değiştirilmez. Numarası değişen kutuda `duzeltildi=True` olur.
    """
    kadranlar: dict[int, list[dict]] = {}
    for d in dis_tahminleri:
        kadranlar.setdefault(d["fdi"] // 10, []).append(copy.deepcopy(d))

    cikti = []
    for kadran, kutular in sorted(kadranlar.items()):
        if len(kutular) > 8:  # en düşük güvenliler atılır
            kutular = sorted(kutular, key=lambda d: d["guven"], reverse=True)[:8]
        sirali = sorted(kutular, key=lambda d: _merkez(d["kutu"])[0],
                        reverse=kadran in SOLDAKI_KADRANLAR)
        buyuk = _buyuk_bosluklar(sirali, bosluk_carpani)
        for d, no in zip(sirali, _kadran_numarala(sirali, buyuk)):
            yeni = kadran * 10 + no
            if yeni != d["fdi"]:
                d["fdi"], d["duzeltildi"] = yeni, True
            else:
                d.setdefault("duzeltildi", False)
            d.setdefault("ikinci_fdi", None)
            cikti.append(d)
    return cikti
