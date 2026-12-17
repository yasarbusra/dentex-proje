"""DENTEX -> Tufts karşılaştırma tablosu (K4-E3)."""
import pytest

from src.tufts.dusus import SUTUNLAR, dusus_tablosu, fark_araligi, wilson


def _yaz(klasor, dentex, tufts, kati):
    d = klasor / "sonuclar.csv"
    d.write_text("bolme,kosu,duzey,olcut,deger,dogru,toplam,goruntu_sayisi\n" + dentex, encoding="utf-8")
    for ad, (k, n) in (("duyarlilik.csv", tufts), ("duyarlilik_kati.csv", kati)):
        (klasor / ad).write_text(f"dentex_tani,gercek_bulgu,yakalanan,duyarlilik\nçürük,0,0,\n"
                                 f"periapikal lezyon,{n},{k},{k / n:.4f}\n", encoding="utf-8")
    return d


DENTEX = ("test,son_islemli,Duyarlilik,periapikal lezyon,0.2,2,10,5\n"
          "test,son_islemli,DuyarlilikDegiyor,periapikal lezyon,0.5,5,10,5\n"
          "test,son_islemsiz,DuyarlilikDegiyor,periapikal lezyon,0.9,9,10,5\n")


def test_wilson_bilinen_deger():
    assert wilson(5, 10) == pytest.approx((0.2366, 0.7634), abs=1e-4)
    assert wilson(0, 10)[0] == pytest.approx(0) and wilson(10, 10)[1] == pytest.approx(1)
    for k, n in ((1, 0), (3, 2)):
        with pytest.raises(ValueError):
            wilson(k, n)


def test_newcombe_bilinen_deger():   # Newcombe (1998) örneği: 56/70 ile 48/80 -> 0,0524 ... 0,3339
    assert fark_araligi(56, 70, 48, 80) == pytest.approx((0.2, 0.0524, 0.3339), abs=1e-4)


def test_tablo_dogru_satirlari_okur(tmp_path):
    ana, ikincil = dusus_tablosu(_yaz(tmp_path, DENTEX, (30, 100), (20, 100)), tmp_path)
    assert list(ana) == SUTUNLAR
    assert (ana["dentex_yakalanan"], ana["dentex_lezyon"], ana["tufts_yakalanan"]) == (5, 10, 30)   # son_islemli
    assert ana["fark"] == 0.2 and ana["fark_ga_alt"] < 0.2 < ana["fark_ga_ust"]
    assert (ikincil["dentex_yakalanan"], ikincil["tufts_yakalanan"]) == (2, 20)
    assert ikincil["fark"] == ikincil["fark_ga_alt"] == ikincil["fark_ga_ust"] == ""   # kurallar farklı


def test_eksik_satir_hata(tmp_path):
    with pytest.raises(ValueError, match="tek satır"):
        dusus_tablosu(_yaz(tmp_path, DENTEX.split("\n")[0] + "\n", (3, 10), (2, 10)), tmp_path)
