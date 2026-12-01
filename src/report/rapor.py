"""Dental rapor yazıcı (K3-A4, S6): <cikti_klasoru>/<ad>.json (+ görüntü verilirse <ad>.png).

    from src.report.rapor import rapor_yaz
    yol = rapor_yaz("test_0042.png", 2900, 1400, bulgular, {"dis": "dis_bulucu_final.pt",
                    "tani": "tani_bulucu_final.pt", "conf_rapor": 0.3}, "cikti/", goruntu=np_dizi)

Görsel PIL ile çizilir: cv2.putText Türkçe harfleri (ç, ü, ö) basamıyor.
"""
import json
from pathlib import Path

import numpy as np
from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

from src.common.sabitler import TANI_ADLARI
from src.report.sema import rapor_dogrula

# Tanı başına renk (TANI_ADLARI sırası); düşük güvenli eşleşme kesikli değil, ince çizilir.
RENKLER = dict(zip(TANI_ADLARI, [(230, 126, 34), (192, 57, 43), (142, 68, 173), (39, 174, 96)]))


def _ciz(goruntu: np.ndarray, bulgular: list[dict]) -> Image.Image:
    img = Image.fromarray(goruntu).convert("RGB")
    ciz = ImageDraw.Draw(img)
    boy = max(14, img.height // 60)
    font = ImageFont.truetype(font_manager.findfont("DejaVu Sans"), boy)
    kalin = max(2, img.height // 400)
    for b in bulgular:
        renk = RENKLER[b["tani"]]
        ciz.rectangle(b["kutu"], outline=renk, width=kalin if not b["dusuk_guven"] else max(1, kalin // 2))
        etiket = f"{b['dis'] if b['dis'] is not None else '?'} · {b['tani']} · {b['guven']:.2f}"
        x, y = b["kutu"][0], max(0, b["kutu"][1] - boy - 4)
        ciz.rectangle(ciz.textbbox((x, y), etiket, font=font), fill=renk)
        ciz.text((x, y), etiket, fill=(255, 255, 255), font=font)
    return img


def rapor_yaz(goruntu_adi, genislik, yukseklik, bulgular, model_bilgisi, cikti_klasoru, goruntu=None) -> str:
    rapor = {"goruntu": goruntu_adi, "genislik": int(genislik), "yukseklik": int(yukseklik),
             "model": model_bilgisi, "bulgular": bulgular}
    rapor_dogrula(rapor)
    if goruntu is not None and goruntu.shape[:2] != (rapor["yukseklik"], rapor["genislik"]):
        raise ValueError(f"görüntü boyutu {goruntu.shape[:2]} rapordakiyle ({yukseklik}, {genislik}) uyuşmuyor")

    klasor = Path(cikti_klasoru)
    klasor.mkdir(parents=True, exist_ok=True)
    yol = klasor / (Path(goruntu_adi).stem + ".json")
    yol.write_text(json.dumps(rapor, ensure_ascii=False, indent=2), encoding="utf-8")
    if goruntu is not None:
        _ciz(goruntu, bulgular).save(yol.with_suffix(".png"))
    return str(yol)
