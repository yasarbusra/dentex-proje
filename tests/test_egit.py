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


# --- dis_tahmin() (src/train/tahmin.py, K2-D1). Ultralytics/model gerektirmez: sahte sonuç nesnesi ---
import types

from src.postprocess.numaralandirma import son_islem
from src.train import tahmin


def sahte_sonuc(xyxy, conf, cls, boyut=(1300, 2800)):
    kutular = types.SimpleNamespace(xyxy=xyxy, conf=conf, cls=cls)
    return types.SimpleNamespace(boxes=kutular, orig_shape=boyut)


def test_sinif_fdi_donusumu_ve_s4_alanlari():
    s = sahte_sonuc([[100, 200, 180, 400], [2000, 700, 2080, 900]], [0.9, 0.8], [0, 21])
    liste = tahmin.sonuctan_liste(s)
    assert [d["fdi"] for d in liste] == [11, 36]  # sınıf 0 -> 11, sınıf 21 -> 36 (D-03)
    for d in liste:
        assert set(d) == {"fdi", "guven", "kutu", "ikinci_fdi", "duzeltildi"}
        assert d["ikinci_fdi"] is None and d["duzeltildi"] is False


def test_guvene_gore_azalan_sirali():
    s = sahte_sonuc([[0, 0, 10, 10], [20, 0, 30, 10], [40, 0, 50, 10]], [0.3, 0.9, 0.6], [1, 2, 3])
    assert [d["guven"] for d in tahmin.sonuctan_liste(s)] == [0.9, 0.6, 0.3]


def test_kutu_goruntu_sinirina_kirpilir():
    s = sahte_sonuc([[-5, -3, 2900, 1400]], [0.5], [4], boyut=(1300, 2800))
    assert tahmin.sonuctan_liste(s)[0]["kutu"] == [0.0, 0.0, 2800.0, 1300.0]


def test_bos_sonuc():
    assert tahmin.sonuctan_liste(sahte_sonuc([], [], [])) == []


def test_dis_tahmin_ayarlari_modele_iletir(monkeypatch):
    cagri = {}

    class SahteModel:
        def predict(self, kaynak, **kw):
            cagri.update(kw, kaynak=kaynak)
            return [sahte_sonuc([[10, 10, 50, 90]], [0.7], [12])]

    monkeypatch.setattr(tahmin, "_model", lambda agirlik: SahteModel())
    liste = tahmin.dis_tahmin("r.png", "w.pt", conf=0.25)
    assert liste[0]["fdi"] == 25
    assert cagri["agnostic_nms"] is True and cagri["conf"] == 0.25
    assert cagri["iou"] == 0.7 and cagri["imgsz"] == 1024 and cagri["kaynak"] == "r.png"


def test_cikti_son_islem_girdisi_olarak_kullanilabilir():
    s = sahte_sonuc([[1050, 600, 1110, 760], [1130, 600, 1190, 760]], [0.9, 0.4], [16, 16])  # iki "31"
    duzeltilmis = son_islem(tahmin.sonuctan_liste(s))
    assert sorted(d["fdi"] for d in duzeltilmis) == [31, 32]
