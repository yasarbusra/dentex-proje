"""S6 dental rapor JSON'ları -> DENTEX tahmin biçimi (K6-C2).

Her bulgu bir tahmindir: kutu = tanı kutusu (`kutu`), skor = `guven`, kadran/diş = FDI numarasından,
tanı = gerçek etiket dosyasındaki `categories_3` adından. Kategori numaraları ADLA eşlenir, sırayla değil.
Diş eşleşmeyen bulgu (`dis: null`) kadran ve numara düzeyinde sayılmaz, tanı düzeyinde sayılır.
"""
import json
from pathlib import Path

from src.data.donustur import DENTEX_TANI
from src.report.sema import rapor_dogrula

ESLESMEYEN = -1  # hiçbir kategoriye uymayan numara: COCOeval o düzeyde bu kutuyu değerlendirmez
UZANTILAR = (".png", ".jpg", ".jpeg")


def _ad(dosya: str) -> str:
    """'val_3.png' ve 'val_3' aynı görüntüdür (S6 uzantının ada dahil olup olmadığını söylemiyor)."""
    p = Path(dosya)
    return p.stem if p.suffix.lower() in UZANTILAR else p.name


def raporlari_oku(klasor) -> list[dict]:
    """Klasördeki her *.json bir S6 raporu olmalı; değilse dosya adıyla ValueError."""
    raporlar = []
    for yol in sorted(Path(klasor).glob("*.json")):
        try:
            rapor = json.loads(yol.read_text(encoding="utf-8"))
            rapor_dogrula(rapor)
        except ValueError as e:
            raise ValueError(f"{yol.name}: {e}") from None
        raporlar.append(rapor)
    return raporlar


def tahmine_cevir(raporlar: list[dict], gt: dict) -> list[dict]:
    """Dönen eleman: {image_id, bbox [x, y, gen, yuk], score, category_id_1, category_id_2, category_id_3}.

    gt'deki her görüntünün tam bir raporu olmalı (bulgusuz görüntü için boş `bulgular`); eksik, fazla ya da
    yinelenen rapor ValueError verir, yoksa skor sessizce değişir.
    """
    goruntu = {_ad(im["file_name"]): im for im in gt["images"]}
    kadran = {int(c["name"]): c["id"] for c in gt["categories_1"]}
    dis = {int(c["name"]): c["id"] for c in gt["categories_2"]}
    tani = {DENTEX_TANI[c["name"]]: c["id"] for c in gt["categories_3"]}

    tahminler, gorulen = [], set()
    for rapor in raporlar:
        rapor_dogrula(rapor)
        ad = _ad(rapor["goruntu"])
        if ad not in goruntu:
            raise ValueError(f"gerçek etiketlerde olmayan görüntü: {rapor['goruntu']}")
        if ad in gorulen:
            raise ValueError(f"aynı görüntü için iki rapor: {rapor['goruntu']}")
        gorulen.add(ad)
        im = goruntu[ad]
        if (rapor["genislik"], rapor["yukseklik"]) != (im["width"], im["height"]):
            raise ValueError(f"{rapor['goruntu']}: rapor boyutu {rapor['genislik']}x{rapor['yukseklik']}, "
                             f"gerçek {im['width']}x{im['height']} (koordinatlar orijinal pikselde olmalı)")
        for b in rapor["bulgular"]:
            x1, y1, x2, y2 = b["kutu"]
            eslesti = b["dis"] is not None
            tahminler.append({"image_id": im["id"], "bbox": [x1, y1, x2 - x1, y2 - y1], "score": b["guven"],
                              "category_id_1": kadran[b["dis"] // 10] if eslesti else ESLESMEYEN,
                              "category_id_2": dis[b["dis"] % 10] if eslesti else ESLESMEYEN,
                              "category_id_3": tani[b["tani"]]})
    eksik = sorted(set(goruntu) - gorulen)
    if eksik:
        raise ValueError(f"{len(eksik)} görüntünün raporu yok, ilkleri: {eksik[:5]}")
    return tahminler
