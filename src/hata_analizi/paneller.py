"""K1-F1: Tufts ve DENTEX için 4'lü hata analizi paneli (röntgen · model kutusu · dikkat · göz)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from src.report.rapor import _ciz


def _rgb_hazirla(goruntu: np.ndarray) -> np.ndarray:
    arr = np.asarray(goruntu)
    if arr.ndim == 2:
        return np.stack([arr, arr, arr], axis=-1)
    if arr.ndim == 3 and arr.shape[2] == 4:
        return arr[:, :, :3]
    return arr


def _harita_normalize(harita: np.ndarray) -> np.ndarray:
    h = np.asarray(harita, dtype=np.float32)
    h = np.nan_to_num(h, nan=0.0, posinf=0.0, neginf=0.0)
    h = np.maximum(h, 0.0)
    mx = float(h.max()) if h.size else 0.0
    return (h / mx) if mx > 0 else h


def panel_ciz(
    goruntu: np.ndarray,
    bulgular: list[dict],
    dikkat_haritasi: np.ndarray | None = None,
    goz_haritasi: np.ndarray | None = None,
    baslik: str | None = None,
    cikti_yolu: str | Path | None = None,
) -> Image.Image:
    """Tek görüntü için yan yana 4'lü hata analizi paneli üretir."""
    rgb = _rgb_hazirla(goruntu)
    kutu_img = np.asarray(_ciz(rgb, bulgular))

    fig, axes = plt.subplots(1, 4, figsize=(22, 4.8), dpi=140)
    axes[0].imshow(rgb)
    axes[0].set_title("1. Orijinal Röntgen")

    axes[1].imshow(kutu_img)
    axes[1].set_title(f"2. Model Tahmini ({len(bulgular)} bulgu)")

    axes[2].imshow(rgb)
    if dikkat_haritasi is not None:
        axes[2].imshow(_harita_normalize(dikkat_haritasi), cmap="jet", alpha=0.45, vmin=0.0, vmax=1.0)
        axes[2].set_title("3. Dikkat Haritası (EigenCAM)")
    else:
        axes[2].text(0.5, 0.5, "Dikkat haritası yok", color="white", ha="center", va="center",
                     transform=axes[2].transAxes, bbox=dict(facecolor="black", alpha=0.6))
        axes[2].set_title("3. Dikkat Haritası (Yok)")

    axes[3].imshow(rgb)
    if goz_haritasi is not None:
        axes[3].imshow(_harita_normalize(goz_haritasi), cmap="inferno", alpha=0.45, vmin=0.0, vmax=1.0)
        axes[3].set_title("4. Uzman Göz Haritası")
    else:
        axes[3].text(0.5, 0.5, "Uzman göz haritası yok\n(DENTEX val)", color="white", ha="center", va="center",
                     transform=axes[3].transAxes, bbox=dict(facecolor="black", alpha=0.6))
        axes[3].set_title("4. Uzman Göz Haritası (Yok)")

    for ax in axes:
        ax.axis("off")
    if baslik:
        fig.suptitle(baslik, fontsize=12, fontweight="bold")
    plt.tight_layout()

    fig.canvas.draw()
    w, h = fig.canvas.get_width_height()
    buf = np.frombuffer(fig.canvas.buffer_rgba(), dtype=np.uint8).reshape(h, w, 4)[:, :, :3]
    panel_img = Image.fromarray(buf)
    if cikti_yolu is not None:
        hedef = Path(cikti_yolu)
        hedef.parent.mkdir(parents=True, exist_ok=True)
        panel_img.save(hedef)
    plt.close(fig)
    return panel_img


def panel_rapordan_ciz(
    goruntu: np.ndarray,
    rapor_json_yolu: str | Path,
    dikkat_npy_yolu: str | Path | None = None,
    goz_haritasi: np.ndarray | None = None,
    cikti_yolu: str | Path | None = None,
) -> Image.Image:
    """S6 JSON raporu ve isteğe bağlı S10 .npy haritasından 4'lü panel üretir."""
    rapor = json.loads(Path(rapor_json_yolu).read_text(encoding="utf-8"))
    dikkat = np.load(dikkat_npy_yolu) if dikkat_npy_yolu is not None else None
    baslik = f"{rapor.get('goruntu', Path(rapor_json_yolu).stem)} · {len(rapor.get('bulgular', []))} bulgu"
    return panel_ciz(
        goruntu=goruntu,
        bulgular=rapor.get("bulgular", []),
        dikkat_haritasi=dikkat,
        goz_haritasi=goz_haritasi,
        baslik=baslik,
        cikti_yolu=cikti_yolu,
    )
