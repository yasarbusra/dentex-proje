import io

import numpy as np
from PIL import Image

from src.data.sizinti import ciftler, md5_tablosu, phash_tablosu


def _rontgen(tohum):
    r = np.random.RandomState(tohum)
    im = np.zeros((300, 800), np.uint8)
    for _ in range(40):  # diş benzeri parlak dikdörtgenler
        x, y = r.randint(0, 760), r.randint(50, 220)
        im[y:y + 60, x:x + 30] = r.randint(120, 255)
    return Image.fromarray(im)


def test_birebir_ve_yeniden_kaydedilmis_kopya_yakalanir(tmp_path):
    for s in ("enum", "disease", "val", "test"):
        (tmp_path / s).mkdir()
    a = _rontgen(0)
    a.save(tmp_path / "enum" / "e1.png")
    a.save(tmp_path / "test" / "t_ayni.png")                       # birebir kopya
    buf = io.BytesIO(); a.save(buf, "JPEG", quality=60)
    Image.open(buf).resize((780, 290)).save(tmp_path / "test" / "t_jpeg.png")  # yeniden kaydedilmiş
    _rontgen(1).save(tmp_path / "test" / "t_farkli.png")
    _rontgen(2).save(tmp_path / "disease" / "d1.png")
    _rontgen(3).save(tmp_path / "val" / "v1.png")
    setler = ("enum", "disease", "val", "test")
    r = ciftler({s: md5_tablosu(tmp_path / s) for s in setler}, {s: phash_tablosu(tmp_path / s) for s in setler})
    yakalanan = {(x["goruntu_a"], x["yontem"]) for x in r}
    assert ("t_ayni.png", "md5") in yakalanan
    assert ("t_jpeg.png", "phash") in yakalanan
    assert not any(x["goruntu_a"] == "t_farkli.png" for x in r)
    assert {x["goruntu_a"] for x in r if x["karar"] == "cikarildi"} == {"t_ayni.png"}
