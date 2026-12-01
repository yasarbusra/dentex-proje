"""GPU ve Ultralytics gerektirmeyen testler (K2-A6)."""
import pytest

from src.train.egit import ayar_oku


def test_yaml_okunur():
    a = ayar_oku("configs/dis_bulucu.yaml")
    assert a["imgsz"] == 1024 and a["fliplr"] == 0.0 and a["seed"] == 42


def test_tani_ayari_dis_ile_ayni():
    d, t = ayar_oku("configs/dis_bulucu.yaml"), ayar_oku("configs/tani_bulucu.yaml")
    assert d == t


def test_fliplr_acilirsa_hata():
    with pytest.raises(ValueError):
        ayar_oku("configs/dis_bulucu.yaml", fliplr=0.5)


def test_fliplr_eksikse_hata(tmp_path):
    (tmp_path / "a.yaml").write_text("imgsz: 1024\n")
    with pytest.raises(ValueError):
        ayar_oku(tmp_path / "a.yaml")


def test_ek_ayar_ustune_yazar():
    assert ayar_oku("configs/dis_bulucu.yaml", epochs=10)["epochs"] == 10
