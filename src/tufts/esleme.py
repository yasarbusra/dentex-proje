"""Tufts kategorisi <-> DENTEX tanısı eşlemesi (K4-C). Kaynak: configs/kategori_esleme.yaml.

Kararlar (docs/TUFTS_VERI_YAPISI.md §11):
    Periapical      -> periapikal lezyon   analiz: ana       (dış testin ana ölçütü)
    Pericoronal     -> gömülü diş          analiz: kesif     (yalnız keşif analizi)
    Non-Odontogenic -> yok                 analiz: disarida
    Inter-Radicular -> yok                 analiz: disarida
    DENTEX çürük, derin çürük -> Tufts'ta karşılığı yok: degerlendirilemez

Kullanım:
    e = esleme_oku()
    e.dentex_tani("Periapical")                 -> "periapikal lezyon"
    e.dentex_tani("Pericoronal")                -> None   (ana analiz; keşif sızmaz)
    e.dentex_tani("Pericoronal", kesif=True)    -> "gömülü diş"
    e.analiz("Pericoronal")                     -> "kesif"
    e.degerlendirilemez()                       -> ["çürük", "derin çürük"]
    e.ana_tanilar()                             -> ["periapikal lezyon"]

Dosya yüklenirken doğrulanır; tutarsızlık varsa ValueError (sessiz yanlış eşleme olmasın).
"""
from dataclasses import dataclass
from pathlib import Path

from src.common.sabitler import TANI_ADLARI

ESLEME_YAML = Path(__file__).resolve().parents[2] / "configs" / "kategori_esleme.yaml"
ANALIZ_TURLERI = ("ana", "kesif", "disarida")
TANI_DURUMLARI = ("ana", "kesif", "degerlendirilemez")


@dataclass(frozen=True)
class Esleme:
    kategoriler: dict  # {tufts_kategori: {"dentex_tani": str | None, "analiz": str}}
    tanilar: dict      # {dentex_tani: {"tufts_karsiligi": str | None, "durum": str}}
    surum: int = 1

    def bilinen(self, kategori: str) -> bool:
        return kategori in self.kategoriler

    def analiz(self, kategori: str) -> str | None:
        k = self.kategoriler.get(kategori)
        return k["analiz"] if k else None

    def dentex_tani(self, kategori: str, kesif: bool = False) -> str | None:
        """Ana analizde yalnız analiz='ana' olan kategoriler tanı alır. kesif=True ise 'kesif' de alır.
        Eşlemede olmayan kategori -> None."""
        k = self.kategoriler.get(kategori)
        if not k or k["analiz"] == "disarida":
            return None
        if k["analiz"] == "kesif" and not kesif:
            return None
        return k["dentex_tani"]

    def ana_tanilar(self) -> list[str]:
        return [t for t in TANI_ADLARI if self.tanilar[t]["durum"] == "ana"]

    def kesif_tanilari(self) -> list[str]:
        return [t for t in TANI_ADLARI if self.tanilar[t]["durum"] == "kesif"]

    def degerlendirilemez(self) -> list[str]:
        return [t for t in TANI_ADLARI if self.tanilar[t]["durum"] == "degerlendirilemez"]


def esleme_dogrula(veri: dict) -> Esleme:
    """YAML içeriğini doğrular ve Esleme döndürür."""
    if not isinstance(veri, dict):
        raise ValueError("kategori_esleme: içerik sözlük olmalı")
    kat, tan = veri.get("tufts_kategoriler"), veri.get("dentex_tanilari")
    if not isinstance(kat, dict) or not kat:
        raise ValueError("kategori_esleme: 'tufts_kategoriler' eksik")
    if not isinstance(tan, dict):
        raise ValueError("kategori_esleme: 'dentex_tanilari' eksik")

    kategoriler = {}
    for ad, k in kat.items():
        if not isinstance(k, dict):
            raise ValueError(f"kategori_esleme: {ad} sözlük olmalı")
        tani, analiz = k.get("dentex_tani"), k.get("analiz")
        if analiz not in ANALIZ_TURLERI:
            raise ValueError(f"kategori_esleme: {ad} için analiz {analiz!r}; {ANALIZ_TURLERI} olmalı")
        if analiz == "disarida" and tani is not None:
            raise ValueError(f"kategori_esleme: {ad} 'disarida' ise dentex_tani null olmalı")
        if analiz != "disarida" and tani not in TANI_ADLARI:
            raise ValueError(f"kategori_esleme: {ad} için bilinmeyen DENTEX tanısı {tani!r}")
        kategoriler[ad] = {"dentex_tani": tani, "analiz": analiz}

    eksik = set(TANI_ADLARI) - set(tan)
    fazla = set(tan) - set(TANI_ADLARI)
    if eksik or fazla:
        raise ValueError(f"kategori_esleme: dentex_tanilari dört tanıyı tam içermeli (eksik {sorted(eksik)}, "
                         f"fazla {sorted(fazla)})")
    tanilar = {}
    for ad in TANI_ADLARI:
        t = tan[ad] or {}
        karsilik, durum = t.get("tufts_karsiligi"), t.get("durum")
        if durum not in TANI_DURUMLARI:
            raise ValueError(f"kategori_esleme: {ad} için durum {durum!r}; {TANI_DURUMLARI} olmalı")
        if durum == "degerlendirilemez":
            if karsilik is not None:
                raise ValueError(f"kategori_esleme: {ad} değerlendirilemez ise tufts_karsiligi null olmalı")
        else:
            k = kategoriler.get(karsilik)
            # İki bölüm birbiriyle tutarlı olmalı: aynı kategori, aynı tanı, aynı analiz türü
            if not k or k["dentex_tani"] != ad or k["analiz"] != durum:
                raise ValueError(f"kategori_esleme: {ad} <-> {karsilik!r} iki bölümde tutarsız")
        tanilar[ad] = {"tufts_karsiligi": karsilik, "durum": durum}
    for ad, k in kategoriler.items():
        if k["analiz"] != "disarida" and tanilar[k["dentex_tani"]]["tufts_karsiligi"] != ad:
            raise ValueError(f"kategori_esleme: {ad} -> {k['dentex_tani']} dentex_tanilari'nda yok")
    return Esleme(kategoriler, tanilar, int(veri.get("surum", 1)))


def esleme_oku(yol: Path | str = ESLEME_YAML) -> Esleme:
    import yaml
    yol = Path(yol)
    if not yol.is_file():
        raise FileNotFoundError(f"kategori eşleme dosyası yok: {yol}")
    return esleme_dogrula(yaml.safe_load(yol.read_text(encoding="utf-8")))
