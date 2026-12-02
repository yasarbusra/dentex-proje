"""son_islem() sentetik testleri (K2-B5). GPU ve veri gerektirmez.

Sentetik röntgen: orta hat x=1000. Diş i (1..8) orta hattan (i-0.5)*80 px uzakta.
Kadran 1/4 görüntünün solunda (x < 1000), 2/3 sağında. Üst çene y=400, alt çene y=700.
"""
from collections import Counter

from src.postprocess.numaralandirma import son_islem

ADIM = 80


def kutu(kadran, sira, kayma=0):
    """kadran'daki sira'ıncı diş yerinde bir kutu. kayma: dışa doğru ek px (boşluk yaratmak için)."""
    uzak = (sira - 0.5) * ADIM + kayma
    x = 1000 - uzak if kadran in (1, 4) else 1000 + uzak
    y = 400 if kadran in (1, 2) else 700
    return [x - 30, y - 60, x + 30, y + 60]


def dis(fdi, kt, guven=0.9):
    return {"fdi": fdi, "guven": guven, "kutu": kt, "ikinci_fdi": None, "duzeltildi": False}


def tam_agiz():
    return [dis(k * 10 + i, kutu(k, i)) for k in (1, 2, 3, 4) for i in range(1, 9)]


def numaralar(liste):
    return sorted(d["fdi"] for d in liste)


# 1. Hatasız 32 diş -> hiçbir şey değişmez
def test_hatasiz_32_dis_degismez():
    giris = tam_agiz()
    cikis = son_islem(giris)
    assert numaralar(cikis) == numaralar(giris)
    assert not any(d["duzeltildi"] for d in cikis)


# 2. Aynı görüntüde iki "35" -> düşük güvenli olan değişir, tekrar kalmaz
def test_iki_35_biri_degisir():
    giris = [dis(31, kutu(3, 1)), dis(32, kutu(3, 2)), dis(33, kutu(3, 3)), dis(34, kutu(3, 4)),
             dis(35, kutu(3, 5), 0.95), dis(35, kutu(3, 6), 0.40), dis(37, kutu(3, 7)), dis(38, kutu(3, 8))]
    cikis = son_islem(giris)
    assert numaralar(cikis) == [31, 32, 33, 34, 35, 36, 37, 38]
    degisen = [d for d in cikis if d["duzeltildi"]]
    assert len(degisen) == 1 and degisen[0]["guven"] == 0.40 and degisen[0]["fdi"] == 36


# 3. 34 ile 35 yer değiştirmiş -> düzelir
def test_34_35_yer_degistirmis_duzelir():
    giris = [dis(31, kutu(3, 1)), dis(32, kutu(3, 2)), dis(33, kutu(3, 3)),
             dis(35, kutu(3, 4), 0.5), dis(34, kutu(3, 5), 0.5), dis(36, kutu(3, 6))]
    cikis = son_islem(giris)
    sira = sorted(cikis, key=lambda d: d["kutu"][0])
    assert [d["fdi"] for d in sira] == [31, 32, 33, 34, 35, 36]
    assert sum(d["duzeltildi"] for d in cikis) == 2


# 4. 36 eksik (büyük boşluk) -> 37 ve 38 değişmez
def test_eksik_36_buyuk_bosluk_37_38_degismez():
    giris = [dis(31, kutu(3, 1)), dis(32, kutu(3, 2)), dis(33, kutu(3, 3)), dis(34, kutu(3, 4)),
             dis(35, kutu(3, 5)), dis(37, kutu(3, 7)), dis(38, kutu(3, 8))]
    cikis = son_islem(giris)
    assert numaralar(cikis) == [31, 32, 33, 34, 35, 37, 38]
    assert not any(d["duzeltildi"] for d in cikis)


# 5. Boş liste -> boş liste
def test_bos_liste():
    assert son_islem([]) == []


# 6. Tek diş -> değişmez
def test_tek_dis_degismez():
    cikis = son_islem([dis(36, kutu(3, 6))])
    assert cikis[0]["fdi"] == 36 and cikis[0]["duzeltildi"] is False


# 7. Sol taraftaki kadranlarda (1, 4) yön ters: x azaldıkça numara artar
def test_sol_kadran_yonu():
    giris = [dis(11, kutu(1, 1)), dis(12, kutu(1, 2)), dis(13, kutu(1, 3)),
             dis(15, kutu(1, 4), 0.5), dis(14, kutu(1, 5), 0.5), dis(16, kutu(1, 6))]
    cikis = son_islem(giris)
    sira = sorted(cikis, key=lambda d: d["kutu"][0], reverse=True)  # orta hattan dışa
    assert [d["fdi"] for d in sira] == [11, 12, 13, 14, 15, 16]


# 8. Kural 3: normal boşlukta tekrar çözülürken ardışık numara tercih edilir
def test_normal_boslukta_ardisik_numara():
    giris = [dis(42, kutu(4, 2)), dis(43, kutu(4, 3)), dis(43, kutu(4, 4), 0.3), dis(45, kutu(4, 5))]
    cikis = son_islem(giris)
    assert numaralar(cikis) == [42, 43, 44, 45]


# 9. Girdi listesi değiştirilmez
def test_girdi_degismez():
    giris = [dis(35, kutu(3, 4), 0.5), dis(34, kutu(3, 5), 0.5)]
    once = [dict(d) for d in giris]
    son_islem(giris)
    assert giris == once


# 10. Bir kadranda 8'den fazla kutu -> en düşük güvenli atılır, tekrar kalmaz
def test_dokuz_kutu_sekize_iner():
    giris = [dis(20 + i, kutu(2, i)) for i in range(1, 9)] + [dis(25, kutu(2, 5, kayma=5), 0.1)]
    cikis = son_islem(giris)
    assert len(cikis) == 8 and all(d["guven"] > 0.1 for d in cikis)


# Genel güvence: rastgele bozulmuş ağızlarda hiçbir görüntüde tekrar eden numara kalmaz
def test_rastgele_bozulmada_tekrar_yok():
    import random
    rnd = random.Random(42)
    for _ in range(200):
        giris = []
        for d in tam_agiz():
            if rnd.random() < 0.15:
                continue  # eksik diş
            k = d["fdi"] // 10
            no = min(8, max(1, d["fdi"] % 10 + rnd.choice([0, 0, 0, -1, 1])))
            giris.append(dis(k * 10 + no, d["kutu"], round(rnd.uniform(0.2, 1.0), 2)))
        cikis = son_islem(giris)
        assert max(Counter(d["fdi"] for d in cikis).values(), default=0) == 1
