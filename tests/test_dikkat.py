"""K1-J2: EigenCAM letterbox geri dönüşümü ve S10 çıkış sözleşmesi birim testleri."""
from __future__ import annotations

import numpy as np
import pytest
import torch
from ultralytics import YOLO

from src.dikkat.eigencam import (
    eigencam_haritasi,
    letterbox_geri_al,
    letterbox_hazirla,
)


def test_letterbox_dolgu_kirpma_ve_sentetik_tepe_koordinati():
    """Bilinen bir noktada tepe yapan sentetik harita, dolgu kırpıldıktan sonra orijinal koordinatta tepe yapmalıdır."""
    orijinal_h, orijinal_w = 500, 1000
    hedef_boyut = 1000
    goruntu = np.zeros((orijinal_h, orijinal_w), dtype=np.uint8)

    tuval, dolgu, boyut = letterbox_hazirla(goruntu, hedef_boyut=hedef_boyut)
    ust, alt, sol, sag = dolgu

    assert boyut == (orijinal_h, orijinal_w)
    assert tuval.shape == (hedef_boyut, hedef_boyut, 3)
    # 1000x500 -> 1000x1000 ölçeklemede üst ve alt 250 px dolgu olmalı
    assert ust == 250 and alt == 250
    assert sol == 0 and sag == 0

    # Orijinal görüntüde (y=150, x=800) noktası letterbox tuvalinde (y=250+150=400, x=800) konumundadır.
    # Ayrıca dolgu bölgesine (y=50, x=200) yüksek sahte bir değer koyup kırpıldığını test edelim.
    sentetik_kare = np.zeros((hedef_boyut, hedef_boyut), dtype=np.float32)
    sentetik_kare[50, 200] = 999.0   # dolgu alanı -> kırpılıp atılmalı
    sentetik_kare[400, 800] = 10.0   # gerçek görüntü içindeki hedef tepe noktası

    sonuc = letterbox_geri_al(sentetik_kare, dolgu, boyut)

    assert sonuc.shape == (orijinal_h, orijinal_w)
    assert sonuc.dtype == np.float32
    assert float(sonuc.min()) >= 0.0
    assert np.isclose(float(sonuc.sum()), 1.0, atol=1e-5)

    tepe_y, tepe_x = np.unravel_index(int(np.argmax(sonuc)), sonuc.shape)
    assert abs(tepe_y - 150) <= 1
    assert abs(tepe_x - 800) <= 1


def test_eigencam_haritasi_sozlesme_s10(tmp_path):
    """S10: eigencam_haritasi HxW float32, negatifsiz ve toplamı 1.0 döndürür."""
    # Küçük rastgele ağırlıklı YOLOv8n modeli oluştur (internet indirimi olmadan hızlı test)
    from ultralytics.nn.tasks import DetectionModel

    model = DetectionModel("yolov8n.yaml", nc=4, verbose=False)
    agirlik_yolu = tmp_path / "mini_tani.pt"
    torch.save({"model": model.half()}, agirlik_yolu)

    gri_goruntu = np.random.RandomState(42).randint(0, 255, size=(320, 640), dtype=np.uint8)
    harita_gri = eigencam_haritasi(str(agirlik_yolu), gri_goruntu, katman="model.15", imgsz=320)

    assert harita_gri.shape == (320, 640)
    assert harita_gri.dtype == np.float32
    assert float(harita_gri.min()) >= 0.0
    assert np.isclose(float(harita_gri.sum()), 1.0, atol=1e-5)

    rgb_goruntu = np.stack([gri_goruntu] * 3, axis=-1)
    harita_rgb = eigencam_haritasi(str(agirlik_yolu), rgb_goruntu, katman="model.18", imgsz=320)
    assert harita_rgb.shape == (320, 640)
    assert np.isclose(float(harita_rgb.sum()), 1.0, atol=1e-5)


def test_eigencam_gecersiz_girdiler(tmp_path):
    """Olmayan ağırlık veya geçersiz katman adında açıklayıcı hata fırlatır."""
    goruntu = np.zeros((100, 200), dtype=np.uint8)
    with pytest.raises(FileNotFoundError):
        eigencam_haritasi(str(tmp_path / "yok.pt"), goruntu, "model.15")

    from ultralytics.nn.tasks import DetectionModel

    model = DetectionModel("yolov8n.yaml", nc=4, verbose=False)
    agirlik_yolu = tmp_path / "mini.pt"
    torch.save({"model": model.half()}, agirlik_yolu)

    with pytest.raises(ValueError):
        eigencam_haritasi(str(agirlik_yolu), goruntu, "model.999")
