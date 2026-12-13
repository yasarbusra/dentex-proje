"""Tufts eşleştirmesi (K4-D1 ... D5). Gerçek Tufts verisi ya da model gerekmez:
S8 yükleyicisinin yerine aynı fonksiyonları veren küçük bir sahte veri sınıfı kullanılır."""
import csv
import json
from pathlib import Path

import numpy as np
import pytest

from src.tufts.esleme import esleme_oku
from src.tufts.eslestir import (DUYARLILIK_SUTUNLARI, S9_SUTUNLARI, csv_yaz, degiyor, duyarlilik, eslestir,
                                eslestir_ayrintili, gercek_etiket_raporu, ortusme_pikseli, rapor_oku, toplu_eslestir)

W, H = 200, 100
ORNEK_RAPOR = Path(__file__).resolve().parents[1] / "results" / "tani_bulucu" / "ornek_rapor.json"  # K3, S6


def _maske(x1, y1, x2, y2):
    m = np.zeros((H, W), bool)
    m[y1:y2, x1:x2] = True
    return m


class SahteVeri:
    """S8'in eşleştirmede kullanılan yüzü: boyut, esleme, anormallik_maskeleri, dis_maskeleri.
    Dişler (x aralığı): 46 [20,50) · 47 [50,80) · 48 [80,110) · 11 [120,150) · 12 [150,180) · süt dişi [180,200)
    Lezyonlar: Periapical 46'nın kök ucunda · Pericoronal 48'in tacında · Non-Odontogenic dişsiz bölgede."""

    def __init__(self, lezyonlar=None):
        self.esleme = esleme_oku()
        self.disler = [(46, (20, 30, 50, 80)), (47, (50, 30, 80, 80)), (48, (80, 30, 110, 80)),
                       (11, (120, 30, 150, 80)), (12, (150, 30, 180, 80)), (None, (180, 30, 200, 80))]
        self.lezyonlar = lezyonlar if lezyonlar is not None else [
            ("Periapical", (30, 70, 45, 90)),
            ("Pericoronal", (85, 20, 100, 35)),
            ("Non-Odontogenic", (160, 85, 170, 95)),
        ]

    def boyut(self, kimlik):
        return (W, H)

    def anormallik_maskeleri(self, kimlik, kim="uzman", kesif=False):
        cikti = []
        for kat, k in self.lezyonlar:
            a = {"tufts_kategori": kat, "dentex_tani": self.esleme.dentex_tani(kat, kesif), "maske": _maske(*k)}
            if kesif:
                a["analiz"] = self.esleme.analiz(kat)
            cikti.append(a)
        return cikti

    def dis_maskeleri(self, kimlik):
        return [{"fdi": f, "maske": _maske(*k)} for f, k in self.disler]


def _rapor(*bulgular):
    return {"goruntu": "1.JPG", "genislik": W, "yukseklik": H, "model": {"dis": "x", "tani": "y"},
            "bulgular": list(bulgular)}


def _bulgu(tani, kutu, dis=None, dis_kutusu=None, guven=0.5):
    if dis is None:
        return {"dis": None, "tani": tani, "guven": guven, "kutu": kutu, "dis_kutusu": None, "eslesme_iou": None,
                "dusuk_guven": True}
    return {"dis": dis, "tani": tani, "guven": guven, "kutu": kutu, "dis_kutusu": dis_kutusu, "eslesme_iou": 0.5,
            "dusuk_guven": False}


@pytest.fixture
def veri():
    return SahteVeri()


# ------------------------------------------------------------------ K4-D1 degiyor / ortusme_pikseli

def test_tek_piksel_degme_ve_bir_piksel_bosluk():
    m = _maske(10, 10, 20, 20)                       # pikseller x 10..19, y 10..19
    assert degiyor([0, 0, 11, 11], m)                # x2=11 dahil değil -> yalnız (10,10) pikseli
    assert not degiyor([0, 0, 10, 10], m)            # bitişik ama değmiyor
    assert not degiyor([21, 10, 30, 20], m)          # bir piksel boşluk


def test_kesirli_koordinat_yukari_yuvarlanir():
    m = _maske(10, 10, 20, 20)
    assert degiyor([0, 0, 10.2, 10.2], m)            # ceil(10.2) = 11 -> (10,10) dahil
    assert degiyor([19.8, 19.8, 30, 30], m)          # floor(19.8) = 19 -> (19,19) dahil


def test_tasan_kutu_kirpilir_disaridaki_false():
    m = _maske(0, 0, 5, 5)
    assert degiyor([-50, -50, 2, 2], m)
    assert not degiyor([300, 300, 400, 400], m)
    assert not degiyor([5, 5, 4, 9], m)              # x2 <= x1


def test_bos_maske_ve_none_kutu():
    assert not degiyor([0, 0, W, H], np.zeros((H, W), bool))
    with pytest.raises(ValueError):
        degiyor(None, _maske(0, 0, 5, 5))


def test_ortusme_pikseli_elle_sayimla_ayni():
    m = _maske(10, 10, 20, 20)
    assert ortusme_pikseli([15, 15, 30, 30], m) == 25
    assert ortusme_pikseli([0, 0, W, H], m) == 100
    assert ortusme_pikseli([300, 0, 400, 10], m) == 0


# ------------------------------------------------------------------ K4-D2 eslestir

def test_dogru_yanlis_alarm_kacirilan_saglikli(veri):
    r = _rapor(_bulgu("periapikal lezyon", [25, 60, 50, 92], 46, [20, 30, 50, 80], 0.9),   # lezyona değiyor
               _bulgu("periapikal lezyon", [150, 30, 180, 80], 12, [150, 30, 180, 80], 0.4))  # değmiyor
    s = eslestir(r, "1", veri)
    gruplar = [x["grup"] for x in s]
    assert gruplar.count("dogru") == 1 and gruplar.count("yanlis_alarm") == 1
    assert gruplar.count("kacirilan") == 0 and gruplar.count("saglikli_rastgele") == 2
    d = next(x for x in s if x["grup"] == "dogru")
    assert (d["dis_fdi"], d["kutu_x1"], d["kutu_y1"], d["kutu_x2"], d["kutu_y2"]) == (46, 20, 30, 50, 80)  # dis_kutusu
    assert d["guven"] == 0.9 and d["kaynak"] == "model" and d["dentex_tani"] == "periapikal lezyon"
    assert all(set(x) == set(S9_SUTUNLARI) for x in s)


def test_kacirilan_kutusu_en_cok_ortusen_dis(veri):
    s = eslestir(_rapor(), "1", veri)
    k = [x for x in s if x["grup"] == "kacirilan"]
    assert len(k) == 1                               # ana analizde yalnız periapikal
    assert (k[0]["dis_fdi"], k[0]["kutu_x1"], k[0]["kutu_x2"]) == (46, 20, 50)
    assert k[0]["kaynak"] == "tufts_maske" and k[0]["guven"] == ""


def test_kacirilan_lezyon_dise_degmiyorsa_lezyon_kutusu():
    v = SahteVeri(lezyonlar=[("Periapical", (112, 85, 118, 95))])  # dişler arasında, hiçbirine değmiyor
    s, m, o = eslestir_ayrintili(_rapor(), "1", v)
    k = [x for x in s if x["grup"] == "kacirilan"][0]
    assert (k["dis_fdi"], k["kutu_x1"], k["kutu_y1"], k["kutu_x2"], k["kutu_y2"]) == ("", 112, 85, 118, 95)
    assert o["kaçırılan: lezyon dişe değmiyor (lezyon kutusu yazıldı)"] == 1


def test_degerlendirilemez_ve_kesif_tanilari_ana_analizde_atlanir(veri):
    r = _rapor(_bulgu("çürük", [20, 30, 50, 80]), _bulgu("derin çürük", [50, 30, 80, 80]),
               _bulgu("gömülü diş", [80, 20, 110, 80], 48, [80, 30, 110, 80]))
    s, m, o = eslestir_ayrintili(r, "1", veri)
    assert not any(x["grup"] in ("dogru", "yanlis_alarm") for x in s)  # yanlış alarm sayılmadı
    assert o["atlanan model bulgusu: çürük (değerlendirilemez)"] == 1
    assert o["atlanan model bulgusu: derin çürük (değerlendirilemez)"] == 1
    assert o["atlanan model bulgusu: gömülü diş (keşif tanısı (ana analizde yok))"] == 1
    assert [x["dentex_tani"] for x in m] == ["periapikal lezyon"]


def test_kesif_modunda_gomulu_dis_perikoronale_degerse_dogru(veri):
    r = _rapor(_bulgu("gömülü diş", [80, 20, 110, 80], 48, [80, 30, 110, 80]))
    s, m, _ = eslestir_ayrintili(r, "1", veri, kesif=True)
    assert [x["grup"] for x in s if x["kaynak"] == "model"] == ["dogru"]
    assert duyarlilik(m, ["gömülü diş"])[0]["duyarlilik"] == 1.0


def test_dis_kutusu_yoksa_tani_kutusu_yazilir_fdi_bos(veri):  # D-20
    r = _rapor(_bulgu("periapikal lezyon", [28, 68, 47, 92]))
    s, _, o = eslestir_ayrintili(r, "1", veri)
    d = next(x for x in s if x["kaynak"] == "model")
    assert d["grup"] == "dogru" and d["dis_fdi"] == "" and (d["kutu_x1"], d["kutu_x2"]) == (28, 47)
    assert o["model: diş kutusu yok (D-20)"] == 1


def test_saglikli_disler_anormalliksiz_kalici_ve_tekrarlanabilir(veri):
    s1 = [x for x in eslestir(_rapor(), "1", veri) if x["grup"] == "saglikli_rastgele"]
    s2 = [x for x in eslestir(_rapor(), "1", veri) if x["grup"] == "saglikli_rastgele"]
    assert s1 == s2 and len(s1) == 2
    assert {x["dis_fdi"] for x in s1} <= {47, 11, 12}   # 46 (periapikal), 48 (perikoronal), süt dişi hariç
    assert all(x["dentex_tani"] == "" and x["kaynak"] == "tufts_maske" for x in s1)


def test_kati_olcut_komsu_dise_konan_tani(veri):
    # tanı kutusu lezyonun kenarına değiyor ama bulgunun dişi 47; lezyonun en çok örtüştüğü diş 46
    r = _rapor(_bulgu("periapikal lezyon", [44, 30, 80, 90], 47, [50, 30, 80, 80]))
    _, m, _ = eslestir_ayrintili(r, "1", veri)
    assert duyarlilik(m)[0]["duyarlilik"] == 1.0            # ana ölçüt: değiyor
    assert duyarlilik(m, kati=True)[0]["duyarlilik"] == 0.0  # katı ölçüt: yanlış diş


def test_sut_disi_dis_kimligine_girmez():
    # lezyon çoğunlukla süt dişinde [180,200), az bir kısmı 12'de [150,180): kimlik kalıcı diş 12 olmalı
    v = SahteVeri(lezyonlar=[("Periapical", (175, 75, 198, 90))])
    s = eslestir(_rapor(), "1", v)
    k = next(x for x in s if x["grup"] == "kacirilan")
    assert k["dis_fdi"] == 12
    r = gercek_etiket_raporu(v, "1")
    _, m, _ = eslestir_ayrintili(r, "1", v)
    assert duyarlilik(m, kati=True)[0]["duyarlilik"] == 1.0  # rapor ve eşleştirme aynı dişi seçer


# ------------------------------------------------------------------ K4-D3 kendi kendini test

def test_gercek_etiket_kutulari_duyarlilik_yuzde_100(veri):
    r = gercek_etiket_raporu(veri, "1")
    _, m, _ = eslestir_ayrintili(r, "1", veri)
    assert duyarlilik(m) == [{"dentex_tani": "periapikal lezyon", "gercek_bulgu": 1, "yakalanan": 1, "duyarlilik": 1.0}]
    assert duyarlilik(m, kati=True)[0]["duyarlilik"] == 1.0
    assert r["bulgular"][0]["dis"] == 46


def test_kutular_koseye_kayinca_duyarlilik_sifir(veri):
    r = gercek_etiket_raporu(veri, "1", koseye=True)
    s, m, _ = eslestir_ayrintili(r, "1", veri)
    assert duyarlilik(m)[0]["duyarlilik"] == 0.0
    assert [x["grup"] for x in s if x["kaynak"] == "model"] == ["yanlis_alarm"]


def test_kesif_dahil_gercek_etiket_yuzde_100(veri):
    r = gercek_etiket_raporu(veri, "1", kesif=True)
    _, m, _ = eslestir_ayrintili(r, "1", veri, kesif=True)
    assert {x["dentex_tani"]: x["duyarlilik"] for x in duyarlilik(m)} == {"periapikal lezyon": 1.0, "gömülü diş": 1.0}


# ------------------------------------------------------------------ K4-D4 duyarlılık provası (sahte veri)

def test_duyarlilik_provasi_ve_csv(veri, tmp_path):
    raporlar = {"1": gercek_etiket_raporu(veri, "1"), "2": gercek_etiket_raporu(veri, "2", koseye=True)}
    sonuc = toplu_eslestir(raporlar, veri)
    d = duyarlilik(sonuc["maskeler"], ["periapikal lezyon", "çürük"])
    assert d[0] == {"dentex_tani": "periapikal lezyon", "gercek_bulgu": 2, "yakalanan": 1, "duyarlilik": 0.5}
    assert d[1] == {"dentex_tani": "çürük", "gercek_bulgu": 0, "yakalanan": 0, "duyarlilik": ""}
    e = csv_yaz(sonuc["satirlar"], tmp_path / "eslesme.csv", S9_SUTUNLARI)
    y = csv_yaz(d, tmp_path / "duyarlilik.csv", DUYARLILIK_SUTUNLARI)
    with open(e, encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    assert list(satirlar[0]) == S9_SUTUNLARI and {x["goruntu"] for x in satirlar} == {"1", "2"}
    assert y.read_text(encoding="utf-8").splitlines()[0] == ",".join(DUYARLILIK_SUTUNLARI)


# ------------------------------------------------------------------ K4-D5 rapor girişi (K3'ün örnek raporu)

def test_k3_ornek_raporu_dogrulanir():
    r = rapor_oku(ORNEK_RAPOR)
    assert r["genislik"] == 1400 and len(r["bulgular"]) > 0
    assert rapor_oku(ORNEK_RAPOR, (1400, 700)) == r


def test_boyut_uyusmazsa_hata():
    with pytest.raises(ValueError):
        rapor_oku(ORNEK_RAPOR, (1615, 840))  # Tufts boyutu değil -> kutular başka koordinatta


def test_bozuk_rapor_hata(veri):
    r = json.loads(ORNEK_RAPOR.read_text(encoding="utf-8"))
    r["bulgular"][0]["tani"] = "kist"
    with pytest.raises(ValueError):
        rapor_oku(r)
    with pytest.raises(ValueError):            # eşleştirme de rapor_oku'dan geçer
        eslestir(_rapor(_bulgu("periapikal lezyon", [0, 0, 300, 50])), "1", veri)  # görüntü dışı kutu


# ------------------------------------------------------------------ S9 sürüm 2 (D-22): en_cok_ortusen

def _model_satirlari(s):
    return [x for x in s if x["kaynak"] == "model"]


def test_en_cok_ortusen_ayni_dis_true(veri):
    r = _rapor(_bulgu("periapikal lezyon", [25, 60, 50, 92], 46, [20, 30, 50, 80]))   # lezyon 46'nın kök ucunda
    s, m, _ = eslestir_ayrintili(r, "1", veri)
    assert [(x["grup"], x["en_cok_ortusen"]) for x in _model_satirlari(s)] == [("dogru", True)]
    assert m[0]["yakalandi_kati"] is True


def test_en_cok_ortusen_komsu_dis_false(veri):
    # tanı kutusu lezyona değiyor ama bulgunun dişi 47; lezyonun en çok örtüştüğü diş 46
    r = _rapor(_bulgu("periapikal lezyon", [44, 30, 80, 90], 47, [50, 30, 80, 80]))
    s, m, _ = eslestir_ayrintili(r, "1", veri)
    assert [(x["grup"], x["en_cok_ortusen"]) for x in _model_satirlari(s)] == [("dogru", False)]
    assert m[0]["yakalandi"] is True and m[0]["yakalandi_kati"] is False


def test_en_cok_ortusen_lezyon_dise_degmiyorsa_true():
    v = SahteVeri(lezyonlar=[("Periapical", (112, 85, 118, 95))])   # dişler arasında, hiçbir dişe değmiyor
    r = _rapor(_bulgu("periapikal lezyon", [100, 80, 115, 92], 48, [80, 30, 110, 80]))
    s, m, _ = eslestir_ayrintili(r, "1", v)
    assert [(x["grup"], x["en_cok_ortusen"]) for x in _model_satirlari(s)] == [("dogru", True)]
    assert m[0]["yakalandi_kati"] is True


def test_en_cok_ortusen_iki_lezyondan_biri_yeterli():
    # kutu iki lezyona değiyor: 46'daki lezyon için katı kural sağlanıyor, 47'deki için sağlanmıyor
    v = SahteVeri(lezyonlar=[("Periapical", (30, 70, 45, 90)), ("Periapical", (60, 70, 75, 90))])
    r = _rapor(_bulgu("periapikal lezyon", [25, 60, 70, 92], 46, [20, 30, 50, 80]))
    s, m, _ = eslestir_ayrintili(r, "1", v)
    assert [x["en_cok_ortusen"] for x in _model_satirlari(s)] == [True]
    assert [x["yakalandi_kati"] for x in m] == [True, False]


def test_en_cok_ortusen_oteki_gruplarda_bos(veri):
    r = _rapor(_bulgu("periapikal lezyon", [150, 30, 180, 80], 12, [150, 30, 180, 80]))   # yanlış alarm
    s = eslestir(r, "1", veri)
    assert {x["grup"] for x in s} == {"yanlis_alarm", "kacirilan", "saglikli_rastgele"}
    assert all(x["en_cok_ortusen"] == "" for x in s)


def test_en_cok_ortusen_kati_duyarlilikla_tutarli(veri, tmp_path):
    # Katı ölçütte yakalanan lezyonu olan görüntüler = en az bir True satırı olan görüntüler
    raporlar = {
        "1": _rapor(_bulgu("periapikal lezyon", [25, 60, 50, 92], 46, [20, 30, 50, 80])),     # True
        "2": _rapor(_bulgu("periapikal lezyon", [44, 30, 80, 90], 47, [50, 30, 80, 80])),     # False
        "3": _rapor(),                                                                         # kaçırılan
        "4": gercek_etiket_raporu(veri, "4"),                                                  # True
    }
    sonuc = toplu_eslestir(raporlar, veri)
    kati = {x["goruntu"] for x in sonuc["maskeler"] if x["yakalandi_kati"]}
    dogru_true = {x["goruntu"] for x in sonuc["satirlar"] if x["en_cok_ortusen"] is True}
    assert kati == dogru_true == {"1", "4"}
    e = csv_yaz(sonuc["satirlar"], tmp_path / "eslesme.csv", S9_SUTUNLARI)
    with open(e, encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    assert list(satirlar[0])[-1] == "en_cok_ortusen" and list(satirlar[0])[:10] == S9_SUTUNLARI[:10]
    assert {x["en_cok_ortusen"] for x in satirlar if x["grup"] == "dogru"} == {"True", "False"}
    assert {x["en_cok_ortusen"] for x in satirlar if x["grup"] != "dogru"} == {""}
