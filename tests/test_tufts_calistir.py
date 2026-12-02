"""K4-E1 iskeleti: Tufts'ta parçalı, yeniden başlatılabilir çalıştırma. Gerçek model ve veri gerekmez:
akış (S7) sahte bir fonksiyonla, Tufts küçük sahte bir klasörle (ya da zip'le) taklit edilir."""
import json
import zipfile
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from src.tufts import calistir as c
from src.tufts.yukle import TuftsVeri

W, H = 40, 20
N = 250


def _tufts(kok: Path, n=N) -> Path:
    r = np.random.RandomState(0)
    (kok / "Radiographs").mkdir(parents=True)
    for i in range(1, n + 1):
        Image.fromarray(r.randint(0, 255, (H, W), dtype=np.uint8)).save(kok / "Radiographs" / f"{i}.JPG")
    return kok


@pytest.fixture
def ortam(tmp_path):
    kok = _tufts(tmp_path / "Tufts")
    ayar = tmp_path / "ayar"
    ayar.mkdir()
    dosyalar = {}
    for ad, icerik in [("dis.pt", b"dis"), ("tani.pt", b"tani"), ("esik_dis.yaml", b"conf: 0.25\nagnostic_nms: true\n"),
                       ("esik_tani.yaml", b"conf_rapor: 0.3\n")]:
        (ayar / ad).write_bytes(icerik)
        dosyalar[ad] = ayar / ad
    return {"veri": TuftsVeri(kok), "kok": kok, "cikti": tmp_path / "tufts_rapor", "ayar": dosyalar}


class SahteAkis:
    """S7 imzası. Her görüntü için boş bulgulu, S6'ya uyan bir rapor yazar; çağrıları kaydeder."""

    def __init__(self, ad=lambda p: f"{p.stem}.json", boyut=None, yazma=False):
        self.cagrilar, self.ad, self.boyut, self.yazma = [], ad, boyut, yazma
        self.baytlar = {}

    def __call__(self, goruntu_yollari, cikti_klasoru, dis_agirlik, tani_agirlik, esik_dis="configs/esik_dis.yaml",
                 esik_tani="configs/esik_tani.yaml", gorsel=True):
        self.cagrilar.append({"yollar": list(goruntu_yollari), "gorsel": gorsel, "esik_dis": esik_dis,
                              "esik_tani": esik_tani, "dis": dis_agirlik, "tani": tani_agirlik})
        yazilan = []
        for y in map(Path, goruntu_yollari):
            self.baytlar[y.name] = y.read_bytes()
            if self.yazma:
                continue
            w, h = self.boyut or Image.open(y).size
            hedef = Path(cikti_klasoru) / self.ad(y)
            hedef.write_text(json.dumps({"goruntu": y.name, "genislik": w, "yukseklik": h,
                                         "model": {"dis": "d", "tani": "t"}, "bulgular": []}), encoding="utf-8")
            yazilan.append(str(hedef))
        return yazilan


def _calistir(o, akis, **ek):
    a = o["ayar"]
    return c.tufts_calistir(o["cikti"], a["dis.pt"], a["tani.pt"], a["esik_dis.yaml"], a["esik_tani.yaml"],
                            akis=akis, veri=o["veri"], **ek)


def _parca_no(cagri):
    return (int(Path(cagri["yollar"][0]).stem) - 1) // c.PARCA


# ------------------------------------------------------------------ parçalar ve yeniden başlatma

def test_250_goruntu_3_parca_250_rapor(ortam):
    akis = SahteAkis()
    kayit = _calistir(ortam, akis)
    assert [len(x["yollar"]) for x in akis.cagrilar] == [100, 100, 50]
    assert len(list(ortam["cikti"].glob("*.json"))) == N + 1  # + calistirma_kaydi.json
    assert kayit["toplam_goruntu"] == kayit["gecerli_rapor"] == N
    assert kayit["calistirmalar"][-1]["calisan_parcalar"] == [0, 1, 2]


def test_akis_daima_gorsel_kapali_ve_verilen_ayarlarla_cagrilir(ortam):
    akis = SahteAkis()
    _calistir(ortam, akis)
    a = ortam["ayar"]
    for x in akis.cagrilar:
        assert x["gorsel"] is False
        assert (x["dis"], x["tani"], x["esik_dis"], x["esik_tani"]) == tuple(
            str(a[k]) for k in ("dis.pt", "tani.pt", "esik_dis.yaml", "esik_tani.yaml"))


def test_ikinci_calistirmada_akis_hic_cagrilmaz(ortam):
    _calistir(ortam, SahteAkis())
    akis = SahteAkis()
    kayit = _calistir(ortam, akis)
    assert akis.cagrilar == []
    assert kayit["calistirmalar"][-1]["atlanan_parcalar"] == [0, 1, 2]
    assert len(kayit["calistirmalar"]) == 2


def test_silinen_ya_da_bozuk_rapor_yalniz_kendi_parcasini_calistirir(ortam):
    _calistir(ortam, SahteAkis())
    (ortam["cikti"] / "5.json").unlink()                                  # parça 0
    (ortam["cikti"] / "230.json").write_text('{"goruntu": "230.JPG", "gen', encoding="utf-8")  # parça 2, yarım
    akis = SahteAkis()
    kayit = _calistir(ortam, akis)
    assert sorted(_parca_no(x) for x in akis.cagrilar) == [0, 2]
    assert kayit["gecerli_rapor"] == N


def test_yanlis_boyutlu_rapor_parcayi_bitmis_saydirmaz(ortam):
    _calistir(ortam, SahteAkis())
    rapor = ortam["cikti"] / "150.json"
    d = json.loads(rapor.read_text(encoding="utf-8"))
    d["genislik"], d["yukseklik"] = 1400, 700                              # kutular başka koordinatta olurdu
    rapor.write_text(json.dumps(d), encoding="utf-8")
    akis = SahteAkis()
    _calistir(ortam, akis)
    assert [_parca_no(x) for x in akis.cagrilar] == [1]


def test_akis_raporu_yanlis_boyutla_yazarsa_hata(ortam):
    with pytest.raises(RuntimeError, match="parça 0"):
        _calistir(ortam, SahteAkis(boyut=(1400, 700)))


def test_akis_rapor_yazmazsa_hata(ortam):
    with pytest.raises(RuntimeError, match="raporu yok"):
        _calistir(ortam, SahteAkis(yazma=True))


def test_dosya_adinda_uzanti_olsa_da_kimlik_goruntu_alanindan_bulunur(ortam):
    """S6 belirsizliği: '<goruntu_adi>.json' = '12.json' mı '12.JPG.json' mı? İkisi de çalışmalı."""
    _calistir(ortam, SahteAkis(ad=lambda p: f"{p.name}.json"))
    assert (ortam["cikti"] / "12.JPG.json").is_file()
    akis = SahteAkis()
    _calistir(ortam, akis)
    assert akis.cagrilar == []
    assert c.raporlar(ortam["cikti"], ortam["veri"])["12"].name == "12.JPG.json"


def test_ayni_kimlige_iki_rapor_varsa_parca_temizlenip_yeniden_yazilir(ortam):
    _calistir(ortam, SahteAkis())
    (ortam["cikti"] / "7.JPG.json").write_text((ortam["cikti"] / "7.json").read_text(encoding="utf-8"),
                                                 encoding="utf-8")
    akis = SahteAkis()
    _calistir(ortam, akis)
    assert [_parca_no(x) for x in akis.cagrilar] == [0]
    assert not (ortam["cikti"] / "7.JPG.json").exists()


# ------------------------------------------------------------------ geçici dosyalar

def test_gecici_dosyalar_orijinal_baytlarla_yazilir_ve_silinir(ortam):
    akis = SahteAkis()
    _calistir(ortam, akis, n=5)
    for ad, bayt in akis.baytlar.items():
        assert bayt == (ortam["kok"] / "Radiographs" / ad).read_bytes()   # yeniden kodlama yok
    assert all(not Path(y).exists() for x in akis.cagrilar for y in x["yollar"])


def test_zip_kaynakla_da_calisir(tmp_path, ortam):
    kok = tmp_path / "TuftsZip"
    kok.mkdir()
    with zipfile.ZipFile(kok / "Radiographs.zip", "w") as z:
        for i in range(1, 11):
            z.write(ortam["kok"] / "Radiographs" / f"{i}.JPG", f"Radiographs/{i}.JPG")
    o = dict(ortam, veri=TuftsVeri(kok), cikti=tmp_path / "zip_rapor")
    akis = SahteAkis()
    kayit = _calistir(o, akis, parca=4)
    assert [len(x["yollar"]) for x in akis.cagrilar] == [4, 4, 2]
    assert kayit["gecerli_rapor"] == 10
    assert akis.baytlar["3.JPG"] == (ortam["kok"] / "Radiographs" / "3.JPG").read_bytes()


# ------------------------------------------------------------------ ayar kanıtı (MD5)

def test_kayitta_ayar_md5leri_var(ortam):
    kayit = _calistir(ortam, SahteAkis(), n=3)
    disk = json.loads((ortam["cikti"] / c.KAYIT_ADI).read_text(encoding="utf-8"))
    assert disk["ayarlar"] == kayit["ayarlar"]
    assert disk["ayarlar"]["dis_agirlik"]["md5"] == c.md5(ortam["ayar"]["dis.pt"])
    assert set(disk["ayarlar"]) == {"dis_agirlik", "tani_agirlik", "esik_dis", "esik_tani"}
    assert disk["gorsel"] is False


def test_farkli_agirlikla_devam_etmek_hata(ortam):
    _calistir(ortam, SahteAkis(), n=3)
    ortam["ayar"]["esik_tani.yaml"].write_bytes(b"conf_rapor: 0.2\n")     # eşik değişti
    with pytest.raises(ValueError, match="başka ağırlık/eşik"):
        _calistir(ortam, SahteAkis(), n=3)


def test_dondurulmus_md5_tutmazsa_hata(ortam):
    with pytest.raises(ValueError, match="dondurulmuş"):
        _calistir(ortam, SahteAkis(), n=3, beklenen_md5={"dis_agirlik": "0" * 32})
    dogru = {k: c.md5(ortam["ayar"][d]) for k, d in [("dis_agirlik", "dis.pt"), ("esik_dis", "esik_dis.yaml")]}
    assert _calistir(ortam, SahteAkis(), n=3, beklenen_md5=dogru)["gecerli_rapor"] == 3


# ------------------------------------------------------------------ K4-F1 için diş tahminleri

def test_dis_tahminleri_yazilir_ve_yeniden_baslatmada_atlanir(ortam, tmp_path):
    cagri = []

    def tahmin(yol, agirlik, conf, agnostic_nms, **ek):
        cagri.append((Path(yol).name, conf, agnostic_nms, ek))
        return [{"fdi": 36, "guven": 0.9, "kutu": [1, 1, 5, 5], "ikinci_fdi": None, "duzeltildi": False}]

    def son_islem(d):
        return [dict(x, duzeltildi=True) for x in d]

    a, cikti = ortam["ayar"], tmp_path / "disler"
    k = c.dis_tahminleri_calistir(cikti, a["dis.pt"], a["esik_dis.yaml"], tahmin, son_islem, ortam["veri"], n=4)
    assert k["calistirmalar"][-1]["yazilan"] == 4 and cagri[0] == ("1.JPG", 0.25, True, {})  # yaml'da iou yok
    d = json.loads((cikti / "2.json").read_text(encoding="utf-8"))
    assert d["goruntu"] == "2.JPG" and d["disler"][0]["duzeltildi"] is True
    (cikti / "3.json").write_text("{bozuk", encoding="utf-8")
    k = c.dis_tahminleri_calistir(cikti, a["dis.pt"], a["esik_dis.yaml"], tahmin, son_islem, ortam["veri"], n=4)
    assert (k["calistirmalar"][-1]["yazilan"], k["calistirmalar"][-1]["atlanan"]) == (1, 3)


def test_esik_dosyasindaki_iou_ve_imgsz_aynen_gecirilir(ortam, tmp_path):
    esik = tmp_path / "esik_dis_tam.yaml"
    esik.write_text("conf: 0.31\niou: 0.6\nimgsz: 1280\nagnostic_nms: true\n", encoding="utf-8")
    cagri = []

    def tahmin(yol, agirlik, conf, agnostic_nms, **ek):
        cagri.append((conf, agnostic_nms, ek))
        return []

    c.dis_tahminleri_calistir(tmp_path / "d", ortam["ayar"]["dis.pt"], esik, tahmin, lambda d: d, ortam["veri"], n=1)
    assert cagri == [(0.31, True, {"iou": 0.6, "imgsz": 1280})]
