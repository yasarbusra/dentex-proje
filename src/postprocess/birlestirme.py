"""Tanı kutusu -> diş numarası birleştirmesi (K3-A1, S5 + S4 -> S6 bulgusu).

DENTEX'te tanı kutusu lezyonu değil dişin tamamını çevreler, bu yüzden diş kutusuyla IoU anlamlıdır.
Her tanı kutusu IoU'su en yüksek diş kutusunu alır. En yüksek IoU eşiğin altındaysa merkezi en yakın
diş seçilir ve `dusuk_guven=True` olur. Hiç diş yoksa `dis=None`, rapor yine yazılır.

    from src.postprocess.birlestirme import birlestir
    bulgular = birlestir(tani_tahmin(...), son_islem(dis_tahmin(...)), iou_esik=0.3)
"""


def iou(a, b) -> float:
    """İki [x1, y1, x2, y2] kutunun kesişim / birleşim oranı."""
    gen = min(a[2], b[2]) - max(a[0], b[0])
    yuk = min(a[3], b[3]) - max(a[1], b[1])
    if gen <= 0 or yuk <= 0:
        return 0.0
    kesisim = gen * yuk
    alan_a = (a[2] - a[0]) * (a[3] - a[1])
    alan_b = (b[2] - b[0]) * (b[3] - b[1])
    return kesisim / (alan_a + alan_b - kesisim)


def _merkez_uzaklik2(a, b) -> float:
    ax, ay = (a[0] + a[2]) / 2, (a[1] + a[3]) / 2
    bx, by = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    return (ax - bx) ** 2 + (ay - by) ** 2


def birlestir(tani_listesi: list[dict], dis_listesi: list[dict], iou_esik: float = 0.3) -> list[dict]:
    """tani_listesi: S5 elemanları {"tani", "guven", "kutu"}; dis_listesi: S4 elemanları {"fdi", "kutu", ...}.
    Dönen eleman S6 bulgusu: {dis, tani, guven, kutu, dis_kutusu, eslesme_iou, dusuk_guven}.
    Aynı dişe birden fazla tanı düşebilir (ör. çürük + periapikal lezyon); bu bilerek serbest."""
    bulgular = []
    for t in tani_listesi:
        bulgu = {"dis": None, "tani": t["tani"], "guven": float(t["guven"]), "kutu": [float(v) for v in t["kutu"]],
                 "dis_kutusu": None, "eslesme_iou": None, "dusuk_guven": True}
        if dis_listesi:
            ioular = [iou(t["kutu"], d["kutu"]) for d in dis_listesi]
            en_iyi = max(range(len(dis_listesi)), key=ioular.__getitem__)
            if ioular[en_iyi] < iou_esik:
                en_iyi = min(range(len(dis_listesi)), key=lambda i: _merkez_uzaklik2(t["kutu"], dis_listesi[i]["kutu"]))
            d = dis_listesi[en_iyi]
            bulgu.update(dis=int(d["fdi"]), dis_kutusu=[float(v) for v in d["kutu"]],
                         eslesme_iou=round(ioular[en_iyi], 4), dusuk_guven=ioular[en_iyi] < iou_esik)
        bulgular.append(bulgu)
    return bulgular
