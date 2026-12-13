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


# --- Tufts dikkat haritaları (src/dikkat/tufts_haritalari.py, K2-I). Tufts, GPU ve model gerektirmez: sahte veri ---
import json

import numpy as np
import pytest

from src.dikkat import tufts_haritalari as th


class SahteTufts:
    def __init__(self, n=5, boyut=(8, 12)):
        self.k, self.boyut = [f"{i}" for i in range(1, n + 1)], boyut

    def tufts_listele(self):
        return list(self.k)

    def goruntu_yukle(self, kimlik):
        return np.full(self.boyut, int(kimlik), dtype=np.uint8)


def duzgun_harita(agirlik, goruntu, katman):
    h = np.random.default_rng(int(goruntu[0, 0])).random(goruntu.shape[:2]).astype(np.float32)
    return (h / h.sum(dtype=np.float64)).astype(np.float32)


def _agirlik(tmp_path):
    a = tmp_path / "tani_bulucu_final.pt"
    a.write_bytes(b"agirlik")
    return a


def test_tufts_haritalari_s10_dosyalari(tmp_path):
    a = _agirlik(tmp_path)
    kayit = th.tufts_haritalari_uret(tmp_path / "cikti", a, veri=SahteTufts(), parca=2,
                                      yerel_klasor=tmp_path / "yerel", harita_fn=duzgun_harita, bekle=0)
    assert kayit["toplam_harita"] == 5 and kayit["katman"] == "model.15"
    h = np.load(tmp_path / "cikti" / "3.npy")
    assert h.shape == (8, 12) and h.dtype == np.float32 and (h >= 0).all()
    assert abs(float(h.sum(dtype=np.float64)) - 1) < 1e-6
    assert json.loads((tmp_path / "cikti" / "kayit.json").read_text(encoding="utf-8"))["agirlik_md5"] == th.md5(a)


def test_tufts_haritalari_yeniden_baslatinca_atlar(tmp_path):
    a, veri = _agirlik(tmp_path), SahteTufts()
    th.tufts_haritalari_uret(tmp_path / "c", a, veri=veri, n=3, yerel_klasor=tmp_path / "y", harita_fn=duzgun_harita, bekle=0)
    kayit = th.tufts_haritalari_uret(tmp_path / "c", a, veri=veri, yerel_klasor=tmp_path / "y",
                                      harita_fn=duzgun_harita, bekle=0)
    son = kayit["calistirmalar"][-1]
    assert son["atlanan"] == 3 and son["uretilen"] == 2 and kayit["toplam_harita"] == 5


def test_tufts_haritalari_bozuk_harita_yazilmaz(tmp_path):
    def toplam_iki(agirlik, goruntu, katman):
        return np.full(goruntu.shape, 2.0 / goruntu.size, dtype=np.float32)
    with pytest.raises(AssertionError):
        th.tufts_haritalari_uret(tmp_path / "c", _agirlik(tmp_path), veri=SahteTufts(), yerel_klasor=tmp_path / "y",
                                 harita_fn=toplam_iki, bekle=0)
    assert not list((tmp_path / "c").glob("*.npy"))


def test_tufts_haritalari_md5_ve_katman_korunur(tmp_path):
    a = _agirlik(tmp_path)
    with pytest.raises(ValueError):
        th.tufts_haritalari_uret(tmp_path / "c", a, veri=SahteTufts(), beklenen_md5="0" * 32,
                                 yerel_klasor=tmp_path / "y", harita_fn=duzgun_harita)
    th.tufts_haritalari_uret(tmp_path / "c", a, veri=SahteTufts(), n=1, yerel_klasor=tmp_path / "y",
                             harita_fn=duzgun_harita, bekle=0)
    with pytest.raises(ValueError):
        th.tufts_haritalari_uret(tmp_path / "c", a, katman="model.21", veri=SahteTufts(), yerel_klasor=tmp_path / "y",
                                 harita_fn=duzgun_harita, bekle=0)


def test_tufts_haritalari_drive_hatasi_kaydedilir(tmp_path, monkeypatch):
    def bozuk(a, b):
        raise OSError(95, "Operation not supported")
    monkeypatch.setattr(th.shutil, "copyfile", bozuk)
    kayit = th.tufts_haritalari_uret(tmp_path / "c", _agirlik(tmp_path), veri=SahteTufts(), n=2,
                                      yerel_klasor=tmp_path / "y", harita_fn=duzgun_harita, bekle=0)
    assert kayit["calistirmalar"][-1]["yazilamayan"] == ["1", "2"]
    assert (tmp_path / "y" / "1.npy").exists()  # yerel kopya kaybolmaz


def test_hizli_izdusum_tam_svd_ile_ayni():
    rng = np.random.default_rng(0)
    akt = rng.random((2, 16, 6, 7)).astype(np.float32)
    beklenen = []
    for a in akt.copy():
        r = a.reshape(a.shape[0], -1).transpose()
        r = r - r.mean(axis=0)
        _, _, vt = np.linalg.svd(r, full_matrices=True)
        beklenen.append((r @ vt[0, :]).reshape(a.shape[1:]))
    hizli = th.hizli_2d_izdusum(akt.copy())
    for b, h in zip(beklenen, hizli):  # SVD işareti belirsiz: mutlak değerce aynı
        assert np.allclose(np.abs(b), np.abs(h), atol=1e-4)


def test_gecersiz_kim_egitimden_once_hata(monkeypatch):
    import sys
    monkeypatch.setitem(sys.modules, "ultralytics", None)  # YOLO'ya hiç ulaşmadan durmalı
    with pytest.raises(ValueError, match="geçersiz kim"):
        egit_mod.egit("v.yaml", "configs/dis_bulucu.yaml", "deneme", "K7")
