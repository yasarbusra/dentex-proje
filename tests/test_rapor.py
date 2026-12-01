"""K3-A5: rapor yaz -> geri oku -> doğrula; hatalı raporlar ValueError."""
import copy
import json

import numpy as np
import pytest

from src.postprocess.birlestirme import birlestir
from src.report.rapor import rapor_yaz
from src.report.sema import rapor_dogrula

MODEL = {"dis": "dis_bulucu_final.pt", "tani": "tani_bulucu_final.pt", "conf_rapor": 0.3}


def ornek_bulgular():
    disler = [{"fdi": 36, "guven": 0.9, "kutu": [100, 100, 200, 300], "ikinci_fdi": 35, "duzeltildi": False}]
    tanilar = [{"tani": "derin çürük", "guven": 0.81, "kutu": [110, 110, 200, 290]},
               {"tani": "çürük", "guven": 0.4, "kutu": [350, 50, 380, 90]}]
    return birlestir(tanilar, disler)


def gecerli_rapor():
    return {"goruntu": "ornek.png", "genislik": 400, "yukseklik": 320, "model": MODEL, "bulgular": ornek_bulgular()}


def test_yaz_oku_dogrula(tmp_path):
    goruntu = np.full((320, 400), 90, dtype=np.uint8)
    yol = rapor_yaz("ornek.png", 400, 320, ornek_bulgular(), MODEL, tmp_path, goruntu=goruntu)
    veri = json.loads(open(yol, encoding="utf-8").read())
    rapor_dogrula(veri)
    assert veri["bulgular"][0]["dis"] == 36 and veri["bulgular"][0]["tani"] == "derin çürük"
    assert "derin çürük" in open(yol, encoding="utf-8").read()  # ensure_ascii=False
    assert (tmp_path / "ornek.png").exists()  # görsel de yazıldı
    assert len(veri["bulgular"]) == 2  # JSON ve PNG aynı listeden


def test_goruntusuz_yalniz_json(tmp_path):
    rapor_yaz("x.png", 400, 320, ornek_bulgular(), MODEL, tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["x.json"]


def test_bos_bulgu_gecerli():
    r = gecerli_rapor()
    r["bulgular"] = []
    rapor_dogrula(r)


@pytest.mark.parametrize("bozan", [
    lambda r: r["bulgular"][0].update(tani="kist"),                       # TANI_ADLARI dışı
    lambda r: r["bulgular"][0].update(dis=19),                            # geçersiz FDI
    lambda r: r["bulgular"][0].update(dis=True),                          # bool int sayılmasın
    lambda r: r["bulgular"][0].update(kutu=[200, 110, 110, 290]),         # x1 > x2
    lambda r: r["bulgular"][0].update(kutu=[110, 110, 500, 290]),         # görüntü dışı
    lambda r: r["bulgular"][0].update(guven=1.5),
    lambda r: r["bulgular"][0].pop("eslesme_iou"),                        # eksik alan
    lambda r: r["bulgular"][0].update(fazla=1),                           # fazla alan
    lambda r: r["bulgular"][0].update(dis=None),                          # dis None ama dis_kutusu dolu
    lambda r: r.pop("model"),
    lambda r: r.update(genislik="400"),
])
def test_hatali_rapor_reddedilir(bozan):
    r = copy.deepcopy(gecerli_rapor())
    bozan(r)
    with pytest.raises(ValueError):
        rapor_dogrula(r)


def test_hatali_rapor_yazilmaz(tmp_path):
    b = ornek_bulgular()
    b[0]["tani"] = "kist"
    with pytest.raises(ValueError):
        rapor_yaz("y.png", 400, 320, b, MODEL, tmp_path)
    assert not (tmp_path / "y.json").exists()


def test_goruntu_boyutu_uyusmazsa_hata(tmp_path):
    with pytest.raises(ValueError):
        rapor_yaz("z.png", 400, 320, ornek_bulgular(), MODEL, tmp_path, goruntu=np.zeros((100, 100), np.uint8))
