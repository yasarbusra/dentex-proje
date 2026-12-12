"""Tufts'ta toplu EigenCAM dikkat haritası üretimi (K2-I, sözleşme S10). Tüketen: K5 (göz analizi), K1 (paneller).

    from src.dikkat.tufts_haritalari import tufts_haritalari_uret
    kayit = tufts_haritalari_uret("<KOK>/outputs/dikkat/eigencam", "<KOK>/weights/tani_bulucu_final.pt",
                                  beklenen_md5="70977ef451af490419dd150ce74cc803")

- Her Tufts röntgeninde K1'in `eigencam_haritasi()` fonksiyonu çağrılır (katman `model.15`, `results/dikkat/katman_secimi.md`)
  ve **tanı bulucunun dondurulmuş ağırlığı** kullanılır (K3-D3). Tufts'ta ağırlık, eşik ya da katman ayarı yapılmaz.
- Çıktı `<cikti>/<kimlik>.npy`: HxW float32, orijinal röntgen boyutunda, negatifsiz, toplamı 1 (her dosya yazılmadan önce
  `harita_dogrula` ile kontrol edilir; tutmazsa hata, dosya yazılmaz).
- Parça parça çalışır; var olan `.npy` atlanır, yani hücre kesilirse yeniden çalıştırmak kaldığı yerden sürdürür.
- Haritalar önce yerel diske yazılır, sonra Drive'a kopyalanır (Drive'a doğrudan yazma Colab'da ara sıra
  FileNotFoundError / OSError 95 veriyor; kopya 3 kez denenir, olmazsa o görüntü `yazilamayan` listesine girer).
- `<cikti>/kayit.json`: ağırlık MD5'i, katman ve sayılar. Aynı klasörü başka ağırlık ya da katmanla sürdürmek hata verir.
- Tufts görseli ya da haritası depoya GİRMEZ (D-17): çıktı klasörü Drive'dadır.

Bu dosyanın sahibi K2'dir.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import time
from pathlib import Path

import numpy as np

KATMAN = "model.15"  # K1-J3, results/dikkat/katman_secimi.md; değiştirilmez
TOLERANS = 1e-6


def md5(yol) -> str:
    h = hashlib.md5()
    with open(yol, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


def harita_dogrula(harita: np.ndarray, sekil) -> None:
    """S10 koşulları; tutmazsa AssertionError."""
    assert harita.shape == tuple(sekil[:2]), f"şekil {harita.shape} != röntgen {tuple(sekil[:2])}"
    assert harita.dtype == np.float32, f"tür {harita.dtype} != float32"
    assert np.isfinite(harita).all(), "NaN/sonsuz değer var"
    assert (harita >= 0).all(), "negatif değer var"
    assert abs(float(harita.sum(dtype=np.float64)) - 1.0) < TOLERANS, f"toplam {harita.sum(dtype=np.float64)} != 1"


def _kopyala(kaynak: Path, hedef: Path, deneme: int = 3, bekle: float = 2.0) -> bool:
    for i in range(deneme):
        try:
            hedef.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(kaynak, hedef)
            return True
        except OSError:
            if i < deneme - 1:
                time.sleep(bekle * (i + 1))
    return False


def _kayit_oku_yaz(cikti: Path, meta: dict) -> dict:
    yol = cikti / "kayit.json"
    if yol.exists():
        eski = json.loads(yol.read_text(encoding="utf-8"))
        for alan in ("agirlik_md5", "katman"):
            if eski.get(alan) != meta[alan]:
                raise ValueError(f"{cikti} başka {alan} ile üretilmiş ({eski.get(alan)} != {meta[alan]}); yeni klasör kullanın")
        return eski
    return dict(meta, calistirmalar=[])


def tufts_haritalari_uret(cikti_klasoru, agirlik, katman: str = KATMAN, veri=None, parca: int = 100,
                          n: int | None = None, yerel_klasor="/content/dikkat_yerel", beklenen_md5: str | None = None,
                          harita_fn=None, bekle: float = 2.0) -> dict:
    """S10 haritalarını üretir; kayıt sözlüğünü döner (kayit.json'a da yazılır).

    `veri`: `tufts_listele()` ve `goruntu_yukle(kimlik)` sunan nesne (varsayılan `src.tufts.yukle.TuftsVeri()`).
    `harita_fn`: testler için; varsayılan K1'in `eigencam_haritasi`.
    """
    cikti, yerel = Path(cikti_klasoru), Path(yerel_klasor)
    agirlik_md5 = md5(agirlik)
    if beklenen_md5 and agirlik_md5 != beklenen_md5:
        raise ValueError(f"ağırlık MD5 {agirlik_md5} != beklenen {beklenen_md5} (dondurulmuş ağırlık değil)")
    if veri is None:
        from src.tufts.yukle import TuftsVeri
        veri = TuftsVeri()
    if harita_fn is None:
        from src.dikkat.eigencam import eigencam_haritasi as harita_fn

    cikti.mkdir(parents=True, exist_ok=True)
    yerel.mkdir(parents=True, exist_ok=True)
    kayit = _kayit_oku_yaz(cikti, {"agirlik": str(agirlik), "agirlik_md5": agirlik_md5, "katman": katman,
                                   "sozlesme": "S10: HxW float32, orijinal boyut, negatifsiz, toplam 1"})
    kimlikler = list(veri.tufts_listele())[:n]
    var = {p.stem for p in cikti.glob("*.npy")}
    uretilen, atlanan, yazilamayan = [], [], []
    for bas in range(0, len(kimlikler), parca):
        for kimlik in kimlikler[bas:bas + parca]:
            if kimlik in var:
                atlanan.append(kimlik)
                continue
            goruntu = veri.goruntu_yukle(kimlik)
            harita = np.asarray(harita_fn(str(agirlik), goruntu, katman), dtype=np.float32)
            harita_dogrula(harita, goruntu.shape)
            gecici = yerel / f"{kimlik}.npy"
            np.save(gecici, harita)
            if _kopyala(gecici, cikti / f"{kimlik}.npy", bekle=bekle):
                uretilen.append(kimlik)
                gecici.unlink()
            else:
                yazilamayan.append(kimlik)
        print(f"[K2-I] {min(bas + parca, len(kimlikler))}/{len(kimlikler)} | yeni {len(uretilen)} "
              f"| atlanan {len(atlanan)} | yazılamayan {len(yazilamayan)}", flush=True)
    kayit["calistirmalar"].append({"tarih": time.strftime("%Y-%m-%d %H:%M"), "istenen": len(kimlikler),
                                   "uretilen": len(uretilen), "atlanan": len(atlanan), "yazilamayan": yazilamayan})
    kayit["toplam_harita"] = len({p.stem for p in cikti.glob("*.npy")})
    _kopyala_json = yerel / "kayit.json"
    _kopyala_json.write_text(json.dumps(kayit, ensure_ascii=False, indent=2), encoding="utf-8")
    _kopyala(_kopyala_json, cikti / "kayit.json", bekle=bekle)
    return kayit
