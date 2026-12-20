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


# ---------------------------------------------------------------- K3-C/D/E: val_analiz (sentetik, modelsiz)
from src.report import val_analiz as va  # noqa: E402

GT_SENTETIK = {
    "images": [{"id": 1, "file_name": "val_1.png", "width": 1000, "height": 500}],
    "categories_1": [{"id": i, "name": str(i + 1)} for i in range(4)],
    "categories_2": [{"id": i, "name": str(i + 1)} for i in range(8)],
    "categories_3": [{"id": 0, "name": "Impacted"}, {"id": 1, "name": "Caries"},
                     {"id": 2, "name": "Periapical Lesion"}, {"id": 3, "name": "Deep Caries"}],
    "annotations": [  # 36 derin çürük, 48 gömülü diş
        {"id": 1, "image_id": 1, "bbox": [100, 100, 100, 200], "category_id_1": 2, "category_id_2": 5, "category_id_3": 3},
        {"id": 2, "image_id": 1, "bbox": [600, 100, 100, 200], "category_id_1": 3, "category_id_2": 7, "category_id_3": 0}],
}


def _veri(tanilar, disler):
    ob = {"dis_agirlik": "d.pt", "tani_agirlik": "t.pt", "dis_conf": 0.25,
          "goruntuler": {"val_1": {"disler": disler, "tanilar": tanilar}}}
    return ob, va.birlestir_veri(ob, GT_SENTETIK)


def _dis(fdi, kutu):
    return {"fdi": fdi, "guven": 0.9, "kutu": kutu, "ikinci_fdi": None, "duzeltildi": False}


def test_gt_oku_fdi_ve_tani_adla():
    g = va.gt_oku(GT_SENTETIK)["val_1"]["kutular"]
    assert [(k["fdi"], k["tani"]) for k in g] == [(36, "derin çürük"), (48, "gömülü diş")]
    assert g[0]["kutu"] == [100, 100, 200, 300]


def test_conf_taramasi_tp_fp_fn():
    tanilar = [{"tani": "derin çürük", "guven": 0.8, "kutu": [100, 100, 200, 300]},   # TP
               {"tani": "çürük", "guven": 0.2, "kutu": [600, 100, 700, 300]}]          # yanlış sınıf -> FP
    _, veri = _veri(tanilar, [])
    s = {r["conf_rapor"]: r for r in va.conf_taramasi(veri, [0.1, 0.5])}
    assert (s[0.1]["tp"], s[0.1]["fp"], s[0.1]["fn"]) == (1, 1, 1)
    assert (s[0.5]["tp"], s[0.5]["fp"], s[0.5]["fn"]) == (1, 0, 1)
    assert va.en_iyi_conf(list(s.values())) == 0.5


def test_ap50_birlesik_curuk_karisikligi_affeder():
    tanilar = [{"tani": "çürük", "guven": 0.9, "kutu": [100, 100, 200, 300]},          # gerçek: derin çürük
               {"tani": "gömülü diş", "guven": 0.9, "kutu": [600, 100, 700, 300]}]
    _, veri = _veri(tanilar, [])
    assert va.ap50(veri)["derin çürük"]["ap50"] == 0.0
    b = va.ap50(veri, lambda a: va.CURUK_BIRLESIK.get(a, a))
    assert b["çürük (birleşik)"]["ap50"] == 1.0 and b["gömülü diş"]["ap50"] == 1.0


def test_iou_taramasi_ve_kahin():
    tanilar = [{"tani": "derin çürük", "guven": 0.8, "kutu": [100, 100, 200, 300]}]
    # diş bulucu yanlış numara verdi (35) ama kutu doğru yerde; kâhin gerçek numarayı (36) bilir
    _, veri = _veri(tanilar, [_dis(35, [100, 100, 200, 300])])
    assert va.iou_taramasi(veri, 0.5, [0.3])[0]["dogru_dis_orani"] == 0.0
    assert va.iou_taramasi(veri, 0.5, [0.3], disler_anahtari="kahin")[0]["dogru_dis_orani"] == 1.0


def test_hata_turleri():
    gercek = va.gt_oku(GT_SENTETIK)["val_1"]["kutular"]
    bulgular = [{"tani": "çürük", "guven": 0.9, "kutu": [100, 100, 200, 300], "dis": 36},       # doğru diş, yanlış tanı
                {"tani": "çürük", "guven": 0.9, "kutu": [800, 100, 900, 300], "dis": 18}]       # yanlış alarm
    h = va.hata_turleri(bulgular, gercek)
    assert h["dogru_dis_yanlis_tani"] == 1 and h["yanlis_alarm"] == 1 and h["kacirilan"] == 1 and h["dogru"] == 0


def test_raporlar_semaya_uyar():
    tanilar = [{"tani": "derin çürük", "guven": 0.8, "kutu": [100, 100, 200, 300]},
               {"tani": "çürük", "guven": 0.01, "kutu": [600, 100, 700, 300]}]
    _, veri = _veri(tanilar, [_dis(36, [100, 100, 200, 300])])
    r = va.raporlar(veri, conf=0.25, iou_esik=0.3)
    rapor_dogrula(r[0])
    assert len(r[0]["bulgular"]) == 1 and r[0]["bulgular"][0]["dis"] == 36


# --- K3-C1/C2 sinif_analizi: val seti kurulumu ve karışıklık yönü (model çalıştırmadan) ---
from src.report import sinif_analizi as sa  # noqa: E402


def test_sinif_analizi_val_seti_ve_karisiklik_yonu(tmp_path):
    (tmp_path / "img").mkdir()
    (tmp_path / "img" / "a.png").write_bytes(b"png")
    gt = {"images": [{"id": 1, "file_name": "a.png", "width": 100, "height": 50}],
          "categories_3": [{"id": 0, "name": "Impacted"}, {"id": 1, "name": "Caries"}],
          "annotations": [{"image_id": 1, "category_id_3": 1, "bbox": [10, 10, 20, 10]}]}
    yml = sa.val_seti_kur(tmp_path / "img", gt, tmp_path / "tani_val")
    assert "train: images/train" in yml.read_text(encoding="utf-8")
    # "Caries" -> TANI_ADLARI'ndaki çürük indeksi (DENTEX sırası değil)
    satir = (tmp_path / "tani_val/labels/val/a.txt").read_text(encoding="utf-8").split()
    assert satir[0] == str(sa.TANI_ADLARI.index("çürük")) and satir[1:3] == ["0.200000", "0.300000"]
    # Ultralytics matrisi [tahmin, gerçek]: gerçek derin çürük (1) -> tahmin çürük (0) = 7
    n = len(sa.TANI_ADLARI) + 1
    m = np.zeros((n, n))
    m[0, 1] = 7
    s = {r["gercek"]: r for r in sa.karisiklik_satirlari(m)}
    assert s["derin çürük"]["çürük"] == 7 and s["çürük"]["derin çürük"] == 0


# --- K3-E1/E3 hata_dentex: LabelMe test okuma ve hata türleri (val_analiz ile aynı sayım) ---
from src.report import hata_dentex as hd  # noqa: E402


def test_hata_dentex_labelme_okuma_ve_turler(tmp_path):
    lm = {"imagePath": "t1.png", "imageWidth": 200, "imageHeight": 100, "shapes": [
        {"label": "1-çürük-36", "points": [[10, 10], [50, 10], [50, 60], [10, 60]]},
        {"label": "2-kanal-11", "points": [[0, 0], [5, 5]]},          # DENTEX karşılığı yok: atlanır
        {"label": "3-gömülü-48", "points": [[100, 20], [150, 80]]}]}
    (tmp_path / "t1.json").write_text(json.dumps(lm, ensure_ascii=False), encoding="utf-8")
    gt = hd.gt_test_oku(tmp_path)["t1"]["kutular"]
    assert gt == [{"tani": "çürük", "fdi": 36, "kutu": [10, 10, 50, 60]},
                  {"tani": "gömülü diş", "fdi": 48, "kutu": [100, 20, 150, 80]}]
    bulgular = [{"tani": "derin çürük", "dis": 36, "guven": 0.9, "kutu": [10, 10, 50, 60]},   # doğru diş, yanlış tanı
                {"tani": "çürük", "dis": 21, "guven": 0.8, "kutu": [160, 0, 190, 30]}]       # yanlış alarm
    kayit = hd.hata_ayir(bulgular, gt)
    say = {t: sum(k["tur"] == t for k in kayit) for t in hd.TURLER}
    assert say == va.hata_turleri(bulgular, gt)
    assert say["dogru_dis_yanlis_tani"] == 1 and say["yanlis_alarm"] == 1 and say["kacirilan"] == 1

def test_numara_dusus_resmi_degerlendirmeyle_ayni_ve_derinsiz():
    """numara_dusus.ap50 src.eval ile aynı sayıyı verir; derinsiz derin çürük GT'sini ve tahminini çıkarır."""
    from src.eval.dentex_eval import evaluate
    from src.report.numara_dusus import ap50, derinsiz, numara_basi
    gt = {"images": [{"id": 1, "file_name": "val_0.png", "width": 500, "height": 300}],
          "categories_1": [{"id": i, "name": str(i + 1)} for i in range(4)],
          "categories_2": [{"id": i, "name": str(i + 1)} for i in range(8)],
          "categories_3": [{"id": 0, "name": "Caries"}, {"id": 1, "name": "Deep Caries"}],
          "annotations": [{"id": 1, "image_id": 1, "bbox": [10, 10, 50, 80], "area": 4000, "iscrowd": 0,
                           "category_id_1": 0, "category_id_2": 5, "category_id_3": 0},
                          {"id": 2, "image_id": 1, "bbox": [200, 10, 50, 80], "area": 4000, "iscrowd": 0,
                           "category_id_1": 1, "category_id_2": 6, "category_id_3": 1}]}
    tahmin = [{"image_id": 1, "bbox": a["bbox"], "score": 0.9, **{k: a[k] for k in
               ("category_id_1", "category_id_2", "category_id_3")}} for a in gt["annotations"]]
    tahmin.append({"image_id": 1, "bbox": [400, 10, 50, 80], "score": 0.95,
                   "category_id_1": 2, "category_id_2": 5, "category_id_3": 1})  # yanlış alarm, derin çürük
    resmi = evaluate(gt, tahmin)
    benim = ap50(gt, tahmin)
    assert all(abs(benim[n] - resmi[n]["AP50"]) < 1e-9 for n in ("Quadrant", "Enumeration", "Diagnosis", "Aggregates"))
    g, p = derinsiz(gt, tahmin)
    assert [a["id"] for a in g["annotations"]] == [1] and len(p) == 1
    assert abs(ap50(g, p)["Enumeration"] - 1) < 1e-9
    assert numara_basi(g, p)[6] == (pytest.approx(1.0), 1) and numara_basi(g, p)[1] == (None, 0)


def test_ana_rapor_gondermeleri_ve_uretim():
    """Bölüm içi gönderme çevrilir; düz sayı ve başka belgeye gönderme değişmez; ana rapor hatasız üretilir."""
    from src.report.ana_rapor import gonderme_cevir, uret
    harita = {"4.2": "8.4.2", "4": "8.4", "8.6": "4.8.6"}
    log = []
    out = gonderme_cevir(["bkz. §4.2 ve (8.6); (7 görüntü), (1) madde", "test planı §4 madde 4", "`a.md` §4"],
                         harita, "x.md", log)
    assert out == ["bkz. §8.4.2 ve (4.8.6); (7 görüntü), (1) madde", "test planı §4 madde 4", "`a.md` §4"]
    metin = uret()
    assert "## 9. Sınırlılıklar" in metin and "Tablo X" not in metin and "Şekil X" not in metin
