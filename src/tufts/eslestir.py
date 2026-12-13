"""Tufts dış test eşleştirmesi (K4-D, sözleşme S9).

Model raporu (S6) ile Tufts uzman maskelerini (S8) karşılaştırıp her bulguyu bir gruba koyar:
    dogru             model bulgusunun tanı kutusu, aynı tanıya eşlenmiş bir Tufts maskesine DEĞİYOR (D-09)
    yanlis_alarm      model bulgusu hiçbir uygun maskeye değmiyor
    kacirilan         hiçbir model bulgusunun değmediği Tufts maskesi
    saglikli_rastgele hiçbir Tufts anormalliğine değmeyen kalıcı dişlerden, görüntü başına en fazla 2 (seed 42)

Kurallar (plans/K4.md K4-D2, docs/TUFTS_VERI_YAPISI.md §11):
- Değme testi TANI kutusuyla (`kutu`) yapılır; CSV satırındaki kutu `dis_kutusu`'dur, yoksa (S6'da dis = null,
  D-20) tanı kutusu yazılır ve dis_fdi boş kalır.
- Yalnız eşlemede "ana" olan tanılar değerlendirilir (şu an yalnız periapikal lezyon). kesif=True ise
  "kesif" tanıları da (gömülü diş <-> Pericoronal) değerlendirilir; bu çıktı ayrı keşif dosyalarına yazılır.
- Değerlendirilemez tanılar (çürük, derin çürük) yanlış alarm SAYILMAZ; S9'a girmez, sayıları özete yazılır.
- kacirilan satırının kutusu: lezyonla en çok örtüşen KALICI Tufts dişinin kutusu (dis_fdi dolu); lezyon hiçbir
  kalıcı dişe değmiyorsa lezyon maskesinin kutusu (dis_fdi boş). İki durumda da kaynak = tufts_maske.
  Diş kimliği her yerde yalnız kalıcı dişlerden belirlenir; süt dişleri (FDI None) eşleştirmeye girmez.
- Duyarlılık = yakalanan maske / toplam maske. İkincil "katı" ölçüt (§11.7): maske ancak onu yakalayan bulgunun
  dişi, lezyonun en çok örtüştüğü Tufts dişiyle AYNI ise yakalanmış sayılır. Diş kimliği numaraya göre değil
  piksel örtüşmesiyle belirlenir (model numaralandırma hatası bu ölçüte karışmaz). Lezyon hiçbir dişe
  değmiyorsa katı ölçüt normal ölçüte eşittir.
- `en_cok_ortusen` (S9 sürüm 2, D-22): dogru satırında True, satırın kutusu değdiği aynı tanılı lezyonlardan en az
  biri için katı kuralı sağlıyorsa (kutunun en çok örtüştüğü diş = lezyonun en çok örtüştüğü diş; lezyon dişe
  değmiyorsa True). Öteki gruplarda boş. Katı duyarlılıkla aynı karşılaştırmadan üretilir: bir lezyon katı
  ölçütte yakalanmışsa onu yakalayan True satırlardan en az biri vardır.
- Koordinatlar orijinal röntgen pikseli, kutu [x1, y1, x2, y2]. Yuvarlama goz_orani() ile aynı:
  x1, y1 aşağı; x2, y2 yukarı. Kutu görüntüye kırpılır.

Kullanım (K4-E):
    sonuc = toplu_eslestir({kimlik: rapor_json_yolu, ...})
    csv_yaz(sonuc["satirlar"], "results/tufts/eslesme.csv", S9_SUTUNLARI)
    csv_yaz(duyarlilik(sonuc["maskeler"], ana_tanilar), "results/tufts/duyarlilik.csv", DUYARLILIK_SUTUNLARI)
"""
import collections
import csv
import json
import math
import random
from pathlib import Path

import numpy as np

from src.common.sabitler import SEED, TANI_ADLARI
from src.tufts.yukle import maske_kutusu

S9_SUTUNLARI = ["goruntu", "grup", "dentex_tani", "dis_fdi", "kutu_x1", "kutu_y1", "kutu_x2", "kutu_y2", "guven",
                "kaynak", "en_cok_ortusen"]   # en_cok_ortusen: S9 sürüm 2 (D-22), isteğe bağlı son sütun
DUYARLILIK_SUTUNLARI = ["dentex_tani", "gercek_bulgu", "yakalanan", "duyarlilik"]
GRUPLAR = ("dogru", "yanlis_alarm", "kacirilan", "saglikli_rastgele")
SAGLIKLI_SAYISI = 2


# --------------------------------------------------------------------------- K4-D1: değme testi

def _kirp(kutu, sekil):
    """[x1, y1, x2, y2] -> görüntüye kırpılmış tamsayı kutu; görüntü dışında ya da boşsa None."""
    if kutu is None:
        raise ValueError("kutu None: diş kutusu yoksa tanı kutusu (kutu) verilmeli (D-20)")
    H, W = sekil
    x1, y1 = max(0, math.floor(kutu[0])), max(0, math.floor(kutu[1]))
    x2, y2 = min(W, math.ceil(kutu[2])), min(H, math.ceil(kutu[3]))
    return (x1, y1, x2, y2) if x2 > x1 and y2 > y1 else None


def degiyor(kutu, maske: np.ndarray) -> bool:
    """Kutu, maskeyle en az bir pikselde kesişiyor mu? (D-09)"""
    k = _kirp(kutu, maske.shape)
    return k is not None and bool(maske[k[1]:k[3], k[0]:k[2]].any())


def ortusme_pikseli(kutu, maske: np.ndarray) -> int:
    """Kutunun içine düşen maske pikseli sayısı."""
    k = _kirp(kutu, maske.shape)
    return 0 if k is None else int(maske[k[1]:k[3], k[0]:k[2]].sum())


def _en_cok(ortusmeler) -> int | None:
    """En büyük pozitif örtüşmenin sırası; hiç örtüşme yoksa None."""
    if not ortusmeler:
        return None
    i = int(np.argmax(ortusmeler))
    return i if ortusmeler[i] > 0 else None


def _iou(a, b) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    kes = ix * iy
    birles = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - kes
    return kes / birles if birles > 0 else 0.0


# --------------------------------------------------------------------------- K4-D5: rapor girişi

def rapor_oku(rapor, beklenen_boyut=None) -> dict:
    """S6 raporunu (dosya yolu ya da sözlük) okur, K3'ün rapor_dogrula'sından geçirir.
    beklenen_boyut = (genişlik, yükseklik): rapordaki boyut Tufts röntgeniyle aynı olmalı; değilse kutular
    yeniden boyutlanmış koordinattadır ve eşleştirme yanlış olur -> ValueError."""
    from src.report.sema import rapor_dogrula
    if isinstance(rapor, (str, Path)):
        rapor = json.loads(Path(rapor).read_text(encoding="utf-8"))
    rapor_dogrula(rapor)
    if beklenen_boyut is not None and (rapor["genislik"], rapor["yukseklik"]) != tuple(beklenen_boyut):
        raise ValueError(f"rapor boyutu {rapor['genislik']}x{rapor['yukseklik']}, röntgen "
                         f"{beklenen_boyut[0]}x{beklenen_boyut[1]}: kutular orijinal piksel koordinatında değil")
    return rapor


# --------------------------------------------------------------------------- K4-D2: eşleştirme

def _sayi(v, basamak):
    if v is None:
        return ""
    v = float(v)
    return int(v) if v.is_integer() else round(v, basamak)


def _satir(goruntu, grup, tani, fdi, kutu, guven, kaynak, en_cok_ortusen="") -> dict:
    x1, y1, x2, y2 = kutu
    return {"goruntu": goruntu, "grup": grup, "dentex_tani": tani or "", "dis_fdi": "" if fdi is None else int(fdi),
            "kutu_x1": _sayi(x1, 1), "kutu_y1": _sayi(y1, 1), "kutu_x2": _sayi(x2, 1), "kutu_y2": _sayi(y2, 1),
            "guven": _sayi(guven, 4), "kaynak": kaynak, "en_cok_ortusen": en_cok_ortusen}


def _veri(veri):
    if veri is None:
        from src.tufts import yukle
        return yukle._v()
    return veri


def degerlendirilen_tanilar(esleme, kesif: bool = False) -> list[str]:
    t = set(esleme.ana_tanilar()) | (set(esleme.kesif_tanilari()) if kesif else set())
    return [x for x in TANI_ADLARI if x in t]


def eslestir_ayrintili(rapor_json, kimlik: str, veri=None, kesif: bool = False):
    """-> (S9 satırları, maske kayıtları, özet sayaç).
    maske kaydı: {"goruntu", "dentex_tani", "yakalandi", "yakalandi_kati"}; duyarlılık bunlardan hesaplanır."""
    veri = _veri(veri)
    rapor = rapor_oku(rapor_json, veri.boyut(kimlik))
    tanilar = set(degerlendirilen_tanilar(veri.esleme, kesif))
    tum_lezyonlar = veri.anormallik_maskeleri(kimlik, kesif=True)          # sağlıklı diş seçimi için hepsi
    lezyonlar = [a for a in tum_lezyonlar if a["dentex_tani"] in tanilar]
    # Diş kimliği yalnız kalıcı dişlerden: model (DENTEX) süt dişi bilmez, K5'e FDI numarası gerekir
    disler = [d for d in veri.dis_maskeleri(kimlik) if d["fdi"] is not None]
    ozet = collections.Counter()

    def kutu_disi(kutu):
        return _en_cok([ortusme_pikseli(kutu, d["maske"]) for d in disler])

    # Lezyonun en çok örtüştüğü kalıcı diş (yoksa None); katı ölçüt ve en_cok_ortusen aynı değeri kullanır
    lez_disleri = [_en_cok([int(np.logical_and(l["maske"], d["maske"]).sum()) for d in disler]) for l in lezyonlar]

    def kati_saglar(kutu_dis, i):
        """Katı kural (§11.7): bulgunun dişi = lezyonun en çok örtüştüğü diş; lezyon dişe değmiyorsa True."""
        return lez_disleri[i] is None or kutu_dis == lez_disleri[i]

    satirlar, degdigi, kati_cift = [], [], set()
    for b in rapor["bulgular"]:
        if b["tani"] not in tanilar:
            neden = ("değerlendirilemez" if b["tani"] in veri.esleme.degerlendirilemez()
                     else "keşif tanısı (ana analizde yok)")
            ozet[f"atlanan model bulgusu: {b['tani']} ({neden})"] += 1
            continue
        degen = [i for i, l in enumerate(lezyonlar) if l["dentex_tani"] == b["tani"] and degiyor(b["kutu"], l["maske"])]
        kutu = b["dis_kutusu"] if b["dis_kutusu"] is not None else b["kutu"]
        grup = "dogru" if degen else "yanlis_alarm"
        en_cok_ortusen = ""                       # S9 sürüm 2 (D-22): yalnız dogru satırlarında dolu
        if degen:
            kutu_dis = kutu_disi(kutu)
            saglanan = [i for i in degen if kati_saglar(kutu_dis, i)]
            kati_cift.update((len(degdigi), i) for i in saglanan)
            en_cok_ortusen = bool(saglanan)
        satirlar.append(_satir(kimlik, grup, b["tani"], b["dis"], kutu, b["guven"], "model", en_cok_ortusen))
        degdigi.append(degen)
        ozet[f"model: {grup}"] += 1
        if b["dis"] is None:
            ozet["model: diş kutusu yok (D-20)"] += 1

    maskeler = []
    for i, l in enumerate(lezyonlar):
        yakalayan = [j for j, d in enumerate(degdigi) if i in d]
        lez_dis = lez_disleri[i]
        kati = any((j, i) in kati_cift for j in yakalayan)
        maskeler.append({"goruntu": kimlik, "dentex_tani": l["dentex_tani"], "yakalandi": bool(yakalayan),
                         "yakalandi_kati": kati})
        if not yakalayan:
            if lez_dis is not None:
                kutu, fdi = maske_kutusu(disler[lez_dis]["maske"]), disler[lez_dis]["fdi"]
            else:
                kutu, fdi = maske_kutusu(l["maske"]), None
                ozet["kaçırılan: lezyon dişe değmiyor (lezyon kutusu yazıldı)"] += 1
            satirlar.append(_satir(kimlik, "kacirilan", l["dentex_tani"], fdi, kutu, None, "tufts_maske"))
            ozet["tufts: kacirilan"] += 1
        else:
            ozet["tufts: yakalanan"] += 1

    # Sağlıklı: hiçbir Tufts anormalliğine (her kategori) değmeyen kalıcı dişler; seed 42, görüntüye özgü
    adaylar = [d for d in disler if not any(np.logical_and(d["maske"], a["maske"]).any() for a in tum_lezyonlar)]
    secilen = random.Random(f"{SEED}:{kimlik}").sample(adaylar, min(SAGLIKLI_SAYISI, len(adaylar)))
    for d in sorted(secilen, key=lambda d: d["fdi"]):
        satirlar.append(_satir(kimlik, "saglikli_rastgele", None, d["fdi"], maske_kutusu(d["maske"]), None,
                               "tufts_maske"))
    return satirlar, maskeler, ozet


def eslestir(rapor_json, kimlik: str, veri=None, kesif: bool = False) -> list[dict]:
    """S9 satırları (plans/K4.md K4-D2 imzası)."""
    return eslestir_ayrintili(rapor_json, kimlik, veri, kesif)[0]


def toplu_eslestir(raporlar: dict, veri=None, kesif: bool = False) -> dict:
    """raporlar: {kimlik: rapor yolu ya da sözlük}. -> {"satirlar", "maskeler", "ozet"}"""
    veri = _veri(veri)
    satirlar, maskeler, ozet = [], [], collections.Counter()
    for kimlik in sorted(raporlar, key=lambda k: (len(k), k)):
        s, m, o = eslestir_ayrintili(raporlar[kimlik], kimlik, veri, kesif)
        satirlar += s
        maskeler += m
        ozet.update(o)
    return {"satirlar": satirlar, "maskeler": maskeler, "ozet": dict(ozet)}


# --------------------------------------------------------------------------- duyarlılık (S9) ve CSV

def duyarlilik(maskeler: list[dict], tanilar=None, kati: bool = False) -> list[dict]:
    """S9 duyarlilik.csv satırları. tanilar verilmezse maskelerde geçenler (TANI_ADLARI sırasıyla).
    Hiç gerçek bulgusu olmayan tanıda duyarlılık boş bırakılır."""
    alan = "yakalandi_kati" if kati else "yakalandi"
    if tanilar is None:
        tanilar = [t for t in TANI_ADLARI if any(m["dentex_tani"] == t for m in maskeler)]
    satirlar = []
    for t in tanilar:
        ilgili = [m for m in maskeler if m["dentex_tani"] == t]
        n, k = len(ilgili), sum(bool(m[alan]) for m in ilgili)
        satirlar.append({"dentex_tani": t, "gercek_bulgu": n, "yakalanan": k,
                         "duyarlilik": round(k / n, 4) if n else ""})
    return satirlar


def csv_yaz(satirlar: list[dict], yol, sutunlar: list[str]) -> Path:
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=sutunlar)
        w.writeheader()
        w.writerows(satirlar)
    return yol


# --------------------------------------------------------------------------- K4-D3: gerçek etiketten rapor

def gercek_etiket_raporu(veri, kimlik: str, kesif: bool = False, koseye: bool = False) -> dict:
    """Tufts uzman maskelerinden "model çıktısı" gibi S6 raporu üretir (kendi kendini test, K4-D3).
    Her lezyon için tanı kutusu = maskenin kutusu; diş = lezyonla en çok örtüşen kalıcı Tufts dişi.
    koseye=True: bütün tanı kutuları sol üst köşeye ([0, 0, 8, 8]) taşınır (beklenen duyarlılık 0)."""
    veri = _veri(veri)
    W, H = veri.boyut(kimlik)
    tanilar = set(degerlendirilen_tanilar(veri.esleme, kesif))
    disler = [d for d in veri.dis_maskeleri(kimlik) if d["fdi"] is not None]
    bulgular = []
    for l in veri.anormallik_maskeleri(kimlik, kesif=True):
        if l["dentex_tani"] not in tanilar:
            continue
        kutu = [0, 0, 8, 8] if koseye else maske_kutusu(l["maske"])
        i = None if koseye else _en_cok([int(np.logical_and(l["maske"], d["maske"]).sum()) for d in disler])
        if i is None:
            bulgular.append({"dis": None, "tani": l["dentex_tani"], "guven": 1.0, "kutu": kutu, "dis_kutusu": None,
                             "eslesme_iou": None, "dusuk_guven": True})
        else:
            dk = maske_kutusu(disler[i]["maske"])
            bulgular.append({"dis": int(disler[i]["fdi"]), "tani": l["dentex_tani"], "guven": 1.0, "kutu": kutu,
                             "dis_kutusu": dk, "eslesme_iou": round(_iou(kutu, dk), 4), "dusuk_guven": False})
    return {"goruntu": f"{kimlik}.JPG", "genislik": W, "yukseklik": H,
            "model": {"kaynak": "tufts_gercek_etiket", "koseye": koseye}, "bulgular": bulgular}
