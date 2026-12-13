import json
from pathlib import Path
import numpy as np
from PIL import Image
from src.hata_analizi.paneller import panel_ciz, panel_rapordan_ciz


def test_panel_ciz_dentex_gozsuz(tmp_path: Path):
    img = np.full((120, 240, 3), 100, dtype=np.uint8)
    bulgular = [{"dis": 36, "tani": "çürük", "guven": 0.85, "kutu": [20.0, 20.0, 80.0, 90.0], "dusuk_guven": False}]
    dikkat = np.random.rand(120, 240).astype(np.float32)
    cikti = tmp_path / "panel_dentex.png"

    res = panel_ciz(img, bulgular, dikkat_haritasi=dikkat, goz_haritasi=None, baslik="Test", cikti_yolu=cikti)
    assert isinstance(res, Image.Image)
    assert cikti.exists() and cikti.stat().st_size > 1000
    assert res.size[0] > res.size[1]


def test_panel_rapordan_ciz_tufts_uyumlu(tmp_path: Path):
    img = np.full((100, 200, 3), 80, dtype=np.uint8)
    rapor_yol = tmp_path / "ornek.json"
    rapor_yol.write_text(json.dumps({
        "goruntu": "ornek.png",
        "genislik": 200,
        "yukseklik": 100,
        "model": {"dis": "d.pt", "tani": "t.pt", "conf_rapor": 0.3},
        "bulgular": [{"dis": None, "tani": "periapikal lezyon", "guven": 0.6, "kutu": [10, 10, 50, 50], "dusuk_guven": True}],
    }), encoding="utf-8")
    npy_yol = tmp_path / "dikkat.npy"
    np.save(npy_yol, np.ones((100, 200), dtype=np.float32))
    goz = np.ones((100, 200), dtype=np.float32)
    cikti = tmp_path / "panel_tufts.png"

    res = panel_rapordan_ciz(img, rapor_yol, dikkat_npy_yolu=npy_yol, goz_haritasi=goz, cikti_yolu=cikti)
    assert cikti.exists() and res.size[0] > res.size[1]
