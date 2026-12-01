"""Kategori eşlemesi (K4-C1). Gerçek configs/kategori_esleme.yaml ve sahte YAML'larla; Tufts verisi gerekmez."""
import copy

import pytest
import yaml

from src.common.sabitler import TANI_ADLARI
from src.tufts.esleme import ESLEME_YAML, esleme_dogrula, esleme_oku


@pytest.fixture
def e():
    return esleme_oku()


@pytest.fixture
def ham():
    return yaml.safe_load(ESLEME_YAML.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ alınan kararlar (docs/TUFTS_VERI_YAPISI.md §11)

def test_periapikal_ana_analiz(e):
    assert e.dentex_tani("Periapical") == "periapikal lezyon"
    assert e.analiz("Periapical") == "ana"
    assert e.ana_tanilar() == ["periapikal lezyon"]


def test_perikoronal_yalniz_kesifte_gomulu_dis(e):
    assert e.analiz("Pericoronal") == "kesif"
    assert e.dentex_tani("Pericoronal") is None  # ana analize girmez
    assert e.dentex_tani("Pericoronal", kesif=True) == "gömülü diş"
    assert e.kesif_tanilari() == ["gömülü diş"]


@pytest.mark.parametrize("kat", ["Non-Odontogenic", "Inter-Radicular"])
def test_eslesmeyenler_disarida(e, kat):
    assert e.analiz(kat) == "disarida"
    assert e.dentex_tani(kat) is None and e.dentex_tani(kat, kesif=True) is None


def test_curuk_ve_derin_curuk_degerlendirilemez(e):
    assert e.degerlendirilemez() == ["çürük", "derin çürük"]
    for t in ("çürük", "derin çürük"):
        assert e.tanilar[t] == {"tufts_karsiligi": None, "durum": "degerlendirilemez"}


def test_dort_tani_ve_dort_tufts_kategorisi_tam(e):
    assert set(e.tanilar) == set(TANI_ADLARI)
    assert set(e.kategoriler) == {"Periapical", "Pericoronal", "Non-Odontogenic", "Inter-Radicular"}
    # her DENTEX tanısı tam olarak bir gruba düşer
    gruplar = e.ana_tanilar() + e.kesif_tanilari() + e.degerlendirilemez()
    assert sorted(gruplar) == sorted(TANI_ADLARI)


def test_bilinmeyen_kategori_none(e):
    assert not e.bilinen("Cyst") and e.dentex_tani("Cyst") is None and e.analiz("Cyst") is None


# ------------------------------------------------------------------ doğrulayıcı hatalı dosyaları yakalar

def _boz(ham, yol, deger):
    v = copy.deepcopy(ham)
    d = v
    for k in yol[:-1]:
        d = d[k]
    d[yol[-1]] = deger
    return v


@pytest.mark.parametrize("yol,deger", [
    (("tufts_kategoriler", "Periapical", "dentex_tani"), "kist"),                     # bilinmeyen tanı
    (("tufts_kategoriler", "Periapical", "analiz"), "belki"),                         # bilinmeyen analiz türü
    (("tufts_kategoriler", "Non-Odontogenic", "dentex_tani"), "çürük"),               # dışarıda ama tanılı
    (("dentex_tanilari", "çürük", "tufts_karsiligi"), "Periapical"),                  # değerlendirilemez ama karşılıklı
    (("dentex_tanilari", "periapikal lezyon", "durum"), "kesif"),                     # iki bölüm tutarsız
    (("dentex_tanilari", "gömülü diş", "tufts_karsiligi"), "Inter-Radicular"),        # yanlış karşılık
])
def test_tutarsiz_esleme_hata_verir(ham, yol, deger):
    with pytest.raises(ValueError):
        esleme_dogrula(_boz(ham, yol, deger))


def test_eksik_tani_hata_verir(ham):
    v = copy.deepcopy(ham)
    del v["dentex_tanilari"]["derin çürük"]
    with pytest.raises(ValueError):
        esleme_dogrula(v)


def test_dosya_yoksa_hata(tmp_path):
    with pytest.raises(FileNotFoundError):
        esleme_oku(tmp_path / "yok.yaml")


def test_sahte_yaml_dosyadan_okunur(tmp_path, ham):
    p = tmp_path / "e.yaml"
    p.write_text(yaml.safe_dump(ham, allow_unicode=True), encoding="utf-8")
    assert esleme_oku(p).dentex_tani("Periapical") == "periapikal lezyon"
