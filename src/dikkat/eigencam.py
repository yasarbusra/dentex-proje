"""YOLOv8 için EigenCAM dikkat haritası üretici (K1-J1, sözleşme S10).

Kullanım:
    from src.dikkat.eigencam import eigencam_haritasi
    harita = eigencam_haritasi("<KOK>/weights/tani_bulucu_final.pt", goruntu, "model.15")
    # -> HxW float32, orijinal röntgen boyutunda, negatifsiz, toplamı 1.0

Tasarım kararları:
- Dikkat haritaları tanı bulucu modelinden çıkarılır (Aşama 2 tanı koyulan dişlerle ilgilidir).
- YOLOv8 forward çıktısı tuple/liste döndürdüğü için ince bir PyTorch sarmalayıcısı ile
  yalnızca ana tahmin tensörü `pytorch-grad-cam` EigenCAM sınıfına verilir.
- Görüntü YOLOv8 letterbox kuralıyla (en-boy oranı korunarak gri dolgu ile) `GORUNTU_BOYUTU`
  (1024x1024) karesine yerleştirilir; üretilen haritadan dolgu bölgeleri kırpılarak
  orijinal röntgen boyutuna (H, W) geri ölçeklenir.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn
from pytorch_grad_cam import EigenCAM
from ultralytics import YOLO

from src.common.sabitler import GORUNTU_BOYUTU


class _YoloSarmalayici(nn.Module):
    """Ultralytics DetectionModel çıktısını tek bir tensöre indirger."""

    def __init__(self, temel_model: nn.Module) -> None:
        super().__init__()
        self.temel_model = temel_model

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        cikti = self.temel_model(x)
        if isinstance(cikti, (tuple, list)):
            return cikti[0]
        return cikti


@lru_cache(maxsize=4)
def _yuklu_yolo_modeli(model_yolu: str) -> nn.Module:
    """Ağırlığı tek sefer yükler ve eval modunda önbellekte tutar."""
    yol = Path(model_yolu)
    if not yol.exists():
        raise FileNotFoundError(f"Model ağırlığı bulunamadı: {yol}")
    yolo_nesnesi = YOLO(str(yol))
    ag = yolo_nesnesi.model
    ag.eval()
    for p in ag.parameters():
        p.requires_grad_(False)
    return ag


def _katman_bul(ag: nn.Module, katman: str) -> nn.Module:
    """'model.15' veya 'model.model.15' gibi katman yolundan ilgili nn.Module nesnesini bulur."""
    if not isinstance(katman, str) or not katman.strip():
        raise ValueError("Katman adı boş olmayan bir metin olmalıdır (ör. 'model.15').")

    ad = katman.strip()
    if ad.startswith("model.model."):
        ad = ad[len("model."):]

    parcalar = ad.split(".")
    nesne: nn.Module = ag
    for parca in parcalar:
        if parca.isdigit() and isinstance(nesne, (nn.Sequential, nn.ModuleList)):
            indeks = int(parca)
            if indeks < 0 or indeks >= len(nesne):
                raise ValueError(f"Katman indeksi sınır dışında: {katman}")
            nesne = nesne[indeks]
        elif hasattr(nesne, parca):
            nesne = getattr(nesne, parca)
        else:
            raise ValueError(f"Modelde '{katman}' katmanı bulunamadı.")
    return nesne


def letterbox_hazirla(
    goruntu: np.ndarray,
    hedef_boyut: int = GORUNTU_BOYUTU,
    dolgu_degeri: int = 114,
) -> tuple[np.ndarray, tuple[int, int, int, int], tuple[int, int]]:
    """Görüntüyü en-boy oranını koruyarak kare letterbox tuvaline yerleştirir.

    Dönüş:
        tuval: (hedef_boyut, hedef_boyut, 3) uint8 RGB görüntü
        dolgu: (ust, alt, sol, sag) piksel cinsinden dolgu kalınlıkları
        orijinal_boyut: (H, W)
    """
    if goruntu is None or not isinstance(goruntu, np.ndarray) or goruntu.size == 0:
        raise ValueError("Geçersiz veya boş görüntü verildi.")

    if goruntu.ndim == 2:
        rgb = cv2.cvtColor(goruntu, cv2.COLOR_GRAY2RGB)
    elif goruntu.ndim == 3 and goruntu.shape[2] == 3:
        rgb = goruntu.copy()
    elif goruntu.ndim == 3 and goruntu.shape[2] == 4:
        rgb = cv2.cvtColor(goruntu, cv2.COLOR_BGRA2RGB)
    else:
        raise ValueError(f"Desteklenmeyen görüntü boyutu: {goruntu.shape}")

    if rgb.dtype != np.uint8:
        maks = float(rgb.max()) if rgb.size > 0 else 1.0
        if maks <= 1.0:
            rgb = np.clip(rgb * 255.0, 0, 255).astype(np.uint8)
        else:
            rgb = np.clip(rgb, 0, 255).astype(np.uint8)

    h, w = rgb.shape[:2]
    olcek = min(hedef_boyut / h, hedef_boyut / w)
    yeni_w = max(1, int(round(w * olcek)))
    yeni_h = max(1, int(round(h * olcek)))

    yeniden = cv2.resize(rgb, (yeni_w, yeni_h), interpolation=cv2.INTER_LINEAR)

    dw = (hedef_boyut - yeni_w) / 2.0
    dh = (hedef_boyut - yeni_h) / 2.0
    ust = int(round(dh - 0.1))
    alt = int(round(dh + 0.1))
    sol = int(round(dw - 0.1))
    sag = int(round(dw + 0.1))

    tuval = cv2.copyMakeBorder(
        yeniden,
        ust,
        alt,
        sol,
        sag,
        cv2.BORDER_CONSTANT,
        value=(dolgu_degeri, dolgu_degeri, dolgu_degeri),
    )
    if tuval.shape[:2] != (hedef_boyut, hedef_boyut):
        tuval = cv2.resize(tuval, (hedef_boyut, hedef_boyut), interpolation=cv2.INTER_LINEAR)

    return tuval, (ust, alt, sol, sag), (h, w)


def letterbox_geri_al(
    harita_kare: np.ndarray,
    dolgu: tuple[int, int, int, int],
    orijinal_boyut: tuple[int, int],
) -> np.ndarray:
    """Kare letterbox ısı haritasından dolguyu kırpar, orijinal (H, W) boyutuna çevirir ve normalize eder."""
    ust, alt, sol, sag = dolgu
    h_kare, w_kare = harita_kare.shape[:2]
    y2 = h_kare - alt if alt > 0 else h_kare
    x2 = w_kare - sag if sag > 0 else w_kare

    kirpilmis = harita_kare[ust:y2, sol:x2]
    if kirpilmis.size == 0:
        raise ValueError("Letterbox kırpma sonrası boş harita oluştu.")

    orijinal_h, orijinal_w = orijinal_boyut
    harita = cv2.resize(
        kirpilmis.astype(np.float32),
        (orijinal_w, orijinal_h),
        interpolation=cv2.INTER_LINEAR,
    )
    harita = np.maximum(harita, 0.0).astype(np.float32)

    toplam = float(harita.sum())
    if toplam > 0.0:
        harita = (harita / toplam).astype(np.float32)
    else:
        harita = np.full((orijinal_h, orijinal_w), 1.0 / (orijinal_h * orijinal_w), dtype=np.float32)

    return harita


def eigencam_haritasi(
    model_yolu: str,
    goruntu: np.ndarray,
    katman: str,
    imgsz: int = GORUNTU_BOYUTU,
) -> np.ndarray:
    """S10: YOLOv8 modelinden verilen katman için EigenCAM dikkat haritası üretir.

    Parametreler:
        model_yolu: YOLOv8 .pt ağırlık dosyası yolu
        goruntu: HxW (gri) veya HxWx3 (RGB/BGR) numpy dizisi
        katman: Hedef katman yolu (ör. 'model.15', 'model.18', 'model.21')
        imgsz: Model giriş çözünürlüğü (varsayılan 1024)

    Dönüş:
        HxW boyutunda, float32 tipinde, negatifsiz ve toplamı 1.0 olan dikkat haritası.
    """
    ag = _yuklu_yolo_modeli(str(model_yolu))
    hedef_modul = _katman_bul(ag, katman)

    cihaz = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ag.to(cihaz)
    sarmalayici = _YoloSarmalayici(ag).to(cihaz).eval()

    tuval, dolgu, orijinal_boyut = letterbox_hazirla(goruntu, hedef_boyut=imgsz)
    girdi_tensor = (
        torch.from_numpy(tuval)
        .permute(2, 0, 1)
        .unsqueeze(0)
        .float()
        .div(255.0)
        .to(cihaz)
    )

    with EigenCAM(model=sarmalayici, target_layers=[hedef_modul]) as cam:
        ham_harita = cam(input_tensor=girdi_tensor, targets=None)[0]

    return letterbox_geri_al(ham_harita, dolgu, orijinal_boyut)
