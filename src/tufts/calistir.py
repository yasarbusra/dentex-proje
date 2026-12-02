"""Dondurulmuş modeli Tufts'ta yeniden eğitmeden çalıştırma (K4-E1, sözleşme S7 -> S6).

    from src.tufts.calistir import tufts_calistir
    kayit = tufts_calistir("<KOK>/outputs/tufts_rapor", dis_agirlik, tani_agirlik)

Komut satırı (Colab, GPU):
    python -m src.tufts.calistir --dis <KOK>/weights/dis_bulucu_final.pt --tani <KOK>/weights/tani_bulucu_final.pt

Tasarım:
1. Akış (S7, K6'nın src.pipeline.calistir) dosya yolu ister. Röntgenler klasörde ya da zip'te olabilir; her
   parçanın görüntüleri geçici bir klasöre ORİJİNAL baytlarıyla (yeniden kodlamadan) yazılır, akış çalışır,
   geçici klasör silinir. Geçici klasör ne depoya ne Drive'a yazılır; Tufts dosyaları yalnız okunur.
2. 100'lük parçalar. Bir parçanın bitip bitmediği raporların kendisinden anlaşılır: parçadaki her kimlik için
   TEK bir rapor var, rapor_oku'dan (K3'ün rapor_dogrula'sı + boyut denetimi) geçiyor ve "goruntu" alanı o
   kimliği gösteriyor. Yarım yazılmış ya da bozuk rapor bu denetimi geçemez; o parça yeniden çalışır.
3. Rapor dosya adına güvenilmez (S6: "<goruntu_adi>.json"; uzantının ada dahil olup olmadığı yazmıyor).
   Kimlik JSON içindeki "goruntu" alanından çıkarılır; JSON okunamıyorsa dosya adından.
4. Akış daima gorsel=False ile çağrılır (D-17: Tufts görseli üretilmez; ayrıca süre).
5. "Ayar değişmedi" kanıtı: <cikti>/calistirma_kaydi.json içinde ağırlık ve eşik dosyalarının yolu ve MD5'i,
   parça sayıları ve tarih. Yeniden başlatmada MD5'ler önceki kayıtla aynı olmalı; değilse hata (iki farklı
   modelin raporları aynı klasörde karışmaz). beklenen_md5 verilirse dondurulmuş dosyalarla da karşılaştırılır.

Ek (K4-F1): dis_tahminleri_calistir() aynı yolla her röntgen için diş bulucu çıktısını (S4, son işlemden sonra)
<cikti>/<kimlik>.json dosyasına yazar. Akış (S7) diş listesini kaydetmediği için numaralandırma doğruluğu bunu
kullanır.
"""
import argparse
import datetime
import hashlib
import json
import tempfile
from pathlib import Path

from src.tufts.eslestir import rapor_oku
from src.tufts.yukle import TuftsVeri, _kimlik

PARCA = 100
KAYIT_ADI = "calistirma_kaydi.json"
DIS_KAYIT_ADI = "dis_tahmin_kaydi.json"
ESIK_DIS = "configs/esik_dis.yaml"      # S4/S7 varsayılanı
ESIK_TANI = "configs/esik_tani.yaml"    # S5/S7 varsayılanı


# --------------------------------------------------------------------------- ayar özeti (tasarım 5)

def md5(yol) -> str:
    h = hashlib.md5()
    with open(yol, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


def ayar_ozetleri(**dosyalar) -> dict:
    """{ad: yol} -> {ad: {"yol": str, "md5": str}}. Dosya yoksa FileNotFoundError."""
    return {ad: {"yol": str(yol), "md5": md5(yol)} for ad, yol in dosyalar.items()}


def _ayar_denetle(ayarlar: dict, kayit_yolu: Path, beklenen_md5: dict | None) -> dict | None:
    for ad, md5_ in (beklenen_md5 or {}).items():
        if ayarlar[ad]["md5"] != md5_:
            raise ValueError(f"{ad}: MD5 {ayarlar[ad]['md5']}, dondurulmuş dosyanınki {md5_}. "
                             "Tufts'ta yalnız dondurulmuş ağırlık ve eşikler kullanılır.")
    if not kayit_yolu.is_file():
        return None
    eski = json.loads(kayit_yolu.read_text(encoding="utf-8"))
    eski_md5 = {ad: a["md5"] for ad, a in eski["ayarlar"].items()}
    yeni_md5 = {ad: a["md5"] for ad, a in ayarlar.items()}
    if eski_md5 != yeni_md5:
        raise ValueError(f"{kayit_yolu} başka ağırlık/eşiklerle başlatılmış ({eski_md5} != {yeni_md5}). "
                         "Raporlar karışmasın: aynı dosyaları ver ya da yeni bir çıktı klasörü kullan.")
    return eski


def _kayit_yaz(yol: Path, kayit: dict):
    gecici = yol.with_suffix(".tmp")
    gecici.write_text(json.dumps(kayit, ensure_ascii=False, indent=2), encoding="utf-8")
    gecici.replace(yol)  # yarım yazılmış kayıt kalmasın


def _simdi() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")


# --------------------------------------------------------------------------- raporların durumu (tasarım 2, 3)

def rapor_dizini(cikti) -> dict[str, list[Path]]:
    """{kimlik: [rapor yolları]}. Kimlik "goruntu" alanından; JSON okunamıyorsa dosya adından."""
    dizin: dict[str, list[Path]] = {}
    for yol in sorted(Path(cikti).glob("*.json")):
        if yol.name in (KAYIT_ADI, DIS_KAYIT_ADI):
            continue
        try:
            veri = json.loads(yol.read_text(encoding="utf-8"))
            kimlik = _kimlik(str(veri["goruntu"]))
        except (OSError, ValueError, KeyError, TypeError):
            kimlik = _kimlik(yol.stem)
        dizin.setdefault(kimlik, []).append(yol)
    return dizin


def gecerli_rapor(yollar, kimlik: str, veri) -> bool:
    """Kimlik için tek bir rapor var, S6'ya uyuyor, boyutu röntgenle aynı ve kendi kimliğini gösteriyor."""
    if not yollar or len(yollar) != 1:
        return False
    try:
        rapor = rapor_oku(yollar[0], beklenen_boyut=veri.boyut(kimlik))
    except (OSError, ValueError):
        return False
    return _kimlik(rapor["goruntu"]) == kimlik


def parca_bitti_mi(grup, dizin: dict, veri) -> bool:
    return all(gecerli_rapor(dizin.get(k), k, veri) for k in grup)


def _gecici_yaz(veri, kimlik: str, klasor) -> str:
    """Röntgeni geçici klasöre orijinal adı ve baytlarıyla yazar (yeniden kodlama yok)."""
    yol = Path(klasor) / veri.goruntu_dosya_adi(kimlik)
    yol.write_bytes(veri.ham_bayt(kimlik))
    return str(yol)


# --------------------------------------------------------------------------- K4-E1

def tufts_calistir(cikti, dis_agirlik, tani_agirlik, esik_dis=ESIK_DIS, esik_tani=ESIK_TANI, akis=None,
                   veri=None, parca: int = PARCA, beklenen_md5: dict | None = None, gecici_kok=None,
                   n: int | None = None) -> dict:
    """Bütün (ya da ilk n) Tufts röntgeninde akışı çalıştırır; biten parçaları atlar. Kaydı döndürür.
    akis: S7 imzalı fonksiyon (verilmezse src.pipeline.calistir). beklenen_md5: {"dis_agirlik": ..., ...}."""
    if akis is None:
        from src.pipeline import calistir as akis  # K6, S7
    veri = veri or TuftsVeri()
    cikti = Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    kayit_yolu = cikti / KAYIT_ADI
    ayarlar = ayar_ozetleri(dis_agirlik=dis_agirlik, tani_agirlik=tani_agirlik, esik_dis=esik_dis,
                            esik_tani=esik_tani)
    kayit = _ayar_denetle(ayarlar, kayit_yolu, beklenen_md5) or {
        "surum": 1, "ayarlar": ayarlar, "gorsel": False, "parca": parca, "calistirmalar": []}

    kimlikler = veri.tufts_listele()[:n]
    gruplar = [kimlikler[i:i + parca] for i in range(0, len(kimlikler), parca)]
    bu = {"baslangic": _simdi(), "bitis": None, "calisan_parcalar": [], "atlanan_parcalar": []}
    kayit["calistirmalar"].append(bu)
    dizin = rapor_dizini(cikti)
    for no, grup in enumerate(gruplar):
        if parca_bitti_mi(grup, dizin, veri):
            bu["atlanan_parcalar"].append(no)
            continue
        for k in grup:                       # eski, bozuk ya da çift raporları kaldır; parça baştan yazılır
            for yol in dizin.get(k, []):
                yol.unlink()
        with tempfile.TemporaryDirectory(dir=gecici_kok) as gecici:
            yollar = [_gecici_yaz(veri, k, gecici) for k in grup]
            akis(yollar, str(cikti), str(dis_agirlik), str(tani_agirlik), esik_dis=str(esik_dis),
                 esik_tani=str(esik_tani), gorsel=False)
        dizin = rapor_dizini(cikti)
        eksik = [k for k in grup if not gecerli_rapor(dizin.get(k), k, veri)]
        if eksik:
            raise RuntimeError(f"parça {no}: {len(eksik)} görüntünün raporu yok ya da geçersiz "
                               f"(ilk kimlikler: {eksik[:5]}). Akışın yazdığı dosya adlarını ve boyutları denetle.")
        bu["calisan_parcalar"].append(no)
        _kayit_yaz(kayit_yolu, kayit)        # her parçadan sonra: kaldığı yer kayıtta görünür
    bu["bitis"] = _simdi()
    kayit["toplam_goruntu"] = len(kimlikler)
    kayit["gecerli_rapor"] = sum(gecerli_rapor(dizin.get(k), k, veri) for k in kimlikler)
    _kayit_yaz(kayit_yolu, kayit)
    return kayit


def raporlar(cikti, veri=None) -> dict:
    """{kimlik: rapor yolu}: K4-E2'de toplu_eslestir'e verilir. Geçersiz rapor varsa hata."""
    veri = veri or TuftsVeri()
    dizin = rapor_dizini(cikti)
    gecersiz = [k for k in dizin if not gecerli_rapor(dizin[k], k, veri)]
    if gecersiz:
        raise ValueError(f"{len(gecersiz)} geçersiz rapor (ilk: {gecersiz[:5]}); tufts_calistir'i yeniden çalıştır")
    return {k: dizin[k][0] for k in dizin}


# --------------------------------------------------------------------------- K4-F1 için diş tahminleri (S4)

def _dis_dosyasi_gecerli(yol: Path, kimlik: str) -> bool:
    try:
        d = json.loads(yol.read_text(encoding="utf-8"))
        return _kimlik(d["goruntu"]) == kimlik and isinstance(d["disler"], list)
    except (OSError, ValueError, KeyError, TypeError):
        return False


def dis_tahminleri_calistir(cikti, dis_agirlik, esik_dis=ESIK_DIS, tahmin=None, son_islem=None, veri=None,
                            beklenen_md5: dict | None = None, gecici_kok=None, n: int | None = None) -> dict:
    """Her röntgen için S4 diş listesini (son işlemden sonra) <cikti>/<kimlik>.json'a yazar; olanları atlar.
    tahmin: dis_tahmin(goruntu_yolu, agirlik, conf, agnostic_nms, iou=..., imgsz=...) (verilmezse K2'nin
    src.train.tahmin'i), son_islem: verilmezse K2'nin src.postprocess.numaralandirma.son_islem'i.
    conf, agnostic_nms ve (varsa) iou, imgsz eşik dosyasından okunur; hiçbiri burada değiştirilmez."""
    import yaml
    if tahmin is None:
        from src.train.tahmin import dis_tahmin as tahmin  # K2, S4
    if son_islem is None:
        from src.postprocess.numaralandirma import son_islem  # K2, S4
    veri = veri or TuftsVeri()
    cikti = Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    kayit_yolu = cikti / DIS_KAYIT_ADI
    ayarlar = ayar_ozetleri(dis_agirlik=dis_agirlik, esik_dis=esik_dis)
    kayit = _ayar_denetle(ayarlar, kayit_yolu, beklenen_md5) or {"surum": 1, "ayarlar": ayarlar, "calistirmalar": []}
    esik = yaml.safe_load(Path(esik_dis).read_text(encoding="utf-8"))
    # iou ve imgsz dis_tahmin'de isteğe bağlı; eşik dosyasında varsa dondurulmuş değer aynen geçirilir
    ek = {ad: esik[ad] for ad in ("iou", "imgsz") if ad in esik}
    bu = {"baslangic": _simdi(), "bitis": None, "yazilan": 0, "atlanan": 0}
    kayit["calistirmalar"].append(bu)
    with tempfile.TemporaryDirectory(dir=gecici_kok) as gecici:
        for k in veri.tufts_listele()[:n]:
            hedef = cikti / f"{k}.json"
            if _dis_dosyasi_gecerli(hedef, k):
                bu["atlanan"] += 1
                continue
            yol = _gecici_yaz(veri, k, gecici)
            disler = son_islem(tahmin(yol, str(dis_agirlik), esik["conf"], esik.get("agnostic_nms", True), **ek))
            Path(yol).unlink()
            gecici_hedef = hedef.with_suffix(".tmp")
            gecici_hedef.write_text(json.dumps({"goruntu": veri.goruntu_dosya_adi(k), "disler": disler},
                                               ensure_ascii=False), encoding="utf-8")
            gecici_hedef.replace(hedef)
            bu["yazilan"] += 1
    bu["bitis"] = _simdi()
    _kayit_yaz(kayit_yolu, kayit)
    return kayit


# --------------------------------------------------------------------------- komut satırı

if __name__ == "__main__":
    from src.common.yollar import drive_kok
    ap = argparse.ArgumentParser(description="Dondurulmuş modeli Tufts'ta çalıştırır (K4-E1)")
    ap.add_argument("--dis", required=True, help="dondurulmuş diş bulucu ağırlığı")
    ap.add_argument("--tani", required=True, help="dondurulmuş tanı bulucu ağırlığı")
    ap.add_argument("--esik-dis", default=ESIK_DIS)
    ap.add_argument("--esik-tani", default=ESIK_TANI)
    ap.add_argument("--cikti", type=Path, default=None, help="varsayılan <KOK>/outputs/tufts_rapor")
    ap.add_argument("--dis-cikti", type=Path, default=None, help="varsayılan <KOK>/outputs/tufts_disler")
    ap.add_argument("--beklenen-md5", type=Path, help='{"dis_agirlik": "...", ...} içeren JSON')
    ap.add_argument("--kok", type=Path, help="Tufts kökü (varsayılan TUFTS_KOK / <KOK>/data/raw/Tufts)")
    ap.add_argument("--parca", type=int, default=PARCA)
    ap.add_argument("--n", type=int)
    ap.add_argument("--disler", action="store_true", help="K4-F1 için diş tahminlerini de yaz")
    a = ap.parse_args()
    beklenen = json.loads(a.beklenen_md5.read_text(encoding="utf-8")) if a.beklenen_md5 else None
    v = TuftsVeri(a.kok)
    k = tufts_calistir(a.cikti or drive_kok() / "outputs" / "tufts_rapor", a.dis, a.tani, a.esik_dis, a.esik_tani,
                       veri=v, parca=a.parca, beklenen_md5=beklenen, n=a.n)
    print(json.dumps({"toplam_goruntu": k["toplam_goruntu"], "gecerli_rapor": k["gecerli_rapor"],
                      "ayarlar": k["ayarlar"]}, ensure_ascii=False, indent=2))
    if a.disler:
        b = {x: beklenen[x] for x in ("dis_agirlik", "esik_dis") if beklenen and x in beklenen} or None
        d = dis_tahminleri_calistir(a.dis_cikti or drive_kok() / "outputs" / "tufts_disler", a.dis, a.esik_dis,
                                    veri=v, beklenen_md5=b, n=a.n)
        print(json.dumps(d["calistirmalar"][-1], ensure_ascii=False))
