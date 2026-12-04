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


# --- K3-B5: tani_tahmin (S5) ---
import types

from src.report import tani_tahmin as tt


def _sahte_sonuc(xyxy, conf, cls, boyut=(1300, 2800)):
    return types.SimpleNamespace(boxes=types.SimpleNamespace(xyxy=xyxy, conf=conf, cls=cls), orig_shape=boyut)


def test_tani_adlari_s5_alanlari_ve_sira():
    s = _sahte_sonuc([[100, 200, 180, 400], [500, 200, 580, 400]], [0.4, 0.81], [3, 1])
    liste = tt.sonuctan_liste(s)
    assert [d["tani"] for d in liste] == ["derin çürük", "gömülü diş"]  # güvene göre azalan
    assert all(set(d) == {"tani", "guven", "kutu"} for d in liste)


def test_tani_kutu_kirpilir_ve_bos():
    assert tt.sonuctan_liste(_sahte_sonuc([[-5, -3, 2900, 1400]], [0.5], [0]))[0]["kutu"] == [0.0, 0.0, 2800.0, 1300.0]
    assert tt.sonuctan_liste(_sahte_sonuc([], [], [])) == []


def test_tani_tahmin_ayarlari_ve_birlestir_girdisi(monkeypatch):
    cagri = {}

    class SahteModel:
        def predict(self, kaynak, **kw):
            cagri.update(kw, kaynak=kaynak)
            # aynı dişe iki tanı: sınıf-bağımsız NMS kapalı olmalı
            return [_sahte_sonuc([[10, 10, 50, 90], [11, 10, 50, 90]], [0.7, 0.6], [1, 2])]

    monkeypatch.setattr(tt, "_model", lambda agirlik: SahteModel())
    liste = tt.tani_tahmin("r.png", "w.pt", conf=0.25)
    assert cagri["agnostic_nms"] is False and cagri["conf"] == 0.25 and cagri["imgsz"] == 1024
    disler = [{"fdi": 36, "guven": 0.9, "kutu": [10, 10, 50, 90]}]
    bulgular = birlestir(liste, disler)
    assert [b["dis"] for b in bulgular] == [36, 36]


# Pilot ağırlıkla gerçek görüntü (K3-B5). Yalnız Colab'da koşar: ağırlık Drive'da, görüntü indir() çıktısında.
import os

from src.common.yollar import drive_kok

GERCEK_AGIRLIK = drive_kok() / "weights" / "tani_bulucu_h1.pt"
GERCEK_GORUNTU = "/content/data/raw/images/val/val_28.png"  # 2872x1504, 11 etiketli tanı


@pytest.mark.skipif(not (GERCEK_AGIRLIK.exists() and os.path.exists(GERCEK_GORUNTU)),
                    reason="pilot ağırlık ya da val görüntüsü yok (yalnız Colab)")
def test_tani_tahmin_gercek_agirlik_bicim_ve_orijinal_piksel():
    liste = tt.tani_tahmin(GERCEK_GORUNTU, str(GERCEK_AGIRLIK), conf=0.25)
    assert liste and all(set(d) == {"tani", "guven", "kutu"} for d in liste)
    assert {d["tani"] for d in liste} <= set(tt.TANI_ADLARI)
    # kutular 1024'lük girdide değil orijinal pikselde: en az biri 1024'ü aşar, hepsi görüntü içinde
    assert max(d["kutu"][2] for d in liste) > 1024
    assert all(0 <= x1 < x2 <= 2872 and 0 <= y1 < y2 <= 1504 for x1, y1, x2, y2 in (d["kutu"] for d in liste))
