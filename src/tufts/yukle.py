"""Tufts Dental Database yükleyicisi (K4-B, sözleşme S8).

Tufts dosyalarını yalnız bu modül okur; K5, K6, K1 ve K2 buradaki fonksiyonları çağırır.
Veri yapısı ve kararların gerekçesi: docs/TUFTS_VERI_YAPISI.md (§ numaraları aşağıda).

Veri yeri: ortam değişkeni TUFTS_KOK, yoksa drive_kok()/data/raw/Tufts. Bu klasörde alt kümeler
ya açılmış klasör (Radiographs/, Expert/, Student/, Segmentation/) ya da zip (Radiographs.zip, ...)
olarak durabilir; zip'ler açılmadan okunur.

S8 fonksiyonları (imzalar sabit; `kim` isteğe bağlı ek argümandır, varsayılan uzman):
    tufts_listele() -> list[str]
    goruntu_yukle(kimlik) -> HxW uint8 (gri)
    goz_haritasi_yukle(kimlik, kim="uzman") -> HxW float64, röntgen boyutunda, toplamı 1
    anormallik_maskeleri(kimlik, kim="uzman", kesif=False) -> [{"tufts_kategori", "dentex_tani", "maske"}]
    dis_maskeleri(kimlik) -> [{"fdi": int | None, "maske": HxW bool}]
    sesli_dusunme(kimlik, kim="uzman") -> str | None
    fiksasyon_noktalari(kimlik) -> None   (veride bakış noktası yok, §3)
Ek (S8 dışı, yalnız ekleme): dis_kutulari(kimlik), atlama_raporu().

Kararlar:
- Diş kutuları teeth_bbox.json'dan ALINMAZ (117 kutu bozuk, §5). Her dişin maskesi
  teeth_polygon.json'daki poligonlardan çizilir, kutu bu maskeden [x1, y1, x2, y2] olarak hesaplanır
  (orijinal röntgen pikseli; x2, y2 dahil değil -> h[y1:y2, x1:x2] dişi tam kapsar).
- Anormallik maskeleri maske görüntülerinden değil JSON poligonlarından üretilir (görüntü 449, §10.5).
- Poligonu olmayan, çizilemeyen ya da çok küçük kalan dişler atlanır; sayıları atlama_raporu()'nda.
- Adı yalnız rakamdan oluşmayan görüntü dosyaları kimlik sayılmaz. İçerik özeti (MD5) bir kimlikli
  dosyayla aynıysa "kopya", değilse "tanınmayan" olarak atlanır. Dosya adı hiçbir yere yazılmaz.
- Göz haritası birikimli bakış yoğunluğu varsayımıyla kullanılır (§10.2); yalnız normalize edilir.
  Tamamen boş harita (gerçek veride 2 öğrenci haritası) BosGozHaritasi hatası verir; çağıran atlar.
- dentex_tani configs/kategori_esleme.yaml'dan gelir (src/tufts/esleme.py, K4-C). Varsayılan çıktı ANA
  analiz içindir: yalnız Periapical -> "periapikal lezyon"; Pericoronal (keşif) ve eşleşmeyen kategoriler
  None. kesif=True verilirse Pericoronal -> "gömülü diş" olur ve her kayda "analiz" alanı
  ("ana" | "kesif" | "disarida") eklenir; bu çıktı yalnız ayrı keşif analizinde kullanılır.

Rapor (yalnız sayılar yazar):
    python -m src.tufts.yukle --rapor [--kok <Tufts klasörü>]
"""
import argparse
import collections
import hashlib
import io
import json
import os
import zipfile
from pathlib import Path

import numpy as np

from src.common.yollar import drive_kok
from src.tufts.esleme import Esleme, esleme_oku
from src.tufts.numara import evrensel_to_fdi

ALT_KUMELER = ("Radiographs", "Expert", "Student", "Segmentation")
KIMLER = {"uzman": "Expert", "ogrenci": "Student"}
GORUNTU_UZANTILARI = (".jpg", ".jpeg", ".png")
# Bozuk diş eşikleri (§5: normal diş kutusu ortanca 149 x 56 piksel)
MIN_DIS_YUKSEKLIK = 30
MIN_DIS_GENISLIK = 15
MIN_DIS_ALANI = 1000
# Rapordaki kopya taraması için görüntü klasörleri
GORUNTU_KLASORLERI = ("Radiographs", "Expert/gaze_map/gray", "Expert/gaze_map/quantized", "Expert/mask",
                      "Student/gaze_map/gray", "Student/gaze_map/quantized", "Student/mask",
                      "Segmentation/teeth_mask", "Segmentation/maxillomandibular")


class BosGozHaritasi(ValueError):
    """Göz haritasında hiç bakış yok (bütün pikseller 0); toplamı 1 yapılamaz.
    Gerçek veride 2 öğrenci haritası böyle (ikisi de normal görüntü); uzman haritalarında yok.
    Çağıran yakalayıp o görüntüyü atlamalı ve sayısını raporlamalı."""


def tufts_kok() -> Path:
    return Path(os.environ.get("TUFTS_KOK", drive_kok() / "data" / "raw" / "Tufts"))


# --------------------------------------------------------------------------- yardımcı (saf) fonksiyonlar

def poligon_maskesi(poligonlar, boyut) -> np.ndarray:
    """poligonlar: [[[x, y], ...], ...] (Tufts sırası x, y). boyut: (genişlik, yükseklik).
    3'ten az noktalı parçalar yok sayılır. Dönüş: HxW bool."""
    from PIL import Image, ImageDraw
    W, H = boyut
    im = Image.new("L", (W, H), 0)
    ciz = ImageDraw.Draw(im)
    for pg in poligonlar or []:
        if isinstance(pg, list) and len(pg) >= 3:
            ciz.polygon([(float(p[0]), float(p[1])) for p in pg], fill=1)
    return np.asarray(im, dtype=bool)


def maske_kutusu(maske: np.ndarray):
    """Maskenin sınırlayıcı kutusu [x1, y1, x2, y2] (x2, y2 dahil değil). Boş maske -> None."""
    ys, xs = np.nonzero(maske)
    if xs.size == 0:
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]


def poligon_kutusu(poligonlar, boyut):
    """Poligonlardan doğrudan kutu [x1, y1, x2, y2]; çizilebilir parça yoksa None."""
    return maske_kutusu(poligon_maskesi(poligonlar, boyut))


def harita_normalize(harita: np.ndarray, boyut) -> np.ndarray:
    """Göz haritasını röntgen boyutuna (genişlik, yükseklik) doğrusal aradeğerlemeyle getirir,
    negatifleri sıfırlar, toplamı 1 yapar. Dönüş: HxW float64."""
    from PIL import Image
    W, H = boyut
    h = np.asarray(harita, dtype=np.float64)
    if h.ndim == 3:
        h = h[..., 0]
    if h.shape != (H, W):
        h = np.asarray(Image.fromarray(h.astype(np.float32), mode="F").resize((W, H), Image.BILINEAR),
                       dtype=np.float64)
    h = np.clip(h, 0, None)
    toplam = h.sum()
    if toplam <= 0:
        raise BosGozHaritasi("göz haritası boş (toplam 0)")
    return h / toplam


def _kimlik(dosya_adi: str) -> str:
    return os.path.splitext(os.path.basename(dosya_adi))[0]


# --------------------------------------------------------------------------- dosya kaynakları

class _KlasorKaynak:
    """Açılmış klasör: yollar kök klasöre göreli ('Expert/gaze_map/gray/1.JPG')."""

    def __init__(self, kok: Path):
        self.kok = Path(kok)

    def dosyalar(self, klasor: str) -> list[str]:
        d = self.kok / klasor
        if not d.is_dir():
            return []
        return sorted(p.relative_to(self.kok).as_posix() for p in d.iterdir() if p.is_file())

    def boyut(self, yol: str) -> int:
        return (self.kok / yol).stat().st_size

    def oku(self, yol: str) -> bytes:
        return (self.kok / yol).read_bytes()


class _ZipKaynak:
    """Açılmamış alt küme zip'i (içindeki yollar 'Expert/...' ile başlar)."""

    def __init__(self, zf: zipfile.ZipFile):
        self.zf = zf
        self._bilgi = {i.filename: i for i in zf.infolist() if not i.is_dir()}

    def dosyalar(self, klasor: str) -> list[str]:
        onek = klasor.rstrip("/") + "/"
        return sorted(a for a in self._bilgi if a.startswith(onek) and "/" not in a[len(onek):])

    def boyut(self, yol: str) -> int:
        return self._bilgi[yol].file_size

    def oku(self, yol: str) -> bytes:
        return self.zf.read(yol)


# --------------------------------------------------------------------------- yükleyici

class TuftsVeri:
    """Tufts verisine tek giriş noktası. Büyük JSON'lar ilk kullanımda bir kez okunur."""

    def __init__(self, kok=None, kaynaklar: dict | None = None, min_yukseklik: int = MIN_DIS_YUKSEKLIK,
                 min_genislik: int = MIN_DIS_GENISLIK, min_alan: int = MIN_DIS_ALANI, esleme: Esleme | None = None):
        self.kok = Path(kok) if kok is not None else tufts_kok()
        self._kaynaklar = dict(kaynaklar or {})
        self.min_yukseklik, self.min_genislik, self.min_alan = min_yukseklik, min_genislik, min_alan
        self._esleme = esleme
        self._liste: dict[str, dict[str, str]] = {}
        self._etiket: dict[str, dict] = {}
        self._dis_poligon: dict[str, list] | None = None
        self._boyutlar: dict[str, tuple[int, int]] = {}
        self._dis_atlanan: dict[str, collections.Counter] = {}
        self._anormallik_atlanan: dict[tuple[str, str], collections.Counter] = {}
        self._dosya_atlanan = collections.Counter()

    # -- dosya erişimi
    def _kaynak(self, alt: str):
        if alt not in self._kaynaklar:
            if (self.kok / alt).is_dir():
                self._kaynaklar[alt] = _KlasorKaynak(self.kok)
            elif (self.kok / f"{alt}.zip").is_file():
                self._kaynaklar[alt] = _ZipKaynak(zipfile.ZipFile(self.kok / f"{alt}.zip"))
            else:
                raise FileNotFoundError(f"Tufts alt kümesi bulunamadı: {alt} (kök: {self.kok})")
        return self._kaynaklar[alt]

    def _oku(self, yol: str) -> bytes:
        return self._kaynak(yol.split("/", 1)[0]).oku(yol)

    def _goruntu(self, yol: str):
        from PIL import Image
        return Image.open(io.BytesIO(self._oku(yol)))

    def kimlikli_dosyalar(self, klasor: str) -> dict[str, str]:
        """{kimlik: yol}. Adı yalnız rakam olmayan dosyalar içerik özetiyle tanınıp atlanır."""
        if klasor in self._liste:
            return self._liste[klasor]
        kaynak = self._kaynak(klasor.split("/", 1)[0])
        kimlikli, diger = {}, []
        for yol in kaynak.dosyalar(klasor):
            if os.path.splitext(yol)[1].lower() not in GORUNTU_UZANTILARI:
                continue
            ad = _kimlik(yol)
            (kimlikli.__setitem__(ad, yol) if ad.isdigit() else diger.append(yol))
        if diger:
            boyuta_gore = collections.defaultdict(list)
            for yol in kimlikli.values():
                boyuta_gore[kaynak.boyut(yol)].append(yol)
            for yol in diger:
                ozet = hashlib.md5(kaynak.oku(yol)).hexdigest()
                kopya = any(hashlib.md5(kaynak.oku(aday)).hexdigest() == ozet
                            for aday in boyuta_gore.get(kaynak.boyut(yol), []))
                self._dosya_atlanan["kopya dosya (içerik özeti aynı)" if kopya else "tanınmayan dosya adı"] += 1
        self._liste[klasor] = kimlikli
        return kimlikli

    def _etiketler(self, kim: str) -> dict:
        alt = KIMLER[kim]
        if alt not in self._etiket:
            kayitlar = json.loads(self._oku(f"{alt}/{alt.lower()}.json"))
            self._etiket[alt] = {_kimlik(k["External ID"]): k for k in kayitlar}
        return self._etiket[alt]

    def _dis_poligonlari(self) -> dict:
        if self._dis_poligon is None:
            kayitlar = json.loads(self._oku("Segmentation/teeth_polygon.json"))
            # Bellek için yalnız numara ve poligon tutulur
            self._dis_poligon = {_kimlik(k["External ID"]): [(o.get("title"), o.get("polygons"))
                                                            for o in k["Label"]["objects"]]
                                 for k in kayitlar}
        return self._dis_poligon

    @property
    def esleme(self) -> Esleme:
        """configs/kategori_esleme.yaml (ilk kullanımda okunur ve doğrulanır)."""
        if self._esleme is None:
            self._esleme = esleme_oku()
        return self._esleme

    def boyut(self, kimlik: str) -> tuple[int, int]:
        """Röntgenin (genişlik, yükseklik) değeri; yalnız başlık okunur."""
        if kimlik not in self._boyutlar:
            self._boyutlar[kimlik] = self._goruntu(self.kimlikli_dosyalar("Radiographs")[kimlik]).size
        return self._boyutlar[kimlik]

    # -- S8
    def tufts_listele(self) -> list[str]:
        return sorted(self.kimlikli_dosyalar("Radiographs"), key=int)

    def goruntu_yukle(self, kimlik: str) -> np.ndarray:
        return np.asarray(self._goruntu(self.kimlikli_dosyalar("Radiographs")[kimlik]).convert("L"),
                          dtype=np.uint8)

    def goruntu_dosya_adi(self, kimlik: str) -> str:
        """S8 dışı ek (K4-E1): röntgenin kaynaktaki dosya adı, ör. '12.JPG'."""
        return os.path.basename(self.kimlikli_dosyalar("Radiographs")[kimlik])

    def ham_bayt(self, kimlik: str) -> bytes:
        """S8 dışı ek (K4-E1): röntgen dosyasının değiştirilmemiş baytları (klasör ya da zip).
        Akışa geçici dosya verirken kullanılır; yeniden kodlama yapılmaz, model orijinal JPEG'i görür."""
        return self._oku(self.kimlikli_dosyalar("Radiographs")[kimlik])

    def goz_haritasi_yukle(self, kimlik: str, kim: str = "uzman") -> np.ndarray:
        yol = self.kimlikli_dosyalar(f"{KIMLER[kim]}/gaze_map/gray")[kimlik]
        return harita_normalize(np.asarray(self._goruntu(yol).convert("L")), self.boyut(kimlik))

    def fiksasyon_noktalari(self, kimlik: str):
        return None  # Tufts'ta bakış noktası listesi yok (§3)

    def sesli_dusunme(self, kimlik: str, kim: str = "uzman") -> str | None:
        metin = (self._etiketler(kim).get(kimlik) or {}).get("Description")
        return metin.strip() if isinstance(metin, str) and metin.strip() else None

    def anormallik_maskeleri(self, kimlik: str, kim: str = "uzman", kesif: bool = False) -> list[dict]:
        """S8. Varsayılan (kesif=False) ana analiz çıktısıdır: dentex_tani yalnız 'ana' kategorilerde dolu.
        kesif=True: keşif kategorileri de tanı alır ve her kayda 'analiz' alanı eklenir."""
        kayit = self._etiketler(kim).get(kimlik)
        sayac = collections.Counter()
        cikti = []
        for nesne in (kayit or {}).get("Label", {}).get("objects", []):
            kategori = nesne.get("title")
            if kategori in (None, "None"):
                continue
            poligonlar = nesne.get("polygons")
            if not isinstance(poligonlar, list):
                sayac["anormallik: poligon yok"] += 1
                continue
            maske = poligon_maskesi(poligonlar, self.boyut(kimlik))
            if not maske.any():
                sayac["anormallik: poligon çizilemedi"] += 1
                continue
            if not self.esleme.bilinen(kategori):
                sayac["anormallik: eşlemede olmayan kategori"] += 1
            kayit_ = {"tufts_kategori": kategori, "dentex_tani": self.esleme.dentex_tani(kategori, kesif),
                      "maske": maske}
            if kesif:
                kayit_["analiz"] = self.esleme.analiz(kategori)
            cikti.append(kayit_)
        self._anormallik_atlanan[(kim, kimlik)] = sayac
        return cikti

    def _disler(self, kimlik: str) -> list[dict]:
        sayac = collections.Counter()
        cikti = []
        for etiket, poligonlar in self._dis_poligonlari().get(kimlik, []):
            try:
                fdi = evrensel_to_fdi(etiket)
            except ValueError:
                sayac["diş: geçersiz numara"] += 1
                continue
            if not isinstance(poligonlar, list):
                sayac["diş: poligon yok"] += 1
                continue
            maske = poligon_maskesi(poligonlar, self.boyut(kimlik))
            kutu = maske_kutusu(maske)
            if kutu is None:
                sayac["diş: poligon çizilemedi"] += 1
                continue
            if (kutu[3] - kutu[1] < self.min_yukseklik or kutu[2] - kutu[0] < self.min_genislik
                    or maske.sum() < self.min_alan):
                sayac["diş: çok küçük"] += 1
                continue
            cikti.append({"evrensel": str(etiket), "fdi": fdi, "maske": maske, "kutu": kutu})
        self._dis_atlanan[kimlik] = sayac
        return cikti

    def dis_maskeleri(self, kimlik: str) -> list[dict]:
        return [{"fdi": d["fdi"], "maske": d["maske"]} for d in self._disler(kimlik)]

    def dis_kutulari(self, kimlik: str) -> list[dict]:
        """S8 dışı ek: [{"evrensel": str, "fdi": int | None, "kutu": [x1, y1, x2, y2]}]"""
        return [{"evrensel": d["evrensel"], "fdi": d["fdi"], "kutu": d["kutu"]} for d in self._disler(kimlik)]

    def atlama_raporu(self) -> collections.Counter:
        """Şimdiye kadar işlenen görüntülerde atlanan diş, anormallik ve dosya sayıları."""
        toplam = collections.Counter(self._dosya_atlanan)
        for s in list(self._dis_atlanan.values()) + list(self._anormallik_atlanan.values()):
            toplam.update(s)
        return toplam


# --------------------------------------------------------------------------- S8 modül fonksiyonları

_VARSAYILAN: TuftsVeri | None = None


def ayarla(kok=None, **ayar) -> TuftsVeri:
    """Varsayılan yükleyiciyi (yeniden) kurar. kok verilmezse TUFTS_KOK / drive_kok() kullanılır."""
    global _VARSAYILAN
    _VARSAYILAN = TuftsVeri(kok, **ayar)
    return _VARSAYILAN


def _v() -> TuftsVeri:
    return _VARSAYILAN or ayarla()


def tufts_listele() -> list[str]:
    return _v().tufts_listele()


def goruntu_yukle(kimlik: str) -> np.ndarray:
    return _v().goruntu_yukle(kimlik)


def ham_bayt(kimlik: str) -> bytes:
    return _v().ham_bayt(kimlik)


def goz_haritasi_yukle(kimlik: str, kim: str = "uzman") -> np.ndarray:
    return _v().goz_haritasi_yukle(kimlik, kim)


def anormallik_maskeleri(kimlik: str, kim: str = "uzman", kesif: bool = False) -> list[dict]:
    return _v().anormallik_maskeleri(kimlik, kim, kesif)


def dis_maskeleri(kimlik: str) -> list[dict]:
    return _v().dis_maskeleri(kimlik)


def dis_kutulari(kimlik: str) -> list[dict]:
    return _v().dis_kutulari(kimlik)


def sesli_dusunme(kimlik: str, kim: str = "uzman") -> str | None:
    return _v().sesli_dusunme(kimlik, kim)


def fiksasyon_noktalari(kimlik: str):
    return None


def atlama_raporu() -> collections.Counter:
    return _v().atlama_raporu()


# --------------------------------------------------------------------------- rapor

def rapor(veri: TuftsVeri, n: int | None = None) -> dict:
    """Bütün (ya da ilk n) görüntüyü işler; yalnız sayılar döndürür."""
    for klasor in GORUNTU_KLASORLERI:
        try:
            veri.kimlikli_dosyalar(klasor)
        except FileNotFoundError:
            pass
    kimlikler = veri.tufts_listele()[:n]
    dis, sut, hata = 0, 0, collections.Counter()
    for k in kimlikler:
        for d in veri.dis_kutulari(k):
            dis += 1
            sut += d["fdi"] is None
        for kim in KIMLER:
            veri.anormallik_maskeleri(k, kim)
            try:
                h = veri.goz_haritasi_yukle(k, kim)
            except BosGozHaritasi:
                hata[f"{kim} göz haritası boş (atlanmalı)"] += 1
                continue
            if abs(h.sum() - 1) > 1e-6 or h.shape != veri.boyut(k)[::-1]:
                hata[f"{kim} göz haritası toplam/boyut hatası"] += 1
    return {"goruntu": len(kimlikler), "dis": dis, "sut_disi_fdi_none": sut,
            "atlanan": dict(veri.atlama_raporu()), "hata": dict(hata)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Tufts yükleyici raporu (yalnız sayılar)")
    ap.add_argument("--rapor", action="store_true")
    ap.add_argument("--kok", type=Path)
    ap.add_argument("--n", type=int)
    a = ap.parse_args()
    if a.rapor:
        print(json.dumps(rapor(TuftsVeri(a.kok), a.n), ensure_ascii=False, indent=2))
