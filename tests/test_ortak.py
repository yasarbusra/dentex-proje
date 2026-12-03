"""Ortak modül testleri: sabitler ve yollar (S0), deney kaydı (S11)."""
import csv
import pathlib

import pytest

from src.common import deney_kaydi, sabitler
from src.common.yollar import drive_kok

BASLIK = "deney_id,tarih,kim,ayar_dosyasi,imgsz,augmentasyonlar,seed,dogrulama_skoru,metrik_adi,agirlik_drive_yolu,notlar"
VARSAYILAN = pathlib.Path("/content/drive/MyDrive/dentex_proje")


def oku(yol):
    with open(yol, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def dosya_yaz(kok, ad, metin):
    yol = kok / "deneyler" / ad
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(metin, encoding="utf-8")
    return yol


def test_sabitler():
    assert sabitler.TANI_ADLARI == ["çürük", "derin çürük", "periapikal lezyon", "gömülü diş"]
    assert (sabitler.SEED, sabitler.GORUNTU_BOYUTU) == (42, 1024)


@pytest.mark.parametrize("deger", [None, ""])
def test_drive_kok_varsayilan(monkeypatch, deger):
    if deger is None:
        monkeypatch.delenv("PROJE_DRIVE_KOK", raising=False)
    else:
        monkeypatch.setenv("PROJE_DRIVE_KOK", deger)
    assert drive_kok() == VARSAYILAN


def test_drive_kok_ortam_degiskeni(monkeypatch, tmp_path):
    monkeypatch.setenv("PROJE_DRIVE_KOK", str(tmp_path))
    assert drive_kok() == tmp_path


def test_sutunlar_s11():
    assert ",".join(deney_kaydi.SUTUNLAR) == BASLIK


def test_kaydet_kendi_dosyasina_yazar(tmp_path):
    yol = deney_kaydi.kaydet("K3", kok=tmp_path, deney_id="a", notlar="virgüllü, \"tırnaklı\" not")
    deney_kaydi.kaydet("k3", kok=tmp_path, deney_id="b")
    assert yol == tmp_path / "deneyler" / "K3.csv"
    assert [(s["deney_id"], s["kim"]) for s in oku(yol)] == [("a", "K3"), ("b", "K3")]
    assert oku(yol)[0]["notlar"] == 'virgüllü, "tırnaklı" not'
    assert yol.read_text(encoding="utf-8").startswith(BASLIK + "\n")
    assert b"\r" not in yol.read_bytes()


@pytest.mark.parametrize("kim", ["K7", "", "../kacak", None])
def test_kaydet_gecersiz_kisi(tmp_path, kim):
    with pytest.raises(ValueError):
        deney_kaydi.kaydet(kim, kok=tmp_path, deney_id="a")
    assert not list(tmp_path.rglob("*.csv"))


def test_kaydet_bilinmeyen_sutun(tmp_path):
    with pytest.raises(ValueError):
        deney_kaydi.kaydet("K1", kok=tmp_path, skor=1)


def test_kaydet_satir_sonu_eksik_dosya(tmp_path):
    yol = dosya_yaz(tmp_path, "K1.csv", BASLIK + "\neski,,K1,,,,,,,,")
    deney_kaydi.kaydet("K1", kok=tmp_path, deney_id="yeni")
    assert [s["deney_id"] for s in oku(yol)] == ["eski", "yeni"]


def test_kaydet_farkli_baslikli_dosyaya_eklemez(tmp_path):
    yol = dosya_yaz(tmp_path, "K1.csv", "deney_id,kim\n")
    with pytest.raises(ValueError):
        deney_kaydi.kaydet("K1", kok=tmp_path, deney_id="a")
    assert yol.read_text(encoding="utf-8") == "deney_id,kim\n"


def test_birlestir(tmp_path):
    deney_kaydi.kaydet("K3", kok=tmp_path, deney_id="c")
    dosya_yaz(tmp_path, "K2.csv", "\ufeff" + BASLIK + "\r\nb,,K2,,,,,,,,\r\n")  # Excel çıktısı
    dosya_yaz(tmp_path, "K4.csv", "")
    cikti = deney_kaydi.birlestir(tmp_path)
    assert cikti == tmp_path / "deneyler.csv"
    assert [s["deney_id"] for s in oku(cikti)] == ["b", "c"]


@pytest.mark.parametrize("metin", ["deney_id,kim\na,K1\n", BASLIK + "\n" + "x," * 11 + "x\n", BASLIK + "\na,K1\n"])
def test_birlestir_bozuk_dosyada_eski_ciktiyi_korur(tmp_path, metin):
    (tmp_path / "deneyler.csv").write_text("ONCEKI\n", encoding="utf-8")
    dosya_yaz(tmp_path, "K1.csv", metin)
    with pytest.raises(ValueError, match="K1.csv"):
        deney_kaydi.birlestir(tmp_path)
    assert (tmp_path / "deneyler.csv").read_text(encoding="utf-8") == "ONCEKI\n"


def test_depodaki_deney_dosyalari_birlesir(tmp_path):
    for p in deney_kaydi.KOK.glob("deneyler/K*.csv"):
        dosya_yaz(tmp_path, p.name, p.read_text(encoding="utf-8"))
    assert all(s["kim"] in deney_kaydi.KISILER for s in oku(deney_kaydi.birlestir(tmp_path)))
