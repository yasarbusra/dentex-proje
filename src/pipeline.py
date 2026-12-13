"""Uçtan uca akış (K6-D1, sözleşme S7): röntgen -> dental rapor (S6).

    from src.pipeline import calistir
    raporlar = calistir(["val_0.png"], "cikti/", dis_agirlik, tani_agirlik)

    python -m src.pipeline --girdi <klasör> --cikti <klasör> --dis <pt> --tani <pt>

Sıra: dis_tahmin (K2) -> son_islem (K2) -> tani_tahmin (K3) -> birlestir (K3) -> rapor_yaz (K3).
Bu dosya yalnızca çağırır; eşikler yaml'lardan okunur, burada sayı sabitlenmez.
"""
import argparse
from pathlib import Path

import yaml

ESIK_DIS = "configs/esik_dis.yaml"
ESIK_TANI = "configs/esik_tani.yaml"
UZANTILAR = (".png", ".jpg", ".jpeg")


def _esik_oku(yol, zorunlu: tuple) -> dict:
    ayar = yaml.safe_load(Path(yol).read_text(encoding="utf-8")) or {}
    eksik = [ad for ad in zorunlu if ayar.get(ad) is None]
    if eksik:
        raise ValueError(f"{yol}: eksik ayar {eksik}")
    return ayar


def _goruntu_oku(yol):
    """Gri ya da renkli röntgeni RGB dizi olarak okur. cv2: model çıkarımıyla aynı okuyucu."""
    import cv2
    im = cv2.imread(str(yol), cv2.IMREAD_COLOR)
    if im is None:
        raise ValueError(f"görüntü okunamadı: {yol}")
    return im[..., ::-1].copy()


def calistir(goruntu_yollari: list[str], cikti_klasoru: str,
             dis_agirlik: str, tani_agirlik: str,
             esik_dis: str = ESIK_DIS,
             esik_tani: str = ESIK_TANI,
             gorsel: bool = True,
             ap: bool = False,
             son_islemsiz_klasoru: str | None = None) -> list[str]:
    """Her görüntü için <cikti_klasoru>/<ad>.json (gorsel=True ise .png de) yazar; JSON yollarını döner.

    ap=True: tanı bulucu `conf_rapor` yerine `conf_ap` ile çalışır (D-06); raporun `conf_rapor` alanına
    kullanılan eşik yazılır. son_islemsiz_klasoru: aynı çıkarımdan, `son_islem` uygulanmadan ikinci bir
    rapor kümesi de yazar (yalnız JSON).
    """
    from src.postprocess.birlestirme import birlestir          # K3
    from src.postprocess.numaralandirma import son_islem       # K2
    from src.report.rapor import rapor_yaz                     # K3
    from src.report.tani_tahmin import tani_tahmin             # K3
    from src.train.tahmin import dis_tahmin                    # K2

    # Uzun koşunun ortasında patlamasın diye girdiler baştan denetlenir
    yollar = [Path(y) for y in goruntu_yollari]
    for y in [*yollar, Path(dis_agirlik), Path(tani_agirlik)]:
        if not y.is_file():
            raise FileNotFoundError(f"dosya yok: {y}")
    adlar = [y.stem for y in yollar]
    yinelenen = sorted({a for a in adlar if adlar.count(a) > 1})
    if yinelenen:
        raise ValueError(f"aynı adlı görüntüler birbirinin raporunun üzerine yazar: {yinelenen[:5]}")
    cikti = Path(cikti_klasoru)
    if gorsel and any(y.parent.resolve() == cikti.resolve() for y in yollar):
        raise ValueError("çıktı klasörü girdi klasörüyle aynı olamaz: rapor görseli röntgenin üzerine yazar")

    if son_islemsiz_klasoru is not None:
        diger = Path(son_islemsiz_klasoru).resolve()
        if diger == cikti.resolve() or any(y.parent.resolve() == diger for y in yollar):
            raise ValueError("son işlemsiz klasörü, çıktı ve girdi klasörlerinden farklı olmalı")

    ed = _esik_oku(esik_dis, ("conf",))
    tani_esigi = "conf_ap" if ap else "conf_rapor"
    et = _esik_oku(esik_tani, (tani_esigi, "iou_birlestirme"))
    dis_ek = {ad: ed[ad] for ad in ("agnostic_nms", "iou", "imgsz") if ad in ed}
    tani_ek = {ad: et[ad] for ad in ("imgsz",) if ad in et}
    model = {"dis": Path(dis_agirlik).name, "tani": Path(tani_agirlik).name, "conf_rapor": et[tani_esigi]}

    raporlar = []
    for yol in yollar:
        im = _goruntu_oku(yol)
        yukseklik, genislik = im.shape[:2]
        ham = dis_tahmin(str(yol), str(dis_agirlik), ed["conf"], **dis_ek)
        disler = son_islem([dict(d) for d in ham])
        tanilar = tani_tahmin(str(yol), str(tani_agirlik), et[tani_esigi], **tani_ek)
        bulgular = birlestir(tanilar, disler, iou_esik=et["iou_birlestirme"])
        raporlar.append(rapor_yaz(yol.name, genislik, yukseklik, bulgular, model, str(cikti),
                                  goruntu=im if gorsel else None))
        if son_islemsiz_klasoru is not None:
            rapor_yaz(yol.name, genislik, yukseklik, birlestir(tanilar, ham, iou_esik=et["iou_birlestirme"]),
                      model, str(son_islemsiz_klasoru))
    return raporlar


def main(argv=None) -> list[str]:
    ap = argparse.ArgumentParser(prog="python -m src.pipeline", description=__doc__.splitlines()[0])
    ap.add_argument("--girdi", required=True, type=Path, help="röntgen klasörü (png/jpg)")
    ap.add_argument("--cikti", required=True, help="rapor klasörü")
    ap.add_argument("--dis", required=True, help="diş bulucu ağırlığı")
    ap.add_argument("--tani", required=True, help="tanı bulucu ağırlığı")
    ap.add_argument("--esik-dis", default=ESIK_DIS)
    ap.add_argument("--esik-tani", default=ESIK_TANI)
    ap.add_argument("--gorselsiz", action="store_true", help="yalnız JSON yaz")
    ap.add_argument("--ap", action="store_true", help="AP hesabı: tanı eşiği conf_ap, görsel yazılmaz")
    ap.add_argument("--son-islemsiz-cikti", help="son işlem uygulanmamış raporların ayrıca yazılacağı klasör")
    ap.add_argument("--haric", type=Path, help="atlanacak görüntü adları (satır başına bir ad)")
    a = ap.parse_args(argv)
    if not a.girdi.is_dir():
        ap.error(f"klasör yok: {a.girdi}")
    yollar = sorted(str(p) for p in a.girdi.iterdir() if p.suffix.lower() in UZANTILAR)
    if a.haric:
        haric = {s.strip() for s in a.haric.read_text(encoding="utf-8").splitlines()}
        yollar = [y for y in yollar if Path(y).name not in haric]
    if not yollar:
        ap.error(f"{a.girdi} içinde görüntü yok ({', '.join(UZANTILAR)})")
    raporlar = calistir(yollar, a.cikti, a.dis, a.tani, a.esik_dis, a.esik_tani, gorsel=not (a.gorselsiz or a.ap),
                        ap=a.ap, son_islemsiz_klasoru=a.son_islemsiz_cikti)
    print(f"{len(raporlar)} rapor yazıldı: {a.cikti}")
    return raporlar


if __name__ == "__main__":
    main()
