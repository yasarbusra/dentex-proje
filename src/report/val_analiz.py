"""Doğrulama setinde K3 ölçümleri: sınıf başına sonuç (K3-C), eşik taramaları (K3-D1/D2), kâhin deneyi (K3-E2)
ve hata türleri (K3-E1 provası).

İki adım:
1. `onbellek` (model çalışır, GPU şart değil: 50 görüntü CPU'da birkaç dakika): her val görüntüsü için diş
   tahminleri (`son_islem` sonrası) ve tanı tahminleri (`conf=0.001`) tek bir JSON'a yazılır.
2. `analiz` (saf Python): önbellek + `validation_triple.json` ile bütün ölçümler. Model yeniden çalışmaz,
   eşik değiştirip tekrar koşmak saniyeler sürer.

    python -m src.report.val_analiz onbellek --goruntuler <val klasörü> --gt validation_triple.json \
        --dis <dis.pt> --tani <tani.pt> --cikti val_onbellek.json
    python -m src.report.val_analiz analiz --onbellek val_onbellek.json --gt validation_triple.json \
        --cikti results/tani_bulucu

Eşleşme kuralı: tahmin ile gerçek kutu IoU >= 0.5 ise eşleşir (DENTEX AP50 ile aynı), güvene göre açgözlü.
DENTEX'te tanı kutusu dişin tamamını çevreler, bu yüzden gerçek tanı kutusunun FDI numarası o dişin numarasıdır.

Bu dosyanın sahibi K3'tür.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from src.data.donustur import DENTEX_TANI
from src.postprocess.birlestirme import birlestir, iou

ESLESME_IOU = 0.5
CONF_AP = 0.001
CONF_ADAYLARI = [round(0.10 + 0.05 * i, 2) for i in range(11)]   # 0.10 … 0.60
IOU_ADAYLARI = [0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5]
VARSAYILAN_IOU_BIRLESTIRME = 0.3
CURUK_BIRLESIK = {"çürük": "çürük (birleşik)", "derin çürük": "çürük (birleşik)"}


# ---------------------------------------------------------------- girdi

def gt_oku(gt: dict) -> dict:
    """validation_triple.json -> {görüntü adı (uzantısız): {"genislik", "yukseklik", "kutular": [...]}}.
    Kutu: {"tani", "fdi", "kutu" [x1, y1, x2, y2]}. Kategoriler ADLA eşlenir (DENTEX sırası bizimkinden farklı)."""
    kadran = {c["id"]: int(c["name"]) for c in gt["categories_1"]}
    dis = {c["id"]: int(c["name"]) for c in gt["categories_2"]}
    tani = {c["id"]: DENTEX_TANI[c["name"]] for c in gt["categories_3"]}
    cikti = {Path(im["file_name"]).stem: {"genislik": im["width"], "yukseklik": im["height"], "kutular": []}
             for im in gt["images"]}
    ad = {im["id"]: Path(im["file_name"]).stem for im in gt["images"]}
    for a in gt["annotations"]:
        x, y, w, h = a["bbox"]
        cikti[ad[a["image_id"]]]["kutular"].append({
            "tani": tani[a["category_id_3"]], "fdi": kadran[a["category_id_1"]] * 10 + dis[a["category_id_2"]],
            "kutu": [x, y, x + w, y + h]})
    return cikti


def onbellek_uret(goruntu_klasoru, gt: dict, dis_agirlik, tani_agirlik, dis_conf: float = 0.25) -> dict:
    """Her val görüntüsü için {"disler": S4 (son_islem sonrası), "tanilar": S5 (conf_ap)}. Model burada çalışır."""
    from src.postprocess.numaralandirma import son_islem
    from src.report.tani_tahmin import tani_tahmin
    from src.train.tahmin import dis_tahmin

    goruntuler = {p.stem: p for p in Path(goruntu_klasoru).iterdir() if p.suffix.lower() == ".png"}
    cikti = {"dis_agirlik": Path(dis_agirlik).name, "tani_agirlik": Path(tani_agirlik).name,
             "dis_conf": dis_conf, "tani_conf": CONF_AP, "goruntuler": {}}
    for n, ad in enumerate(sorted(gt_oku(gt)), 1):
        yol = str(goruntuler[ad])
        cikti["goruntuler"][ad] = {"disler": son_islem(dis_tahmin(yol, str(dis_agirlik), dis_conf)),
                                   "tanilar": tani_tahmin(yol, str(tani_agirlik), CONF_AP)}
        print(f"[onbellek] {n} {ad}", flush=True)
    return cikti


# ---------------------------------------------------------------- eşleşme

def eslestir(tahminler: list[dict], gercekler: list[dict], sinif_onemli: bool = True, ad=lambda t: t["tani"]):
    """Güvene göre açgözlü eşleşme. Dönen: (eşleşmeler [(tahmin_i, gercek_i)], eşleşmeyen tahmin_i, eşleşmeyen gercek_i)."""
    sira = sorted(range(len(tahminler)), key=lambda i: -tahminler[i]["guven"])
    bos = set(range(len(gercekler)))
    eslesmeler, fazla = [], []
    for i in sira:
        aday = [(iou(tahminler[i]["kutu"], gercekler[j]["kutu"]), j) for j in bos
                if not sinif_onemli or ad(tahminler[i]) == ad(gercekler[j])]
        en = max(aday, default=(0.0, None))
        if en[0] >= ESLESME_IOU:
            eslesmeler.append((i, en[1]))
            bos.discard(en[1])
        else:
            fazla.append(i)
    return eslesmeler, fazla, sorted(bos)


def ap50(veri: dict, adlandir=lambda a: a) -> dict:
    """Sınıf başına AP50 (tüm noktalı enterpolasyon, COCO/VOC). `adlandir` sınıfları birleştirmek için."""
    siniflar = sorted({adlandir(k["tani"]) for g in veri.values() for k in g["gt"]}, key=str)
    sonuc = {}
    for s in siniflar:
        kayit, toplam = [], 0
        for g in veri.values():
            tah = [t for t in g["tanilar"] if adlandir(t["tani"]) == s]
            ger = [k for k in g["gt"] if adlandir(k["tani"]) == s]
            toplam += len(ger)
            eslesen, _, _ = eslestir(tah, ger, sinif_onemli=False)
            dogru = {i for i, _ in eslesen}
            kayit += [(t["guven"], i in dogru) for i, t in enumerate(tah)]
        kayit.sort(key=lambda r: -r[0])
        tp = fp = 0
        egri = []
        for _, d in kayit:
            tp, fp = tp + d, fp + (not d)
            egri.append((tp / toplam, tp / (tp + fp)))
        ap, onceki_r = 0.0, 0.0
        for k, (r, _) in enumerate(egri):
            p_max = max(p for _, p in egri[k:])
            ap += (r - onceki_r) * p_max
            onceki_r = r
        sonuc[s] = {"ap50": ap, "gt": toplam}
    return sonuc


# ---------------------------------------------------------------- K3-D2: rapor eşiği

def conf_taramasi(veri: dict, adaylar=CONF_ADAYLARI) -> list[dict]:
    """Her eşikte (sınıf önemli) TP/FP/FN, kesinlik, duyarlılık, F1 ve görüntü başına yanlış alarm."""
    satirlar = []
    for c in adaylar:
        tp = fp = fn = 0
        for g in veri.values():
            tah = [t for t in g["tanilar"] if t["guven"] >= c]
            e, f, k = eslestir(tah, g["gt"])
            tp, fp, fn = tp + len(e), fp + len(f), fn + len(k)
        p = tp / (tp + fp) if tp + fp else 0.0
        r = tp / (tp + fn) if tp + fn else 0.0
        satirlar.append({"conf_rapor": c, "tp": tp, "fp": fp, "fn": fn, "kesinlik": round(p, 4),
                         "duyarlilik": round(r, 4), "f1": round(2 * p * r / (p + r) if p + r else 0.0, 4),
                         "yanlis_alarm_goruntu": round(fp / len(veri), 3)})
    return satirlar


def en_iyi_conf(satirlar: list[dict]) -> float:
    """Ölçüt: en yüksek F1; eşitlikte daha az yanlış alarm veren (daha yüksek) eşik."""
    return max(satirlar, key=lambda s: (s["f1"], s["conf_rapor"]))["conf_rapor"]


# ---------------------------------------------------------------- K3-D1: birleştirme eşiği

def iou_taramasi(veri: dict, conf_rapor: float, adaylar=IOU_ADAYLARI, disler_anahtari="disler") -> list[dict]:
    """Doğru tanı veren (gerçek kutuyla eşleşen) tahminlere hangi oranda doğru diş numarası atanıyor.
    `birlestir` her eşikte bir diş atar; eşik yalnız IoU en iyisi ile en yakın merkez arasında seçim yapar."""
    ciftler = []
    for g in veri.values():
        tah = [t for t in g["tanilar"] if t["guven"] >= conf_rapor]
        e, _, _ = eslestir(tah, g["gt"])
        ciftler += [(tah[i], g["gt"][j]["fdi"], g[disler_anahtari]) for i, j in e]
    satirlar = []
    for esik in adaylar:
        dogru = dusuk = dusuk_dogru = 0
        for t, fdi, disler in ciftler:
            b = birlestir([t], disler, iou_esik=esik)[0]
            dogru += b["dis"] == fdi
            dusuk += b["dusuk_guven"]
            dusuk_dogru += b["dusuk_guven"] and b["dis"] == fdi
        n = len(ciftler) or 1
        satirlar.append({"iou_birlestirme": esik, "bulgu": len(ciftler), "dogru_dis_orani": round(dogru / n, 4),
                         "dusuk_guven_orani": round(dusuk / n, 4),
                         "dusuk_guvende_dogru": round(dusuk_dogru / dusuk, 4) if dusuk else None})
    return satirlar


def en_iyi_iou(satirlar: list[dict]) -> float:
    """Ölçüt: en yüksek doğru diş oranı; eşitlikte başlangıç değeri 0.3'e en yakın olan."""
    return max(satirlar, key=lambda s: (s["dogru_dis_orani"], -abs(s["iou_birlestirme"] - VARSAYILAN_IOU_BIRLESTIRME)))[
        "iou_birlestirme"]


# ---------------------------------------------------------------- K3-E1: hata türleri

def hata_turleri(bulgular: list[dict], gercekler: list[dict]) -> dict:
    """bulgular: S6 bulguları (rapor eşiğinde). Gerçekle sınıftan bağımsız eşleşir, sonra tür belirlenir."""
    e, fazla, kacan = eslestir(bulgular, gercekler, sinif_onemli=False)
    say = {"dogru": 0, "dogru_dis_yanlis_tani": 0, "dogru_tani_yanlis_numara": 0, "ikisi_yanlis": 0,
           "yanlis_alarm": len(fazla), "kacirilan": len(kacan)}
    for i, j in e:
        tani_ok = bulgular[i]["tani"] == gercekler[j]["tani"]
        dis_ok = bulgular[i]["dis"] == gercekler[j]["fdi"]
        say[{(True, True): "dogru", (False, True): "dogru_dis_yanlis_tani",
             (True, False): "dogru_tani_yanlis_numara", (False, False): "ikisi_yanlis"}[(tani_ok, dis_ok)]] += 1
    return say


# ---------------------------------------------------------------- DENTEX skoru ve K3-E2 kâhin

def raporlar(veri: dict, conf: float, iou_esik: float, disler_anahtari="disler") -> list[dict]:
    """Önbellekten S6 raporları (bellekte; dosya yazılmaz)."""
    model = {"dis": "onbellek", "tani": "onbellek", "conf_rapor": conf}
    return [{"goruntu": f"{ad}.png", "genislik": g["genislik"], "yukseklik": g["yukseklik"], "model": model,
             "bulgular": birlestir([t for t in g["tanilar"] if t["guven"] >= conf], g[disler_anahtari], iou_esik)}
            for ad, g in veri.items()]


def kahin_disleri(gercekler: list[dict]) -> list[dict]:
    """Gerçek tanı kutularından diş listesi. Val'de yalnız TANILI dişlerin kutusu var: kâhin iyimserdir."""
    tek = {}
    for k in gercekler:
        tek.setdefault(k["fdi"], k["kutu"])
    return [{"fdi": f, "guven": 1.0, "kutu": kutu, "ikinci_fdi": None, "duzeltildi": False} for f, kutu in tek.items()]


def birlestir_veri(onbellek: dict, gt: dict) -> dict:
    g = gt_oku(gt)
    veri = {}
    for ad, o in onbellek["goruntuler"].items():
        veri[ad] = {**o, "gt": g[ad]["kutular"], "genislik": g[ad]["genislik"], "yukseklik": g[ad]["yukseklik"],
                    "kahin": kahin_disleri(g[ad]["kutular"])}
    return veri


# ---------------------------------------------------------------- komut satırı

def _csv(yol: Path, satirlar: list[dict]):
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
        w.writeheader()
        w.writerows(satirlar)
    print(f"[yazıldı] {yol}")


def analiz(onbellek: dict, gt: dict, cikti: Path, conf_rapor: float | None = None, iou_esik: float | None = None) -> dict:
    from src.eval.dentex_eval import evaluate
    from src.eval.donustur import tahmine_cevir

    cikti.mkdir(parents=True, exist_ok=True)
    veri = birlestir_veri(onbellek, gt)

    ayri, birlesik = ap50(veri), ap50(veri, lambda a: CURUK_BIRLESIK.get(a, a))
    _csv(cikti / "birlesik_skor.csv",
         [{"sinif": s, "ap50": round(d["ap50"], 4), "gt_kutu": d["gt"], "hesap": "ayrı"} for s, d in ayri.items()] +
         [{"sinif": s, "ap50": round(d["ap50"], 4), "gt_kutu": d["gt"], "hesap": "çürük+derin birleşik"}
          for s, d in birlesik.items()])

    ct = conf_taramasi(veri)
    _csv(cikti / "conf_rapor_secimi.csv", ct)
    conf = conf_rapor if conf_rapor is not None else en_iyi_conf(ct)

    it = iou_taramasi(veri, conf)
    _csv(cikti / "iou_esik_secimi.csv", it)
    esik = iou_esik if iou_esik is not None else en_iyi_iou(it)

    def skor(anahtar):
        return evaluate(gt, tahmine_cevir(raporlar(veri, CONF_AP, esik, anahtar), gt))
    gercek, kahin = skor("disler"), skor("kahin")
    _csv(cikti / "kahin_deneyi.csv",
         [{"duzey": d, "dis_kaynagi": k, **{m: round(s[d][m], 4) for m in ("AP", "AP50", "AP75", "AR")}}
          for k, s in (("diş bulucu", gercek), ("kâhin (gerçek tanılı diş kutuları)", kahin)) for d in s])

    hata = {"dis_bulucu": dict.fromkeys(hata_turleri([], []), 0)}
    for r in raporlar(veri, conf, esik):
        for k, v in hata_turleri(r["bulgular"], veri[Path(r["goruntu"]).stem]["gt"]).items():
            hata["dis_bulucu"][k] += v
    _csv(cikti / "hata_turleri_val.csv", [{"bolme": "val", **hata["dis_bulucu"]}])

    ozet = {"conf_rapor": conf, "iou_birlestirme": esik, "dis_agirlik": onbellek["dis_agirlik"],
            "tani_agirlik": onbellek["tani_agirlik"], "dis_conf": onbellek["dis_conf"],
            "dentex_val": gercek["Aggregates"], "kahin_val": kahin["Aggregates"], "hata_val": hata["dis_bulucu"]}
    (cikti / "val_analiz_ozet.json").write_text(json.dumps(ozet, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(ozet, indent=2, ensure_ascii=False))
    return ozet


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m src.report.val_analiz", description=__doc__.splitlines()[0])
    alt = ap.add_subparsers(dest="komut", required=True)
    o = alt.add_parser("onbellek")
    o.add_argument("--goruntuler", required=True, type=Path)
    o.add_argument("--gt", required=True, type=Path)
    o.add_argument("--dis", required=True)
    o.add_argument("--tani", required=True)
    o.add_argument("--dis-conf", type=float, default=0.25)
    o.add_argument("--cikti", required=True, type=Path)
    a_ = alt.add_parser("analiz")
    a_.add_argument("--onbellek", required=True, type=Path)
    a_.add_argument("--gt", required=True, type=Path)
    a_.add_argument("--cikti", required=True, type=Path)
    a_.add_argument("--conf-rapor", type=float, help="verilmezse taramadan seçilir")
    a_.add_argument("--iou-birlestirme", type=float, help="verilmezse taramadan seçilir")
    a = ap.parse_args(argv)
    gt = json.loads(a.gt.read_text(encoding="utf-8"))
    if a.komut == "onbellek":
        ob = onbellek_uret(a.goruntuler, gt, a.dis, a.tani, a.dis_conf)
        a.cikti.parent.mkdir(parents=True, exist_ok=True)
        a.cikti.write_text(json.dumps(ob, ensure_ascii=False), encoding="utf-8")
        print(f"[yazıldı] {a.cikti}")
    else:
        analiz(json.loads(a.onbellek.read_text(encoding="utf-8")), gt, a.cikti, a.conf_rapor, a.iou_birlestirme)


if __name__ == "__main__":
    main()
