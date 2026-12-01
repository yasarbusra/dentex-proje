"""K3-A2: birleştirme testleri (sentetik kutular, veri gerekmez)."""
import pytest

from src.postprocess.birlestirme import birlestir, iou


def dis(fdi, kutu):
    return {"fdi": fdi, "guven": 0.9, "kutu": kutu, "ikinci_fdi": None, "duzeltildi": False}


def tani(ad, kutu, guven=0.8):
    return {"tani": ad, "guven": guven, "kutu": kutu}


def test_iou_tam_ortusme():
    assert iou([0, 0, 10, 10], [0, 0, 10, 10]) == 1.0


def test_iou_ayrik_ve_degen():
    assert iou([0, 0, 10, 10], [20, 20, 30, 30]) == 0.0
    assert iou([0, 0, 10, 10], [10, 0, 20, 10]) == 0.0  # yalnız kenar değiyor


def test_iou_kismi():
    assert iou([0, 0, 10, 10], [5, 0, 15, 10]) == pytest.approx(50 / 150)


def test_iki_dise_yakin_tani_dogru_dise_gider():
    disler = [dis(36, [100, 100, 200, 300]), dis(37, [200, 100, 300, 300])]
    [b] = birlestir([tani("derin çürük", [110, 110, 210, 290])], disler)
    assert b["dis"] == 36 and b["dis_kutusu"] == [100, 100, 200, 300]
    assert not b["dusuk_guven"] and b["eslesme_iou"] > 0.3


def test_esik_alti_en_yakin_merkez_ve_dusuk_guven():
    # Tanı kutusu iki dişle de az örtüşüyor; merkezi 37'ye daha yakın.
    disler = [dis(36, [0, 0, 100, 100]), dis(37, [100, 0, 200, 100])]
    [b] = birlestir([tani("çürük", [150, 80, 170, 120])], disler)
    assert b["dis"] == 37 and b["dusuk_guven"] is True
    assert b["eslesme_iou"] < 0.3


def test_esik_alti_en_yakin_merkez_iousu_en_yuksekten_farkli():
    # En yüksek IoU 36'da (küçük örtüşme) ama merkez 37'ye yakın: kural merkezi seçer.
    disler = [dis(36, [0, 0, 100, 100]), dis(37, [140, 40, 160, 60])]
    [b] = birlestir([tani("çürük", [90, 40, 135, 60])], disler)  # 36 ile IoU 0.019, 37 ile 0; merkez 37'ye yakın
    assert b["dis"] == 37 and b["dusuk_guven"] is True and b["eslesme_iou"] == 0.0


def test_dis_listesi_bos():
    [b] = birlestir([tani("gömülü diş", [0, 0, 50, 50])], [])
    assert b == {"dis": None, "tani": "gömülü diş", "guven": 0.8, "kutu": [0.0, 0.0, 50.0, 50.0],
                 "dis_kutusu": None, "eslesme_iou": None, "dusuk_guven": True}


def test_tani_listesi_bos():
    assert birlestir([], [dis(11, [0, 0, 10, 10])]) == []


def test_ayni_dise_iki_tani():
    disler = [dis(46, [0, 0, 100, 200])]
    b = birlestir([tani("çürük", [0, 0, 100, 190]), tani("periapikal lezyon", [5, 5, 95, 200])], disler)
    assert [x["dis"] for x in b] == [46, 46]
