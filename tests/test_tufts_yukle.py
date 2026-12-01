"""Tufts yükleyicisi (K4-B3). Sahte, küçük bir Tufts klasörüyle çalışır; gerçek veri gerekmez.
Gerçek veri testleri yalnız TUFTS_KOK tanımlı ve klasör varsa çalışır, yoksa atlanır."""
import json
import os
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from src.tufts import yukle
from src.tufts.yukle import TuftsVeri, harita_normalize, maske_kutusu, poligon_kutusu, poligon_maskesi

W, H = 200, 100  # sahte röntgen boyutu (genişlik, yükseklik)


def _jpg(yol: Path, dizi: np.ndarray):
    yol.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(dizi.astype(np.uint8)).save(yol, quality=95)


def _kare(x1, y1, x2, y2):
    return [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]


@pytest.fixture
def sahte_tufts(tmp_path):
    """Kimlik 1 ve 2; uzman/öğrenci etiketleri; diş poligonları; boş maske dosyası; kopya ve tanınmayan dosya."""
    k = tmp_path / "Tufts"
    r = np.random.RandomState(0)
    for i in ("1", "2"):
        _jpg(k / "Radiographs" / f"{i}.JPG", r.randint(0, 255, (H, W, 3)))
        for alt in ("Expert", "Student"):
            g = np.zeros((H, W)); g[40:60, 20:40] = 255; g[10:20, 150:170] = 80
            _jpg(k / alt / "gaze_map" / "gray" / f"{i}.JPG", np.stack([g] * 3, -1))
            _jpg(k / alt / "mask" / f"{i}.JPG", np.zeros((H, W)))  # maske dosyası bilerek BOŞ (görüntü 449 gibi)
    # adı rakam olmayan iki dosya: biri 2.JPG'nin bayt kopyası, öteki farklı içerik
    (k / "Radiographs" / "2 (kopya).JPG").write_bytes((k / "Radiographs" / "2.JPG").read_bytes())
    _jpg(k / "Radiographs" / "baska.JPG", np.full((H, W, 3), 7))
    uzman = [
        {"External ID": "1.JPG", "Description": "periapical lesion on number 30",
         "Label": {"objects": [{"title": "Periapical", "value": "periapical", "classifications": [],
                                "polygons": [_kare(20, 40, 39, 59), [[1, 1]]]},          # 1 noktalı parça yok sayılır
                               {"title": "Pericoronal", "polygons": [[[5, 5], [6, 6]]]},   # çizilemez -> atlanır
                               {"title": "Pericoronal", "polygons": [_kare(150, 20, 169, 39)]},  # keşif
                               {"title": "Non-Odontogenic", "polygons": [_kare(60, 70, 79, 89)]},
                               {"title": "Cyst", "polygons": [_kare(100, 70, 109, 79)]}],  # eşlemede yok
                   "classifications": []}},
        {"External ID": "2.JPG", "Description": "Within normal limits",
         "Label": {"objects": [{"title": "None", "value": "none", "classifications": "none", "polygons": "none"}],
                   "classifications": []}},
    ]
    ogrenci = [
        {"External ID": "1.JPG", "Description": "  ", "Label": {"objects": [{"title": "Periapical"}]}},  # poligonsuz
        {"External ID": "2.JPG", "Description": "Within normal limits",
         "Label": {"objects": [{"title": "None", "polygons": "none"}]}},
    ]
    (k / "Expert" / "expert.json").write_text(json.dumps(uzman), encoding="utf-8")
    (k / "Student" / "student.json").write_text(json.dumps(ogrenci), encoding="utf-8")
    disler = [
        {"External ID": "1.jpg", "Label": {"objects": [
            {"title": "30", "bounding box": [0, 0, 1, 1], "polygons": [_kare(20, 30, 49, 79), [[0, 0]]]},  # sağlam
            {"title": "A", "bounding box": [0, 0, 1, 1], "polygons": [_kare(60, 30, 89, 79)]},          # süt dişi
            {"title": "8", "bounding box": [0, 0, 1, 1], "polygons": [_kare(100, 30, 104, 34)]},        # çok küçük
            {"title": "9", "bounding box": [0, 0, 1, 1], "polygons": [[[110, 30], [111, 31]]]},         # çizilemez
            {"title": "99", "bounding box": [0, 0, 1, 1], "polygons": [_kare(120, 30, 149, 79)]},       # geçersiz no
        ]}},
        {"External ID": "2.jpg", "Label": {"objects": []}},
    ]
    (k / "Segmentation").mkdir(parents=True, exist_ok=True)
    (k / "Segmentation" / "teeth_polygon.json").write_text(json.dumps(disler), encoding="utf-8")
    return TuftsVeri(k)  # eşleme: gerçek configs/kategori_esleme.yaml


# ------------------------------------------------------------------ poligondan kutu

def test_poligondan_kutu_kare():
    # PIL kenar piksellerini de doldurur: x 2..10, y 3..8 -> [2, 3, 11, 9] (x2, y2 dahil değil)
    assert poligon_kutusu([_kare(2, 3, 10, 8)], (20, 12)) == [2, 3, 11, 9]


def test_poligondan_kutu_parcalar_birlesir_ve_kisa_parca_yok_sayilir():
    pg = [_kare(2, 2, 5, 5), _kare(8, 6, 12, 9), [[0, 0], [19, 11]]]  # 2 noktalı parça çizilmez
    assert poligon_kutusu(pg, (20, 12)) == [2, 2, 13, 10]


def test_bos_poligon_kutusuz():
    assert poligon_kutusu([], (20, 12)) is None
    assert poligon_kutusu([[[1, 1], [2, 2]]], (20, 12)) is None
    assert maske_kutusu(np.zeros((5, 5), bool)) is None


def test_kutu_dilimi_maskeyi_tam_kapsar():
    m = poligon_maskesi([[[3, 1], [9, 4], [5, 10]]], (15, 12))
    x1, y1, x2, y2 = maske_kutusu(m)
    assert m[y1:y2, x1:x2].sum() == m.sum()


# ------------------------------------------------------------------ göz haritası

def test_harita_100x200_400x800_toplam_1():  # plandaki K4-B3 sentetik testi
    h = harita_normalize(np.random.RandomState(1).rand(100, 200), (800, 400))
    assert h.shape == (400, 800) and h.dtype == np.float64
    assert abs(h.sum() - 1) < 1e-9 and (h >= 0).all()


def test_harita_negatifler_sifirlanir_ve_bos_harita_hata():
    h = harita_normalize(np.array([[-5.0, 1.0], [3.0, 0.0]]), (2, 2))
    assert h[0, 0] == 0 and abs(h.sum() - 1) < 1e-12
    with pytest.raises(yukle.BosGozHaritasi):
        harita_normalize(np.zeros((4, 4)), (4, 4))


def test_bos_goz_haritasi_dosyasi_belirgin_hata_verir(sahte_tufts):
    _jpg(sahte_tufts.kok / "Student" / "gaze_map" / "gray" / "2.JPG", np.zeros((H, W, 3)))
    with pytest.raises(yukle.BosGozHaritasi):
        sahte_tufts.goz_haritasi_yukle("2", "ogrenci")
    assert abs(sahte_tufts.goz_haritasi_yukle("2", "uzman").sum() - 1) < 1e-9


def test_goz_haritasi_dosyadan_toplam_1_ve_rontgen_boyutunda(sahte_tufts):
    for kim in ("uzman", "ogrenci"):
        h = sahte_tufts.goz_haritasi_yukle("1", kim)
        assert h.shape == (H, W) and abs(h.sum() - 1) < 1e-9
        assert h[40:60, 20:40].sum() > 0.6  # yoğun bölge korunur


def test_fiksasyon_her_zaman_none(sahte_tufts):
    assert sahte_tufts.fiksasyon_noktalari("1") is None
    assert yukle.fiksasyon_noktalari("1") is None


# ------------------------------------------------------------------ S8 fonksiyonları

def test_listele_kopya_ve_taninmayan_dosyayi_atlar(sahte_tufts):
    assert sahte_tufts.tufts_listele() == ["1", "2"]
    r = sahte_tufts.atlama_raporu()
    assert r["kopya dosya (içerik özeti aynı)"] == 1 and r["tanınmayan dosya adı"] == 1


def test_goruntu_gri_uint8(sahte_tufts):
    g = sahte_tufts.goruntu_yukle("1")
    assert g.shape == (H, W) and g.dtype == np.uint8


def test_anormallik_maskesi_poligondan_uretilir(sahte_tufts):
    a = sahte_tufts.anormallik_maskeleri("1")
    assert [x["tufts_kategori"] for x in a] == ["Periapical", "Pericoronal", "Non-Odontogenic", "Cyst"]
    m = a[0]["maske"]
    assert a[0]["dentex_tani"] == "periapikal lezyon"
    assert set(a[0]) == {"tufts_kategori", "dentex_tani", "maske"}  # S8 alanları, fazlası yok
    assert m.shape == (H, W) and m.dtype == bool
    assert maske_kutusu(m) == [20, 40, 40, 60]  # maske dosyası boş olsa da poligondan dolu
    assert sahte_tufts.anormallik_maskeleri("2") == []  # "None" kaydı anormallik değil
    assert sahte_tufts.anormallik_maskeleri("1", "ogrenci") == []  # poligonsuz nesne atlanır
    r = sahte_tufts.atlama_raporu()
    assert r["anormallik: poligon çizilemedi"] == 1 and r["anormallik: poligon yok"] == 1
    assert r["anormallik: eşlemede olmayan kategori"] == 1


def test_ana_analizde_yalniz_periapikal_tani_alir(sahte_tufts):
    tani = {x["tufts_kategori"]: x["dentex_tani"] for x in sahte_tufts.anormallik_maskeleri("1")}
    assert tani == {"Periapical": "periapikal lezyon", "Pericoronal": None,  # keşif ana analize sızmaz
                    "Non-Odontogenic": None, "Cyst": None}


def test_kesif_modunda_perikoronal_gomulu_dis_ve_isaretli(sahte_tufts):
    a = {x["tufts_kategori"]: x for x in sahte_tufts.anormallik_maskeleri("1", kesif=True)}
    assert a["Pericoronal"]["dentex_tani"] == "gömülü diş" and a["Pericoronal"]["analiz"] == "kesif"
    assert a["Periapical"]["dentex_tani"] == "periapikal lezyon" and a["Periapical"]["analiz"] == "ana"
    assert a["Non-Odontogenic"]["dentex_tani"] is None and a["Non-Odontogenic"]["analiz"] == "disarida"
    assert a["Cyst"]["dentex_tani"] is None and a["Cyst"]["analiz"] is None


def test_disler_poligondan_fdi_ile_ve_bozuklar_atlanir(sahte_tufts):
    k = sahte_tufts.dis_kutulari("1")
    assert [(d["evrensel"], d["fdi"]) for d in k] == [("30", 46), ("A", None)]
    assert k[0]["kutu"] == [20, 30, 50, 80]  # [x1, y1, x2, y2], bounding box alanı kullanılmaz
    m = sahte_tufts.dis_maskeleri("1")
    assert [d["fdi"] for d in m] == [46, None] and m[0]["maske"].shape == (H, W)
    r = sahte_tufts.atlama_raporu()
    assert r["diş: çok küçük"] == 1 and r["diş: poligon çizilemedi"] == 1 and r["diş: geçersiz numara"] == 1
    assert sahte_tufts.dis_kutulari("2") == []


def test_sesli_dusunme(sahte_tufts):
    assert sahte_tufts.sesli_dusunme("1") == "periapical lesion on number 30"
    assert sahte_tufts.sesli_dusunme("1", "ogrenci") is None  # boş metin -> None


def test_zip_kaynagi_klasorle_ayni_sonucu_verir(sahte_tufts, tmp_path):
    import zipfile
    kok = sahte_tufts.kok
    zkok = tmp_path / "zipli"
    zkok.mkdir()
    for alt in ("Radiographs", "Expert", "Student", "Segmentation"):
        with zipfile.ZipFile(zkok / f"{alt}.zip", "w") as z:
            for p in (kok / alt).rglob("*"):
                if p.is_file():
                    z.write(p, p.relative_to(kok).as_posix())
    v = TuftsVeri(zkok)
    assert v.tufts_listele() == ["1", "2"]
    assert v.dis_kutulari("1")[0]["kutu"] == [20, 30, 50, 80]
    assert np.allclose(v.goz_haritasi_yukle("1"), sahte_tufts.goz_haritasi_yukle("1"))


def test_veri_yoksa_anlasilir_hata(tmp_path):
    with pytest.raises(FileNotFoundError):
        TuftsVeri(tmp_path / "yok").tufts_listele()


# ------------------------------------------------------------------ gerçek veri (isteğe bağlı)

GERCEK = os.environ.get("TUFTS_KOK")


@pytest.mark.skipif(not (GERCEK and Path(GERCEK).exists()), reason="gerçek Tufts verisi yok (TUFTS_KOK)")
def test_gercek_veri_3_goruntuda_boyutlar():
    v = TuftsVeri(GERCEK)
    for k in v.tufts_listele()[:3]:
        H_, W_ = v.goruntu_yukle(k).shape
        assert v.goz_haritasi_yukle(k).shape == (H_, W_)
        for a in v.anormallik_maskeleri(k):
            assert a["maske"].shape == (H_, W_)
        for d in v.dis_maskeleri(k):
            assert d["maske"].shape == (H_, W_)
