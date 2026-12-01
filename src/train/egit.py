"""Ortak eğitim sarmalayıcısı (K2-A3). K3 ve K1 de çağırır, değiştirmez.

    from src.train.egit import egit
    egit("/content/data/yolo/tani/tani.yaml", "configs/tani_bulucu.yaml", ad="tani_v1", kim="K3")

- Ayarlar yaml'dan okunur; `**ek` ile tek seferlik üzerine yazılır (ör. pilot için epochs=10). yaml'ı değiştirmeyin.
- Ağırlıklar drive_kok()/runs/<ad>/weights altına her dönem yazılır. Colab kesilirse devam=True.
- Her dönem sonunda tek satır özet: stdout + runs/<ad>/epoch_log.txt (plato / aşırı öğrenme canlı görülür).
- Bitince results/deneyler/<kim>.csv'ye satır (S11).

Colab'da uzun eğitimi kernel'den AYRI süreçte başlatın:
    subprocess.Popen([... "-m", "src.train.egit", ...], start_new_session=True, stdin=DEVNULL, stdout=log)
`!python ... &` hücreyi kilitliyor ve durdur düğmesi eğitimi öldürüyor (Hafta 1'de yaşandı).
"""
import argparse
import time
from pathlib import Path

import yaml

from src.common import deney_kaydi
from src.common.yollar import drive_kok

AUG = ("fliplr", "degrees", "mosaic")


def ayar_oku(ayar_yaml, **ek) -> dict:
    ayar = {**yaml.safe_load(Path(ayar_yaml).read_text(encoding="utf-8")), **ek}
    if ayar.get("fliplr", 0.5) != 0.0:  # Ultralytics varsayılanı 0.5: anahtar yoksa da hata
        raise ValueError("fliplr 0.0 olmalı: yatay çevirme FDI numaralarını bozar")
    return ayar


def _epoch_ozeti(ad, log, t0):
    goruldu = set()

    def cb(tr):
        m, ep = tr.metrics or {}, tr.epoch + 1
        son = ep in goruldu or ep > tr.epochs or not m.get("val/box_loss")  # best.pt ile son doğrulama
        goruldu.add(ep)
        olcu = (f'mAP50={m.get("metrics/mAP50(B)", 0):.4f} mAP50-95={m.get("metrics/mAP50-95(B)", 0):.4f} '
                f'| P={m.get("metrics/precision(B)", 0):.3f} R={m.get("metrics/recall(B)", 0):.3f}')
        en_iyi = tr.stopper.best_epoch
        if son:
            satir = f"[{ad}] SON best.pt (dönem {en_iyi}) | {olcu}"
        else:
            ham = tr.tloss
            kayip = ham.items() if isinstance(ham, dict) else zip(tr.loss_names, ham.tolist())
            tl = " ".join(f'{str(n).split("/")[-1].split("_")[0]}={float(v):.3f}' for n, v in kayip)
            satir = (f"[{ad}] dönem {ep:3d}/{tr.epochs} | train {tl} | val box={m.get('val/box_loss', 0):.3f} "
                     f"cls={m.get('val/cls_loss', 0):.3f} | {olcu} | en iyi {en_iyi} "
                     f"(iyileşmesiz {ep - en_iyi}/{tr.stopper.patience}) | lr={list(tr.lr.values())[0]:.5f} "
                     f"| {(time.time() - t0) / 60:.1f} dk")
        log.parent.mkdir(parents=True, exist_ok=True)
        with open(log, "a", encoding="utf-8") as f:
            f.write(satir + "\n")
        print(satir, flush=True)

    return cb


def egit(veri_yaml, ayar_yaml, ad, kim, devam=False, **ek) -> Path:
    from ultralytics import YOLO
    ayar = ayar_oku(ayar_yaml, **ek)
    proje = drive_kok() / "runs"
    agirliklar = proje / ad / "weights"
    cb = _epoch_ozeti(ad, proje / ad / "epoch_log.txt", time.time())
    if devam:
        y = YOLO(agirliklar / "last.pt")
        y.add_callback("on_fit_epoch_end", cb)
        r = y.train(resume=True)
    else:
        if (agirliklar / "last.pt").exists():
            raise FileExistsError(f"{ad} zaten var: devam için devam=True, yeni deney için yeni ad")
        model = ayar.pop("model")
        y = YOLO(model)
        y.add_callback("on_fit_epoch_end", cb)
        r = y.train(data=str(veri_yaml), name=ad, project=str(proje), **ayar)
    m = r.results_dict if r else {}
    deney_kaydi.kaydet(
        kim, deney_id=ad, ayar_dosyasi=str(ayar_yaml), imgsz=ayar.get("imgsz"),
        augmentasyonlar=", ".join(f"{k}={ayar[k]}" for k in AUG if k in ayar), seed=ayar.get("seed"),
        dogrulama_skoru=round(m.get("metrics/mAP50(B)", float("nan")), 4), metrik_adi="mAP50 (val)",
        agirlik_drive_yolu=str(agirliklar / "best.pt"),
        notlar=f'mAP50-95={m.get("metrics/mAP50-95(B)", float("nan")):.4f}; veri={veri_yaml}' + (f"; ek={ek}" if ek else ""))
    return agirliklar / "best.pt"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("veri_yaml"); ap.add_argument("ayar_yaml"); ap.add_argument("--ad", required=True)
    ap.add_argument("--kim", required=True); ap.add_argument("--devam", action="store_true")
    ap.add_argument("--epochs", type=int); ap.add_argument("--fraction", type=float)
    a = ap.parse_args()
    ek = {k: v for k, v in (("epochs", a.epochs), ("fraction", a.fraction)) if v is not None}
    print("BITTI", egit(a.veri_yaml, a.ayar_yaml, a.ad, a.kim, a.devam, **ek), flush=True)
