"""Ortak eğitim sarmalayıcısı (K2-A3). K3 ve K1 de çağırır, değiştirmez.

    from src.train.egit import egit
    egit("/content/data/yolo/tani/tani.yaml", "configs/tani_bulucu.yaml", ad="tani_v1", kim="K3")

- Ayarlar yaml'dan okunur; `**ek` ile tek seferlik üzerine yazılır (ör. pilot için epochs=10). yaml'ı değiştirmeyin.
- Eğitim Colab'ın YEREL diskine yazar (YEREL_KOK/<ad>, varsayılan /content/yerel_runs) ve her dönem sonunda
  last.pt, best.pt, results.csv, epoch_log.txt, args.yaml drive_kok()/runs/<ad>/ altına KOPYALANIR.
  Neden: Drive'a doğrudan yazmak ara sıra FileNotFoundError / OSError 95 veriyordu (özellikle klasör size
  paylaşılmışsa ve kısayolla bağlandıysa) ve bu eğitimi öldürüyordu. Kopyalama hatası eğitimi DURDURMAZ:
  3 kez dener, olmazsa uyarı yazar, bir sonraki dönem yeniden dener.
- Colab kesilirse devam=True: yerelde last.pt yoksa Drive'daki kopya yerele alınır ve oradan sürer.
- Her dönem sonunda tek satır özet: stdout + <ad>/epoch_log.txt (plato / aşırı öğrenme canlı görülür).
- Bitince results/deneyler/<kim>.csv'ye satır (S11).

Colab'da uzun eğitimi kernel'den AYRI süreçte başlatın:
    subprocess.Popen([... "-m", "src.train.egit", ...], start_new_session=True, stdin=DEVNULL, stdout=log)
`!python ... &` hücreyi kilitliyor ve durdur düğmesi eğitimi öldürüyor (Hafta 1'de yaşandı).
"""
import argparse
import os
import shutil
import time
from pathlib import Path

import yaml

from src.common import deney_kaydi
from src.common.yollar import drive_kok

AUG = ("fliplr", "degrees", "mosaic")
YEREL_KOK = Path(os.environ.get("PROJE_YEREL_KOK", "/content/yerel_runs"))
YEDEKLENEN = ("weights/last.pt", "weights/best.pt", "results.csv", "epoch_log.txt", "args.yaml")


def drive_yedekle(yerel: Path, hedef: Path, deneme: int = 3, bekle: float = 2.0) -> list[str]:
    """yerel/<dosya> -> hedef/<dosya> (YEDEKLENEN). Hata fırlatmaz; yazılamayan dosyaların listesini döner."""
    basarisiz = []
    for ad in YEDEKLENEN:
        kaynak = yerel / ad
        if not kaynak.exists():
            continue
        for i in range(deneme):
            try:
                (hedef / ad).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(kaynak, hedef / ad)
                break
            except OSError as e:
                if i == deneme - 1:
                    basarisiz.append(ad)
                    print(f"UYARI: Drive yedeği yazılamadı, sonraki dönem yeniden denenecek: {hedef / ad} ({e})",
                          flush=True)
                else:
                    time.sleep(bekle * (i + 1))
    return basarisiz


def drive_geri_al(hedef: Path, yerel: Path) -> None:
    """Colab yeniden başladıysa Drive'daki yedeği (YEDEKLENEN) yerele kopyalar."""
    for ad in YEDEKLENEN:
        if (hedef / ad).exists() and not (yerel / ad).exists():
            (yerel / ad).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(hedef / ad, yerel / ad)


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
    kim = str(kim).strip().upper()
    if kim not in deney_kaydi.KISILER:  # eğitimden ÖNCE: kayıt aşamasında hata verip satırı yazmamasın (BULGULAR 2026-12-03)
        raise ValueError(f"geçersiz kim: {kim!r} (K1..K6 olmalı)")
    from ultralytics import YOLO
    ayar = ayar_oku(ayar_yaml, **ek)
    yerel, drive = YEREL_KOK / ad, drive_kok() / "runs" / ad
    agirliklar = drive / "weights"
    cb = _epoch_ozeti(ad, yerel / "epoch_log.txt", time.time())

    def yedek_cb(_tr):
        drive_yedekle(yerel, drive)

    if devam:
        if not (yerel / "weights" / "last.pt").exists():
            if not (agirliklar / "last.pt").exists():
                raise FileNotFoundError(f"{ad}: ne yerelde ne Drive'da last.pt var; devam edilemez")
            drive_geri_al(drive, yerel)
        y = YOLO(yerel / "weights" / "last.pt")
        y.add_callback("on_fit_epoch_end", cb)
        y.add_callback("on_fit_epoch_end", yedek_cb)  # özet satırından SONRA: epoch_log da yedeklenir
        r = y.train(resume=True)
    else:
        if (agirliklar / "last.pt").exists() or (yerel / "weights" / "last.pt").exists():
            raise FileExistsError(f"{ad} zaten var: devam için devam=True, yeni deney için yeni ad")
        model = ayar.pop("model")
        ayar.setdefault("exist_ok", True)  # yarım kalmış boş klasör varsa ad2'ye kaymasın
        y = YOLO(model)
        y.add_callback("on_fit_epoch_end", cb)
        y.add_callback("on_fit_epoch_end", yedek_cb)
        r = y.train(data=str(veri_yaml), name=ad, project=str(YEREL_KOK), **ayar)
    kalan = drive_yedekle(yerel, drive)  # son best.pt
    if kalan:
        print(f"UYARI: son yedekte eksik {kalan}; dosyalar yerelde: {yerel}", flush=True)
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
    ap.add_argument("--mosaic", type=float); ap.add_argument("--imgsz", type=int)
    a = ap.parse_args()
    ek = {k: v for k, v in (("epochs", a.epochs), ("fraction", a.fraction), ("mosaic", a.mosaic), ("imgsz", a.imgsz))
          if v is not None}
    print("BITTI", egit(a.veri_yaml, a.ayar_yaml, a.ad, a.kim, a.devam, **ek), flush=True)
