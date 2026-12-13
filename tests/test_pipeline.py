"""Uçtan uca akış testleri (K6-D2). CPU'da, veri ve eğitilmiş ağırlık olmadan çalışır.

K3'ün tani_tahmin() teslimi (S5) gelene kadar ve sonrasında testlerde sahtesi kullanılır.
"""
import inspect
import json
import sys
import types

import numpy as np
import pytest
from PIL import Image

import src.train.tahmin
from src.pipeline import calistir, main
from src.report.sema import rapor_dogrula

W, H = 640, 320
TANI = {"tani": "çürük", "guven": 0.7, "kutu": [100.0, 100.0, 160.0, 200.0]}
DIS = {"fdi": 36, "guven": 0.9, "kutu": [98.0, 98.0, 162.0, 202.0], "ikinci_fdi": None, "duzeltildi": False}


@pytest.fixture
def cagrilar(monkeypatch):
    """Sahte tanı bulucu (S5 imzası); çağrı ayarlarını kaydeder."""
    kayit = {"tani": [], "dis": []}

    def tani_tahmin(goruntu_yolu, agirlik, conf, imgsz=1024):
        kayit["tani"].append({"yol": goruntu_yolu, "conf": conf, "imgsz": imgsz})
        return [dict(TANI)]

    modul = types.ModuleType("src.report.tani_tahmin")
    modul.tani_tahmin = tani_tahmin
    monkeypatch.setitem(sys.modules, "src.report.tani_tahmin", modul)
    return kayit


@pytest.fixture
def sahte_dis(monkeypatch, cagrilar):
    def dis_tahmin(goruntu_yolu, agirlik, conf, agnostic_nms=True, iou=0.7, imgsz=1024):
        cagrilar["dis"].append({"conf": conf, "agnostic_nms": agnostic_nms, "iou": iou, "imgsz": imgsz})
        return [dict(DIS)]

    monkeypatch.setattr(src.train.tahmin, "dis_tahmin", dis_tahmin)


@pytest.fixture
def ortam(tmp_path):
    girdi = tmp_path / "girdi"
    girdi.mkdir()
    for ad in ("val_0.png", "val_1.png"):
        Image.fromarray(np.full((H, W), 90, np.uint8)).save(girdi / ad)
    (girdi / "not.txt").write_text("görüntü değil")
    for ad, icerik in {"dis.pt": "d", "tani.pt": "t",
                       "esik_dis.yaml": "conf: 0.31\niou: 0.6\nagnostic_nms: true\nimgsz: 640\n",
                       "esik_tani.yaml": "conf_ap: 0.001\nconf_rapor: 0.42\niou_birlestirme: 0.3\nimgsz: 640\n"}.items():
        (tmp_path / ad).write_text(icerik)
    return {"kok": tmp_path, "girdi": girdi, "yollar": [str(girdi / "val_0.png"), str(girdi / "val_1.png")],
            "ayar": {"dis_agirlik": str(tmp_path / "dis.pt"), "tani_agirlik": str(tmp_path / "tani.pt"),
                     "esik_dis": str(tmp_path / "esik_dis.yaml"), "esik_tani": str(tmp_path / "esik_tani.yaml")}}


def oku(yol):
    with open(yol, encoding="utf-8") as f:
        rapor = json.load(f)
    rapor_dogrula(rapor)
    return rapor


def test_imza_s7():
    p = inspect.signature(calistir).parameters
    assert list(p) == ["goruntu_yollari", "cikti_klasoru", "dis_agirlik", "tani_agirlik", "esik_dis",
                       "esik_tani", "gorsel", "ap", "son_islemsiz_klasoru"]
    assert (p["ap"].default, p["son_islemsiz_klasoru"].default) == (False, None)
    assert (p["esik_dis"].default, p["esik_tani"].default, p["gorsel"].default) == \
        ("configs/esik_dis.yaml", "configs/esik_tani.yaml", True)


def test_rapor_ve_esikler(ortam, cagrilar, sahte_dis):
    cikti = ortam["kok"] / "cikti"
    yollar = calistir(ortam["yollar"], str(cikti), **ortam["ayar"])
    assert yollar == [str(cikti / "val_0.json"), str(cikti / "val_1.json")]
    rapor = oku(yollar[0])
    assert (rapor["goruntu"], rapor["genislik"], rapor["yukseklik"]) == ("val_0.png", W, H)
    assert rapor["model"] == {"dis": "dis.pt", "tani": "tani.pt", "conf_rapor": 0.42}
    assert rapor["bulgular"][0]["dis"] == 36 and not rapor["bulgular"][0]["dusuk_guven"]
    assert cagrilar["dis"][0] == {"conf": 0.31, "agnostic_nms": True, "iou": 0.6, "imgsz": 640}
    assert (cagrilar["tani"][0]["conf"], cagrilar["tani"][0]["imgsz"]) == (0.42, 640)
    assert Image.open(cikti / "val_0.png").size == (W, H)


def test_gorselsiz_komut_satiri(ortam, sahte_dis):
    a, cikti = ortam["ayar"], ortam["kok"] / "cikti"
    yollar = main(["--girdi", str(ortam["girdi"]), "--cikti", str(cikti), "--dis", a["dis_agirlik"],
                   "--tani", a["tani_agirlik"], "--esik-dis", a["esik_dis"], "--esik-tani", a["esik_tani"],
                   "--gorselsiz"])
    assert len(yollar) == 2 and not list(cikti.glob("*.png"))


@pytest.mark.parametrize("boz, hata", [
    (lambda o: o["ayar"].update(dis_agirlik=str(o["kok"] / "yok.pt")), FileNotFoundError),
    (lambda o: o["yollar"].append(str(o["girdi"] / "yok.png")), FileNotFoundError),
    (lambda o: o["yollar"].append(o["yollar"][0]), ValueError),
    (lambda o: (o["kok"] / "esik_tani.yaml").write_text("conf_rapor: 0.4\n"), ValueError),
])
def test_hatali_girdi_hicbir_sey_yazmaz(ortam, sahte_dis, boz, hata):
    boz(ortam)
    cikti = ortam["kok"] / "cikti"
    with pytest.raises(hata):
        calistir(ortam["yollar"], str(cikti), **ortam["ayar"])
    assert not cikti.exists()


def test_girdi_klasorune_gorsel_yazilmaz(ortam, sahte_dis):
    once = (ortam["girdi"] / "val_0.png").read_bytes()
    with pytest.raises(ValueError, match="girdi klasörü"):
        calistir(ortam["yollar"], str(ortam["girdi"]), **ortam["ayar"])
    assert (ortam["girdi"] / "val_0.png").read_bytes() == once


def test_gercek_dis_bulucu_ile_cpu(ortam, cagrilar):
    """Gerçek dis_tahmin + ultralytics: eğitilmemiş 32 sınıflı YOLOv8n (indirme gerektirmez)."""
    ultralytics = pytest.importorskip("ultralytics")
    import torch
    import yaml
    from ultralytics.nn.tasks import DetectionModel

    torch.manual_seed(42)
    agirlik = ortam["kok"] / "yolov8n_32.pt"
    torch.save({"model": DetectionModel("yolov8n.yaml", nc=32, verbose=False), "train_args": {}}, agirlik)
    ayar = dict(ortam["ayar"], dis_agirlik=str(agirlik))
    (ortam["kok"] / "esik_dis.yaml").write_text("conf: 0.000001\nagnostic_nms: true\nimgsz: 320\n")
    yollar = calistir(ortam["yollar"][:1], str(ortam["kok"] / "cikti"), **ayar)
    bulgu = oku(yollar[0])["bulgular"][0]
    assert ultralytics and bulgu["dis"] is not None and bulgu["dis_kutusu"] is not None


def test_tufts_kosusu_bu_akisi_cagirir(ortam, sahte_dis):
    """K4'ün Tufts koşusu (K4-E1) S7 akışını varsayılan olarak buradan alır; küçük sahte Tufts klasörüyle."""
    from src.tufts import calistir as tufts
    from src.tufts.yukle import TuftsVeri

    kok = ortam["kok"] / "Tufts"
    (kok / "Radiographs").mkdir(parents=True)
    tw, th = 1615, 840  # Tufts röntgen boyutu; eşik dosyasındaki imgsz=640'tan farklı
    for i in (1, 2):
        Image.fromarray(np.full((th, tw), 90, np.uint8)).save(kok / "Radiographs" / f"{i}.JPG")
    a, cikti = ortam["ayar"], ortam["kok"] / "tufts_rapor"
    kayit = tufts.tufts_calistir(cikti, a["dis_agirlik"], a["tani_agirlik"], a["esik_dis"], a["esik_tani"],
                                 veri=TuftsVeri(kok))
    assert kayit["gecerli_rapor"] == 2 and not list(cikti.glob("*.png"))
    rapor = oku(cikti / "1.json")  # uzantısız dosya adı, uzantılı "goruntu" (S6)
    assert (rapor["goruntu"], rapor["genislik"], rapor["yukseklik"]) == ("1.JPG", tw, th)
    assert rapor["bulgular"][0]["kutu"] == TANI["kutu"] and rapor["bulgular"][0]["dis_kutusu"] == DIS["kutu"]


def test_ap_ve_son_islemsiz_tek_cikarimdan(ortam, cagrilar, sahte_dis, monkeypatch):
    import src.postprocess.numaralandirma

    def son_islem(disler):
        disler[0]["fdi"] = 35  # yerinde değiştirir: ham liste bundan etkilenmemeli
        return disler

    monkeypatch.setattr(src.postprocess.numaralandirma, "son_islem", son_islem)
    a = ortam["ayar"]
    cikti, ham, haric = ortam["kok"] / "cikti", ortam["kok"] / "ham", ortam["kok"] / "haric.txt"
    haric.write_text("val_1.png\n")
    yollar = main(["--girdi", str(ortam["girdi"]), "--cikti", str(cikti), "--dis", a["dis_agirlik"],
                   "--tani", a["tani_agirlik"], "--esik-dis", a["esik_dis"], "--esik-tani", a["esik_tani"],
                   "--ap", "--son-islemsiz-cikti", str(ham), "--haric", str(haric)])
    assert yollar == [str(cikti / "val_0.json")] and not list(cikti.glob("*.png"))
    assert len(cagrilar["dis"]) == len(cagrilar["tani"]) == 1
    assert cagrilar["tani"][0]["conf"] == 0.001
    assert oku(yollar[0])["model"]["conf_rapor"] == 0.001
    assert oku(yollar[0])["bulgular"][0]["dis"] == 35
    assert oku(ham / "val_0.json")["bulgular"][0]["dis"] == 36


def test_son_islemsiz_klasoru_ciktiyla_ayni_olamaz(ortam, sahte_dis):
    cikti = str(ortam["kok"] / "cikti")
    with pytest.raises(ValueError, match="farklı olmalı"):
        calistir(ortam["yollar"], cikti, son_islemsiz_klasoru=cikti, **ortam["ayar"])
