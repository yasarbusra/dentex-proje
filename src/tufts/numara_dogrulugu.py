"""Tufts'ta diş numaralandırma doğruluğu (K4-F1).

Model diş listesi (S4, son işlemden sonra) ile Tufts uzman diş poligonları (S8, Evrensel -> FDI çevrilmiş)
karşılaştırılır:
    1. Her Tufts KALICI dişi, sınırlayıcı kutusuyla en yüksek IoU'yu veren model kutusuyla eşlenir. Eşleme
       birebirdir (IoU'ya göre büyükten küçüğe açgözlü) ve IoU >= IOU_ESIK (0,5) şartı vardır.
    2. Eşlenen dişte model FDI'ı Tufts FDI'ı ile aynıysa numara doğrudur.

Ölçütler (oranlar()):
    bulunma            eşlenen Tufts dişi / Tufts kalıcı dişi    (diş bulucunun yakaladığı)
    numara_dogrulugu   doğru numara / eşlenen diş                (ANA ölçüt: numaralandırmanın kendisi)
    kadran_dogrulugu   kadranı doğru / eşlenen diş
    ayna_hatasi        sağ-sol karışan / eşlenen diş (ör. 36 yerine 46 değil, 26: aynı diş, karşı taraf)

Neden kutu IoU'su (plan "maske <-> kutu" diyor): Tufts maskesi dişin kendisi, model çıktısı kutu. Maske ile
kutu arasındaki IoU, kutu mükemmel olsa bile maskenin kutuyu doldurma oranıyla (yaklaşık %60-70) sınırlıdır;
0,5 eşiği o zaman kararsızlaşır. Maskenin sınırlayıcı kutusuyla karşılaştırmak DENTEX'teki diş kutusu
tanımıyla aynıdır. Eşik 0,5 önceden sabitlendi; Tufts sonucuna bakılarak değiştirilmez.

Süt dişleri (Tufts'ta A-T, FDI None) değerlendirmeye girmez; sayıları özete yazılır. DENTEX yalnız kalıcı
dişleri numaralar.
"""
import collections
import json
from pathlib import Path

from src.tufts.eslestir import _iou, csv_yaz

IOU_ESIK = 0.5
SUTUNLAR = ["goruntu", "tufts_fdi", "model_fdi", "iou", "dogru", "kadran_dogru", "ayna_hatasi", "duzeltildi"]
_AYNA = {1: 2, 2: 1, 3: 4, 4: 3}


def ayna_fdi(fdi: int) -> int:
    """Aynı dişin karşı taraftaki numarası: 36 -> 46 değil 26 (kadran 3 <-> 4, 1 <-> 2)."""
    kadran, dis = divmod(int(fdi), 10)
    return _AYNA[kadran] * 10 + dis


def disleri_esle(tufts_kutulari: list, model_kutulari: list, iou_esik: float = IOU_ESIK) -> list[tuple]:
    """Birebir açgözlü eşleme -> [(tufts_sira, model_sira, iou)], IoU'ya göre büyükten küçüğe."""
    adaylar = sorted(((_iou(t, m), i, j) for i, t in enumerate(tufts_kutulari)
                      for j, m in enumerate(model_kutulari)), key=lambda x: (-x[0], x[1], x[2]))
    kullanilan_t, kullanilan_m, ciftler = set(), set(), []
    for iou, i, j in adaylar:
        if iou < iou_esik:
            break
        if i in kullanilan_t or j in kullanilan_m:
            continue
        kullanilan_t.add(i)
        kullanilan_m.add(j)
        ciftler.append((i, j, iou))
    return ciftler


def _tahminleri_oku(dis_tahminleri) -> list[dict]:
    if isinstance(dis_tahminleri, (str, Path)):
        dis_tahminleri = json.loads(Path(dis_tahminleri).read_text(encoding="utf-8"))["disler"]
    for i, d in enumerate(dis_tahminleri):
        if not (isinstance(d.get("kutu"), (list, tuple)) and len(d["kutu"]) == 4):
            raise ValueError(f"dis_tahminleri[{i}].kutu: [x1, y1, x2, y2] olmalı")
        if not isinstance(d.get("fdi"), int) or isinstance(d["fdi"], bool):
            raise ValueError(f"dis_tahminleri[{i}].fdi: int olmalı")
    return list(dis_tahminleri)


def numara_dogrulugu(dis_tahminleri, kimlik: str, veri, iou_esik: float = IOU_ESIK):
    """Bir görüntü -> (satirlar, ozet). dis_tahminleri: S4 listesi ya da dis_tahminleri_calistir dosyası."""
    tahminler = _tahminleri_oku(dis_tahminleri)
    tum = veri.dis_kutulari(kimlik)
    tufts = [d for d in tum if d["fdi"] is not None]
    ozet = collections.Counter(goruntu=1, tufts_dis=len(tufts), sut_disi_atlanan=len(tum) - len(tufts),
                               model_dis=len(tahminler))
    eslesen = {i: (j, iou) for i, j, iou in disleri_esle([d["kutu"] for d in tufts],
                                                         [d["kutu"] for d in tahminler], iou_esik)}
    satirlar = []
    for i, t in enumerate(tufts):
        satir = {"goruntu": kimlik, "tufts_fdi": t["fdi"], "model_fdi": "", "iou": "", "dogru": "",
                 "kadran_dogru": "", "ayna_hatasi": "", "duzeltildi": ""}
        if i in eslesen:
            j, iou = eslesen[i]
            m = tahminler[j]["fdi"]
            dogru, kadran = m == t["fdi"], m // 10 == t["fdi"] // 10
            ayna = m == ayna_fdi(t["fdi"])
            satir.update(model_fdi=m, iou=round(iou, 4), dogru=int(dogru), kadran_dogru=int(kadran),
                         ayna_hatasi=int(ayna), duzeltildi=int(bool(tahminler[j].get("duzeltildi", False))))
            ozet.update(eslesen=1, dogru=int(dogru), kadran_dogru=int(kadran), ayna_hatasi=int(ayna))
        satirlar.append(satir)
    ozet["fazla_model_disi"] = len(tahminler) - len(eslesen)
    return satirlar, ozet


def toplu_numara_dogrulugu(tahminler: dict, veri, iou_esik: float = IOU_ESIK) -> dict:
    """tahminler: {kimlik: S4 listesi ya da dosya yolu} -> {"satirlar", "ozet", "oranlar"}"""
    satirlar, ozet = [], collections.Counter()
    for kimlik in sorted(tahminler, key=lambda k: (len(k), k)):
        s, o = numara_dogrulugu(tahminler[kimlik], kimlik, veri, iou_esik)
        satirlar += s
        ozet.update(o)
    return {"satirlar": satirlar, "ozet": dict(ozet), "oranlar": oranlar(ozet)}


def _oran(a, b):
    return round(a / b, 4) if b else None


def oranlar(ozet) -> dict:
    o = collections.Counter(ozet)
    return {"bulunma": _oran(o["eslesen"], o["tufts_dis"]),
            "numara_dogrulugu": _oran(o["dogru"], o["eslesen"]),
            "kadran_dogrulugu": _oran(o["kadran_dogru"], o["eslesen"]),
            "ayna_hatasi": _oran(o["ayna_hatasi"], o["eslesen"])}


def gercek_etiket_tahminleri(veri, kimlik: str, donustur=None) -> list[dict]:
    """Kendi kendini test için: Tufts kalıcı dişlerinden S4 biçiminde 'tahmin'. donustur(fdi) -> fdi
    verilirse numaralar bilerek bozulur (ör. ayna_fdi: bütün dişler sağ-sol karışık)."""
    return [{"fdi": donustur(d["fdi"]) if donustur else d["fdi"], "guven": 1.0, "kutu": list(d["kutu"]),
             "ikinci_fdi": None, "duzeltildi": False}
            for d in veri.dis_kutulari(kimlik) if d["fdi"] is not None]


def csv_kaydet(sonuc: dict, yol="results/tufts/numara_dogrulugu.csv"):
    csv_yaz(sonuc["satirlar"], yol, SUTUNLAR)
