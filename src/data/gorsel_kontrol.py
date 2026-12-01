"""FDI görsel kontrolü (K1-C4): rastgele train/val görüntülerinde kutuları FDI numarasıyla çizer.

Kontrol listesi: 1x ve 4x görüntünün SOLUNDA mı (hastanın sağı)? 11/21 orta hatta komşu mu? Üst çene üstte mi?
Görseller depoya küçültülmüş JPG olarak yazılır (DENTEX CC BY-NC-SA, atıf zorunlu).
Çıktı: results/veri/gorsel_kontrol/*.jpg
"""
import random
from pathlib import Path

from src.common.fdi import sinif_to_fdi
from src.common.sabitler import SEED


def ciz(goruntu: Path, etiket: Path, genislik: int = 1400):
    import cv2
    im = cv2.imread(str(goruntu))
    H, W = im.shape[:2]
    for satir in etiket.read_text().splitlines():
        c, xc, yc, w, h = map(float, satir.split())
        x1, y1, x2, y2 = int((xc - w / 2) * W), int((yc - h / 2) * H), int((xc + w / 2) * W), int((yc + h / 2) * H)
        cv2.rectangle(im, (x1, y1), (x2, y2), (0, 255, 0), 3)
        cv2.putText(im, str(sinif_to_fdi(int(c))), (x1, y1 + 40), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 4)
    olcek = genislik / W
    return cv2.resize(im, (genislik, int(H * olcek)))


def gorsel_kontrol(yolo: Path, cikti: Path, n: int = 20) -> list[Path]:
    import cv2
    kok = yolo / "dis_numara"
    adaylar = sorted(p for b in ("train", "val") for p in (kok / "images" / b).glob("*.png"))
    random.Random(SEED).shuffle(adaylar)
    cikti.mkdir(parents=True, exist_ok=True)
    yazilan = []
    for p in adaylar[:n]:
        etiket = Path(str(p).replace("/images/", "/labels/")).with_suffix(".txt")
        hedef = cikti / (p.stem + ".jpg")
        cv2.imwrite(str(hedef), ciz(p, etiket), [cv2.IMWRITE_JPEG_QUALITY, 80])
        yazilan.append(hedef)
    return yazilan
