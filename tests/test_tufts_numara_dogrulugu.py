"""K4-F1: Tufts'ta numaralandırma doğruluğu. Sahte diş kutularıyla; gerçek veri testi yalnız TUFTS_KOK varsa."""
import csv
import json
import os
from pathlib import Path

import pytest

from src.tufts import numara_dogrulugu as nd


class SahteVeri:
    """dis_kutulari yüzü: kalıcı dişler 46, 47, 11, 21 ve bir süt dişi."""

    def __init__(self):
        self.disler = [("30", 46, [20, 30, 50, 80]), ("31", 47, [50, 30, 80, 80]), ("8", 11, [120, 30, 150, 80]),
                       ("9", 21, [150, 30, 180, 80]), ("T", None, [180, 30, 200, 80])]

    def dis_kutulari(self, kimlik):
        return [{"evrensel": e, "fdi": f, "kutu": k} for e, f, k in self.disler]


@pytest.fixture
def veri():
    return SahteVeri()


def test_ayna_fdi():
    assert [nd.ayna_fdi(x) for x in (36, 46, 11, 21, 48)] == [46, 36, 21, 11, 38]


def test_esleme_birebir_ve_esik():
    t = [[0, 0, 10, 10], [10, 0, 20, 10]]
    m = [[0, 0, 10, 10], [1, 0, 11, 10], [30, 0, 40, 10]]   # ikisi de ilk dişe yakın; üçüncüsü hiçbirine
    assert nd.disleri_esle(t, m) == [(0, 0, 1.0)]           # m1 de t0'a yakın (0.82) ama t0 alındı; t1'e 0.05
    c = nd.disleri_esle(t, [[0, 0, 10, 10], [11, 0, 21, 10]])
    assert [(i, j) for i, j, _ in c] == [(0, 0), (1, 1)]
    assert nd.disleri_esle(t, [[6, 0, 16, 10]]) == []        # IoU 4/16 = 0.25


def test_gercek_etiketle_kendi_kendini_test_yuzde_100(veri):
    s, o = nd.numara_dogrulugu(nd.gercek_etiket_tahminleri(veri, "1"), "1", veri)
    assert nd.oranlar(o) == {"bulunma": 1.0, "numara_dogrulugu": 1.0, "kadran_dogrulugu": 1.0, "ayna_hatasi": 0.0}
    assert o["tufts_dis"] == 4 and o["sut_disi_atlanan"] == 1 and o["fazla_model_disi"] == 0
    assert [r["tufts_fdi"] for r in s] == [46, 47, 11, 21]


def test_sag_sol_karisirsa_numara_0_ayna_1(veri):
    _, o = nd.numara_dogrulugu(nd.gercek_etiket_tahminleri(veri, "1", nd.ayna_fdi), "1", veri)
    assert nd.oranlar(o) == {"bulunma": 1.0, "numara_dogrulugu": 0.0, "kadran_dogrulugu": 0.0, "ayna_hatasi": 1.0}


def test_kadran_dogru_numara_yanlis(veri):
    _, o = nd.numara_dogrulugu(nd.gercek_etiket_tahminleri(veri, "1", lambda f: f // 10 * 10 + f % 10 % 8 + 1),
                               "1", veri)
    assert nd.oranlar(o)["numara_dogrulugu"] == 0.0 and nd.oranlar(o)["kadran_dogrulugu"] == 1.0


def test_kaymis_kutu_eslenmez_bulunmaya_yansir(veri):
    t = nd.gercek_etiket_tahminleri(veri, "1")
    t[0]["kutu"] = [40, 30, 70, 80]          # 46'ya IoU 10/50 = 0.2; 47 ise kendi kutusuyla eşleşiyor
    s, o = nd.numara_dogrulugu(t, "1", veri)
    assert o["eslesen"] == 3 and o["fazla_model_disi"] == 1
    assert s[0]["model_fdi"] == "" and s[0]["dogru"] == ""
    assert nd.oranlar(o)["bulunma"] == 0.75 and nd.oranlar(o)["numara_dogrulugu"] == 1.0


def test_duzeltildi_bilgisi_satira_gecer(veri):
    t = nd.gercek_etiket_tahminleri(veri, "1")
    t[2]["duzeltildi"] = True
    s, _ = nd.numara_dogrulugu(t, "1", veri)
    assert [r["duzeltildi"] for r in s] == [0, 0, 1, 0]


def test_dosyadan_okuma_ve_toplu_ve_csv(veri, tmp_path):
    yol = tmp_path / "1.json"
    yol.write_text(json.dumps({"goruntu": "1.JPG", "disler": nd.gercek_etiket_tahminleri(veri, "1")}),
                   encoding="utf-8")
    sonuc = nd.toplu_numara_dogrulugu({"1": yol, "2": nd.gercek_etiket_tahminleri(veri, "2", nd.ayna_fdi)}, veri)
    assert sonuc["ozet"]["goruntu"] == 2 and sonuc["oranlar"]["numara_dogrulugu"] == 0.5
    cikti = tmp_path / "numara_dogrulugu.csv"
    nd.csv_kaydet(sonuc, cikti)
    with open(cikti, encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    assert list(satirlar[0]) == nd.SUTUNLAR and len(satirlar) == 8


def test_bos_tahmin_ve_gecersiz_tahmin(veri):
    _, o = nd.numara_dogrulugu([], "1", veri)
    assert nd.oranlar(o) == {"bulunma": 0.0, "numara_dogrulugu": None, "kadran_dogrulugu": None, "ayna_hatasi": None}
    with pytest.raises(ValueError, match="fdi"):
        nd.numara_dogrulugu([{"fdi": "36", "kutu": [0, 0, 1, 1]}], "1", veri)
    with pytest.raises(ValueError, match="kutu"):
        nd.numara_dogrulugu([{"fdi": 36, "kutu": [0, 0, 1]}], "1", veri)


_KOK = os.environ.get("TUFTS_KOK")


@pytest.mark.skipif(not (_KOK and Path(_KOK).is_dir()), reason="gerçek Tufts verisi yok (TUFTS_KOK)")
def test_gercek_tufts_kendi_kendini_test():
    from src.tufts.yukle import TuftsVeri
    v = TuftsVeri(_KOK)
    kimlikler = v.tufts_listele()[:20]
    dogru = nd.toplu_numara_dogrulugu({k: nd.gercek_etiket_tahminleri(v, k) for k in kimlikler}, v)
    ayna = nd.toplu_numara_dogrulugu({k: nd.gercek_etiket_tahminleri(v, k, nd.ayna_fdi) for k in kimlikler}, v)
    assert dogru["oranlar"]["numara_dogrulugu"] == 1.0 and dogru["oranlar"]["bulunma"] == 1.0
    assert ayna["oranlar"]["numara_dogrulugu"] == 0.0
