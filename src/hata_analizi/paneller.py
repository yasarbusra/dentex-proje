"""K1-F1: Tufts ve DENTEX için 4'lü hata analizi paneli (röntgen · model kutusu · dikkat · göz)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from src.report.rapor import _ciz


def _rgb_hazirla(goruntu: np.ndarray) -> np.ndarray:
    arr = np.asarray(goruntu)
    if arr.ndim == 2:
        return np.stack([arr, arr, arr], axis=-1)
    if arr.ndim == 3 and arr.shape[2] == 4:
        return arr[:, :, :3]
    return arr


def _harita_normalize(harita: np.ndarray) -> np.ndarray:
    h = np.asarray(harita, dtype=np.float32)
    h = np.nan_to_num(h, nan=0.0, posinf=0.0, neginf=0.0)
    h = np.maximum(h, 0.0)
    mx = float(h.max()) if h.size else 0.0
    return (h / mx) if mx > 0 else h


def panel_ciz(
    goruntu: np.ndarray,
    bulgular: list[dict],
    dikkat_haritasi: np.ndarray | None = None,
    goz_haritasi: np.ndarray | None = None,
    baslik: str | None = None,
    cikti_yolu: str | Path | None = None,
) -> Image.Image:
    """Tek görüntü için yan yana 4'lü hata analizi paneli üretir."""
    rgb = _rgb_hazirla(goruntu)
    kutu_img = np.asarray(_ciz(rgb, bulgular))

    fig, axes = plt.subplots(1, 4, figsize=(22, 4.8), dpi=140)
    axes[0].imshow(rgb)
    axes[0].set_title("1. Orijinal Röntgen")

    axes[1].imshow(kutu_img)
    axes[1].set_title(f"2. Model Tahmini ({len(bulgular)} bulgu)")

    axes[2].imshow(rgb)
    if dikkat_haritasi is not None:
        axes[2].imshow(_harita_normalize(dikkat_haritasi), cmap="jet", alpha=0.45, vmin=0.0, vmax=1.0)
        axes[2].set_title("3. Dikkat Haritası (EigenCAM)")
    else:
        axes[2].text(0.5, 0.5, "Dikkat haritası yok", color="white", ha="center", va="center",
                     transform=axes[2].transAxes, bbox=dict(facecolor="black", alpha=0.6))
        axes[2].set_title("3. Dikkat Haritası (Yok)")

    axes[3].imshow(rgb)
    if goz_haritasi is not None:
        axes[3].imshow(_harita_normalize(goz_haritasi), cmap="inferno", alpha=0.45, vmin=0.0, vmax=1.0)
        axes[3].set_title("4. Uzman Göz Haritası")
    else:
        axes[3].text(0.5, 0.5, "Uzman göz haritası yok\n(DENTEX val)", color="white", ha="center", va="center",
                     transform=axes[3].transAxes, bbox=dict(facecolor="black", alpha=0.6))
        axes[3].set_title("4. Uzman Göz Haritası (Yok)")

    for ax in axes:
        ax.axis("off")
    if baslik:
        fig.suptitle(baslik, fontsize=12, fontweight="bold")
    plt.tight_layout()

    fig.canvas.draw()
    w, h = fig.canvas.get_width_height()
    buf = np.frombuffer(fig.canvas.buffer_rgba(), dtype=np.uint8).reshape(h, w, 4)[:, :, :3]
    panel_img = Image.fromarray(buf)
    if cikti_yolu is not None:
        hedef = Path(cikti_yolu)
        hedef.parent.mkdir(parents=True, exist_ok=True)
        panel_img.save(hedef)
    plt.close(fig)
    return panel_img


def panel_rapordan_ciz(
    goruntu: np.ndarray,
    rapor_json_yolu: str | Path,
    dikkat_npy_yolu: str | Path | None = None,
    goz_haritasi: np.ndarray | None = None,
    cikti_yolu: str | Path | None = None,
) -> Image.Image:
    """S6 JSON raporu ve isteğe bağlı S10 .npy haritasından 4'lü panel üretir."""
    rapor = json.loads(Path(rapor_json_yolu).read_text(encoding="utf-8"))
    dikkat = np.load(dikkat_npy_yolu) if dikkat_npy_yolu is not None else None
    baslik = f"{rapor.get('goruntu', Path(rapor_json_yolu).stem)} · {len(rapor.get('bulgular', []))} bulgu"
    return panel_ciz(
        goruntu=goruntu,
        bulgular=rapor.get("bulgular", []),
        dikkat_haritasi=dikkat,
        goz_haritasi=goz_haritasi,
        baslik=baslik,
        cikti_yolu=cikti_yolu,
    )


import io
import random
import re
import shutil
import zipfile
import pandas as pd

from src.common.yollar import drive_kok
from src.tufts.numara import evrensel_to_fdi
from src.tufts.yukle import (
    goz_haritasi_yukle,
    goruntu_yukle,
    sesli_dusunme,
)


def hata_havuzlari_kur(
    eslesme_yolu: str | Path = "results/tufts/eslesme.csv",
    numara_yolu: str | Path = "results/tufts/numara_dogrulugu.csv",
) -> dict[str, list[str]]:
    """Tufts sonuç CSV'lerinden 3 hata kategorisi için sıralı benzersiz kimlik havuzları kurar."""
    eslesme = pd.read_csv(eslesme_yolu)
    numara = pd.read_csv(numara_yolu)

    yanlis_alarm = sorted(
        {str(int(x)) for x in eslesme.loc[eslesme["grup"] == "yanlis_alarm", "goruntu"].dropna()},
        key=int,
    )
    kacirilan = sorted(
        {str(int(x)) for x in eslesme.loc[eslesme["grup"] == "kacirilan", "goruntu"].dropna()},
        key=int,
    )
    yanlis_numara = sorted(
        {
            str(int(x))
            for x in numara.loc[numara["model_fdi"].notna() & (numara["dogru"] == 0), "goruntu"].dropna()
        },
        key=int,
    )
    return {
        "yanlis_alarm": yanlis_alarm,
        "kacirilan": kacirilan,
        "yanlis_numara": yanlis_numara,
    }


def ornek_sec(
    havuzlar: dict[str, list[str]],
    n: int = 6,
    seed: int = 42,
    cikti_csv: str | Path | None = "results/hata_analizi/secilen_ornekler.csv",
) -> dict[str, list[str]]:
    """Her havuzdan deterministik olarak n örnek seçer ve CSV'ye kaydeder."""
    rng = random.Random(seed)
    secilen: dict[str, list[str]] = {}
    satirlar = []
    for kategori in ["yanlis_alarm", "kacirilan", "yanlis_numara"]:
        havuz = havuzlar[kategori]
        secilen[kategori] = rng.sample(havuz, min(n, len(havuz)))
        for k in secilen[kategori]:
            satirlar.append({"kategori": kategori, "goruntu": str(k)})

    if cikti_csv is not None:
        hedef = Path(cikti_csv)
        hedef.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(satirlar).to_csv(hedef, index=False)
    return secilen


def _metinden_fdi_cikar(metin: str | None) -> list[int]:
    """Sesli düşünme metninden Universal (#1..#32) ve olası FDI numaralarını çıkarır; ham metin döndürmez."""
    if not metin:
        return []
    bulunan: set[int] = set()
    for m in re.findall(r"#\s*(\d{1,2})\b|(?:tooth|number)\s*(\d{1,2})\b", metin, flags=re.I):
        ham = m[0] or m[1]
        if ham:
            no = int(ham)
            if 1 <= no <= 32:
                fdi = evrensel_to_fdi(no)
                if fdi is not None:
                    bulunan.add(int(fdi))
    for m in re.findall(r"\b([1-4][1-8])\b", metin):
        bulunan.add(int(m))
    return sorted(bulunan)


def _uzman_gorusu_ozetle(metin: str | None, hedef_fdi_listesi: list[int]) -> tuple[str, str]:
    """Ham uzman metnini dışarı sızdırmadan kısa Türkçe bulgu özeti ve diş eşleşme durumu üretir."""
    if not metin or not str(metin).strip():
        return "sesli_dusunme_yok", "Belirtilmemis"

    low = str(metin).lower()
    etiketler = []
    anahtarlar = [
        ("periapikal/radyolusensi", r"periapical|radiolucen|abscess|lesion|apical"),
        ("curuk", r"caries|carious|decay|cavity"),
        ("gomulu_dis", r"impacted|unerupted|embedded"),
        ("dolgu/kanal/kron", r"restoration|filling|amalgam|composite|crown|root canal|endodontic"),
        ("kemik_kaybi", r"bone loss|periodontal"),
        ("eksik_dis", r"missing|edentulous|extracted"),
    ]
    for ad, desen in anahtarlar:
        if re.search(desen, low):
            etiketler.append(ad)
    if not etiketler:
        etiketler.append("genel_degerlendirme")

    metin_fdi = _metinden_fdi_cikar(metin)
    if not hedef_fdi_listesi or not metin_fdi:
        eslesme = "Belirtilmemis"
    elif any(f in metin_fdi for f in hedef_fdi_listesi):
        eslesme = "Evet"
    else:
        eslesme = "Hayir"

    return ", ".join(etiketler), eslesme


def _ayna_fdi(fdi: int) -> int:
    q, t = divmod(int(fdi), 10)
    ayna_q = {1: 2, 2: 1, 3: 4, 4: 3}.get(q, q)
    return ayna_q * 10 + t


def _yanlis_numara_nedeni(alt_df: pd.DataFrame, toplam_tufts_dis: int) -> tuple[str, str]:
    ciftler = []
    nedenler = set()
    eksik_ipucu = toplam_tufts_dis < 28
    for _, r in alt_df.iterrows():
        tf = int(r["tufts_fdi"])
        mf = int(r["model_fdi"])
        ciftler.append(f"{tf}->{mf}")
        if int(r.get("ayna_hatasi", 0) or 0) == 1 or _ayna_fdi(tf) == mf:
            nedenler.add("ayna_hatasi")
        elif (tf // 10 == mf // 10) and abs((tf % 10) - (mf % 10)) == 1:
            nedenler.add("komsu_+-1")
        elif tf // 10 != mf // 10:
            nedenler.add("kadran_hatasi")
        else:
            nedenler.add("uzak_fdi_kaymasi")
        if int(r.get("duzeltildi", 0) or 0) == 1:
            nedenler.add("duzeltme_sonrasi")
    if eksik_ipucu:
        nedenler.add("eksik_disli_cene")
    return "; ".join(ciftler[:5]), ", ".join(sorted(nedenler))


def tufts_panelleri_ve_ozet(
    secilen: dict[str, list[str]],
    yerel_kok: str | Path = "/content/hata_analizi",
    eslesme_yolu: str | Path = "results/tufts/eslesme.csv",
    numara_yolu: str | Path = "results/tufts/numara_dogrulugu.csv",
    drive_kopyala: bool = True,
) -> pd.DataFrame:
    """Seçilen örnekler için 18 adet 4'lü panel ve özet tablo üretir."""
    kok = drive_kok()
    rapor_dir = kok / "outputs" / "tufts_rapor"
    eig_zip = kok / "outputs" / "dikkat_eigencam_tufts.zip"
    yerel = Path(yerel_kok)
    yerel.mkdir(parents=True, exist_ok=True)

    eslesme = pd.read_csv(eslesme_yolu)
    numara = pd.read_csv(numara_yolu)
    ozet_satirlar = []

    with zipfile.ZipFile(eig_zip, "r") as zf:
        zip_isimleri = set(zf.namelist())
        for kategori, kimlikler in secilen.items():
            for kimlik in kimlikler:
                k_str = str(kimlik)
                k_int = int(kimlik)
                goruntu = goruntu_yukle(k_str)
                goz = goz_haritasi_yukle(k_str)

                zip_uye = f"eigencam/{k_str}.npy"
                if zip_uye not in zip_isimleri:
                    aday = [n for n in zip_isimleri if n.endswith(f"/{k_str}.npy") or n == f"{k_str}.npy"]
                    if not aday:
                        raise FileNotFoundError(f"Zip içinde dikkat haritası yok: {k_str}")
                    zip_uye = aday[0]
                dikkat = np.load(io.BytesIO(zf.read(zip_uye)))

                assert goruntu.shape[:2] == dikkat.shape[:2] == goz.shape[:2], (
                    f"Boyut uyuşmazlığı ({k_str}): img={goruntu.shape[:2]}, dikkat={dikkat.shape[:2]}, goz={goz.shape[:2]}"
                )

                rapor_yolu = rapor_dir / f"{k_str}.json"
                rapor = json.loads(rapor_yolu.read_text(encoding="utf-8"))
                bulgular = rapor.get("bulgular", [])

                cikti_png = yerel / kategori / f"{k_str}.png"
                panel_ciz(
                    goruntu=goruntu,
                    bulgular=bulgular,
                    dikkat_haritasi=dikkat,
                    goz_haritasi=goz,
                    baslik=f"{kategori} | {k_str} · {len(bulgular)} model bulgusu",
                    cikti_yolu=cikti_png,
                )

                alt_e = eslesme[eslesme["goruntu"] == k_int]
                alt_n = numara[numara["goruntu"] == k_int]
                metin = sesli_dusunme(k_str)

                if kategori == "yanlis_alarm":
                    ya = alt_e[alt_e["grup"] == "yanlis_alarm"]
                    hedef_fdi = [int(x) for x in ya["dis_fdi"].dropna().tolist()]
                    detay = "; ".join(
                        f"{r['dentex_tani']} (FDI={int(r['dis_fdi']) if pd.notna(r['dis_fdi']) else 'yok'}, guven={r['guven']:.3f}, esik_farki=+{r['guven']-0.35:.3f})"
                        for _, r in ya.iterrows()
                    )
                    olasi_neden = "esige_yakin" if (ya["guven"] < 0.45).any() else "yuksek_guvenli_yanlis_alarm"
                elif kategori == "kacirilan":
                    kc = alt_e[alt_e["grup"] == "kacirilan"]
                    hedef_fdi = [int(x) for x in kc["dis_fdi"].dropna().tolist()]
                    detay = "; ".join(
                        f"tufts={r['dentex_tani']} (FDI={int(r['dis_fdi']) if pd.notna(r['dis_fdi']) else 'dis_kutusu_yok'})"
                        for _, r in kc.iterrows()
                    )
                    if kc["dis_fdi"].isna().any():
                        olasi_neden = "dis_kutusu_yok_D20"
                    elif len(bulgular) == 0:
                        olasi_neden = "model_hic_bulgu_uretmedi"
                    else:
                        olasi_neden = "esik_alti_veya_sinif_farki"
                else:
                    yn = alt_n[alt_n["model_fdi"].notna() & (alt_n["dogru"] == 0)]
                    hedef_fdi = sorted({int(x) for x in yn["tufts_fdi"].tolist()})
                    detay, olasi_neden = _yanlis_numara_nedeni(yn, toplam_tufts_dis=len(alt_n))

                uzman_ozet, uzman_eslesme = _uzman_gorusu_ozetle(metin, hedef_fdi)
                ozet_satirlar.append({
                    "kategori": kategori,
                    "goruntu": k_str,
                    "model_bulgu_sayisi": len(bulgular),
                    "hedef_fdi": ",".join(str(x) for x in hedef_fdi) if hedef_fdi else "yok",
                    "detay": detay,
                    "olasi_neden": olasi_neden,
                    "uzman_ozeti": uzman_ozet,
                    "uzman_dis_eslesmesi": uzman_eslesme,
                })

    df_ozet = pd.DataFrame(ozet_satirlar)
    df_ozet.to_csv(yerel / "ozet_tablo.csv", index=False)

    if drive_kopyala:
        shutil.copytree(yerel, kok / "outputs" / "hata_analizi", dirs_exist_ok=True)

    return df_ozet
