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


# --- Drive yedeği (GPU / Drive gerektirmez; tmp klasörlerle) ---
from src.train import egit as egit_mod


def _yerel_kur(kok):
    (kok / "weights").mkdir(parents=True)
    (kok / "weights" / "last.pt").write_bytes(b"son")
    (kok / "weights" / "best.pt").write_bytes(b"eniyi")
    (kok / "epoch_log.txt").write_text("[x] dönem 1/5\n", encoding="utf-8")
    return kok


def test_drive_yedekle_kopyalar(tmp_path):
    yerel, drive = _yerel_kur(tmp_path / "yerel"), tmp_path / "drive"
    assert egit_mod.drive_yedekle(yerel, drive) == []
    assert (drive / "weights" / "last.pt").read_bytes() == b"son"
    assert (drive / "weights" / "best.pt").read_bytes() == b"eniyi"
    assert (drive / "epoch_log.txt").exists()
    assert not (drive / "results.csv").exists()  # yerelde olmayan atlanır


def test_drive_yedekle_gecici_hatada_yeniden_dener(tmp_path, monkeypatch):
    yerel, drive = _yerel_kur(tmp_path / "yerel"), tmp_path / "drive"
    gercek, sayac = egit_mod.shutil.copyfile, {"n": 0}

    def bazen_bozuk(a, b):
        sayac["n"] += 1
        if sayac["n"] == 1:
            raise OSError(95, "Operation not supported")
        return gercek(a, b)

    monkeypatch.setattr(egit_mod.shutil, "copyfile", bazen_bozuk)
    assert egit_mod.drive_yedekle(yerel, drive, bekle=0) == []
    assert (drive / "weights" / "last.pt").read_bytes() == b"son"


def test_drive_yedekle_hata_firlatmaz(tmp_path, monkeypatch):
    yerel, drive = _yerel_kur(tmp_path / "yerel"), tmp_path / "drive"

    def hep_bozuk(a, b):
        raise OSError(95, "Operation not supported")

    monkeypatch.setattr(egit_mod.shutil, "copyfile", hep_bozuk)
    kalan = egit_mod.drive_yedekle(yerel, drive, bekle=0)  # eğitimi öldürmemeli
    assert "weights/last.pt" in kalan and "weights/best.pt" in kalan


def test_drive_geri_al_yerelde_olmayani_getirir(tmp_path):
    drive, yerel = _yerel_kur(tmp_path / "drive"), tmp_path / "yerel"
    egit_mod.drive_geri_al(drive, yerel)
    assert (yerel / "weights" / "last.pt").read_bytes() == b"son"
