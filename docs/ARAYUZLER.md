# Arayüz Sözleşmeleri (Input/Output Contracts)

> **Sahibi:** K6. Bu dosyadaki bir sözleşmeyi **değiştirmek** için: üreten kişi + tüketen kişi(ler) + K6 onayı gerekir.
> Değişiklik onaylanınca sözleşmenin `Sürüm` satırı artırılır ve `PROJECT_STATUS.md` → "Ortak teknik kararlar" bölümüne bir satır eklenir.
> Sözleşmeye **alan eklemek** (eski alanları bozmadan) üreten kişi tarafından yapılabilir; tüketenlere haber verilir.

Genel kurallar (bütün sözleşmeler için):

- **Koordinat:** Bütün kutu, maske ve haritalar **orijinal röntgen piksel koordinatında**dır. Kutular `[x1, y1, x2, y2]` (sol-üst, sağ-alt), tamsayı veya float piksel. YOLO'nun letterbox koordinatı hiçbir dosyada saklanmaz.
- **Diş numarası:** Her yerde FDI iki haneli tamsayı (11–48). YOLO sınıf numarası yalnızca YOLO etiket dosyalarında ve model çıktısının ham halinde görünür.
- **Tanı adları (sabit yazım):** `"çürük"`, `"derin çürük"`, `"periapikal lezyon"`, `"gömülü diş"`. Kodda `src/common/sabitler.py` içindeki `TANI_ADLARI` listesinden okunur, elle yazılmaz.
- **Kök klasör:** Drive yolu kodda sabit yazılmaz; `src/common/yollar.py` içindeki `drive_kok()` fonksiyonu `PROJE_DRIVE_KOK` ortam değişkenini okur (varsayılan: `/content/drive/MyDrive/dentex_proje`). Aşağıda `<KOK>` bu klasördür.
- **Gizlilik:** Tufts görüntüleri, maskeleri ve göz haritaları **hiçbir zaman** GitHub'a konmaz (lisans şartı).

---

## S0 — Ortak yardımcılar (`src/common/`) · Üreten: K6 · Tüketen: herkes · Sürüm 1

```python
# src/common/fdi.py
def fdi_to_sinif(fdi: int) -> int:        # 36 -> 21 ;  sınıf = (kadran-1)*8 + (dis-1)
def sinif_to_fdi(sinif: int) -> int:      # 21 -> 36
def kadran_dis_to_fdi(kadran: int, dis: int) -> int:   # (3, 6) -> 36
# Geçersiz girdide ValueError fırlatır (ör. fdi=19, sinif=32).

# src/common/sabitler.py
TANI_ADLARI = ["çürük", "derin çürük", "periapikal lezyon", "gömülü diş"]  # YOLO tanı sınıf sırası
SEED = 42
GORUNTU_BOYUTU = 1024

# src/common/yollar.py
def drive_kok() -> pathlib.Path
```

Teslim: 1. gün (1 Aralık) sonu. Birim testi: `tests/test_fdi.py` 32 numaranın gidiş-dönüşü.

> **Uyarı:** `TANI_ADLARI` sırası **bizim** YOLO sınıf sıramızdır. DENTEX JSON'undaki `category_id_3` numaralarının sırası farklı olabilir. K1 dönüşümde eşlemeyi **ada göre** yapar, numaraya göre değil.

---

## S1 — DENTEX YOLO veri setleri · Üreten: K1 · Tüketen: K2, K3 · Sürüm 2

Sürüm 2 (2026-12-18): kök klasör `<KOK>/data/yolo/` (Drive) yerine `/content/data/yolo/` (Colab diski). Veri her oturumda `notebooks/01_veri.ipynb` ile yeniden üretilir; klasör yapısı, dosya adları ve alanlar değişmedi.

| Set | Klasör | Sınıf sayısı | Bölme |
|---|---|---|---|
| Diş numarası | `/content/data/yolo/dis_numara/` | 32 (FDI → `fdi_to_sinif`) | `train` %90 / `val` %10, seed=42, görüntü düzeyinde |
| Tanı | `/content/data/yolo/tani/` | 4 (`TANI_ADLARI` sırası) | Resmi bölme: `train` 705 / `val` 50 / `test` 250 (çakışma kontrolünden sonra test sayısı azalabilir) |
| Pilot (⏭️ üretilmedi) | `/content/data/yolo/pilot_dis_numara/`, `/content/data/yolo/pilot_tani/` | aynı | ~50 eğitim + ~10 doğrulama görüntüsü |

Klasör içi yapı (Ultralytics standardı):

```
dis_numara/
├── images/{train,val}/<ad>.png
├── labels/{train,val}/<ad>.txt      # her satır: sinif xc yc w h   (0–1 arası, görüntü boyutuna bölünmüş)
└── dis_numara.yaml                  # path, train, val, names (0..31 -> "11".."48")
```

`tani.yaml` içinde `names: {0: çürük, 1: derin çürük, 2: periapikal lezyon, 3: gömülü diş}` ve ayrıca `test: images/test`.

Ek dosya: `/content/data/yolo/donusum_bilgisi.json` → `{"kaynak_json": "...", "alan_adlari": {...}, "tarih": "...", "goruntu_sayilari": {...}, "atlanan_kutular": n}`.

**Test seti kuralı:** `tani/images/test` klasörüne yalnızca K6 nihai koşuda (16 Aralık) erişir. K2/K3 eğitim ve ayar için sadece `train`/`val` kullanır.

---

## S2 — Sızıntı (çakışma) raporu · Üreten: K1 · Tüketen: K6, K2, K3 · Sürüm 1

`results/veri/cakisma_raporu.csv` — sütunlar:
`goruntu_a, set_a, goruntu_b, set_b, yontem (md5|phash), mesafe, karar (cikarildi|korundu)`

`results/veri/test_cikarilanlar.txt` — test setinden çıkarılan dosya adları (boşsa "yok" yazılır).

---

## S3 — Veri istatistikleri · Üreten: K1 · Tüketen: K3, K2, rapor · Sürüm 1

`results/veri/sinif_dagilimi.csv` — sütunlar: `set, bolme, sinif_turu (fdi|tani), sinif, kutu_sayisi, goruntu_sayisi`
`results/veri/goruntu_boyutlari.csv` — sütunlar: `set, goruntu, genislik, yukseklik`

---

## S4 — Diş bulucu tahmini · Üreten: K2 · Tüketen: K3, K6 · Sürüm 1

```python
# src/postprocess/numaralandirma.py
def son_islem(dis_tahminleri: list[dict]) -> list[dict]
# Girdi ve çıktı elemanı:
# {"fdi": 36, "guven": 0.91, "kutu": [x1, y1, x2, y2],
#  "ikinci_fdi": 35 | None,          # ikinci en olası numara (varsa)
#  "duzeltildi": False}              # son işlem bu kutunun numarasını değiştirdiyse True

# src/train/tahmin.py  (K2-D1; pipeline bunu çağırır, orijinal piksel koordinatı döner)
def dis_tahmin(goruntu_yolu: str, agirlik: str, conf: float, agnostic_nms: bool = True) -> list[dict]
# Dönen elemanlar yukarıdaki biçimle aynıdır (son_islem'in girdisi): ikinci_fdi=None, duzeltildi=False
```

Ağırlık: `<KOK>/weights/dis_bulucu_final.pt` (15 Aralık'ta dondurulur).
Çıkarım ayarı: `configs/esik_dis.yaml` → `{conf: <val'de seçilen>, iou: 0.7, agnostic_nms: true, imgsz: 1024}`.

---

## S5 — Tanı bulucu tahmini · Üreten: K3 · Tüketen: K3 (birleştirme), K6 · Sürüm 1

```python
{"tani": "derin çürük", "guven": 0.81, "kutu": [x1, y1, x2, y2]}   # tanı tahmini elemanı

# src/report/tani_tahmin.py  (K3-B5; pipeline bunu çağırır, orijinal piksel koordinatı döner)
def tani_tahmin(goruntu_yolu: str, agirlik: str, conf: float, imgsz: int = 1024) -> list[dict]
# Dönen elemanlar yukarıdaki sözlük biçimindedir; "tani" daima TANI_ADLARI'ndan biridir.

# src/postprocess/birlestirme.py  (K3-A1)
def birlestir(tani_listesi: list[dict], dis_listesi: list[dict], iou_esik: float = 0.3) -> list[dict]
# Dönen eleman S6'daki bulgu sözlüğüdür (dis, tani, guven, kutu, dis_kutusu, eslesme_iou, dusuk_guven).
```

Ağırlık: `<KOK>/weights/tani_bulucu_final.pt` (15 Aralık'ta dondurulur). Ayar: `configs/esik_tani.yaml` → `{conf_ap: 0.001, conf_rapor: <val'de seçilen>, iou_birlestirme: <val'de seçilen, başlangıç 0.3>, imgsz: 1024}`.

> **İki ayrı eşik vardır:** AP hesaplarken `conf_ap=0.001`, dental raporda `conf_rapor`. Karıştırmayın.

---

## S6 — Dental rapor JSON'u · Üreten: K3 · Tüketen: K4, K5, K6 · Sürüm 1

Her görüntü için `<cikti_klasoru>/<goruntu_adi>.json`. `<goruntu_adi>` görüntü dosyasının **uzantısız** adıdır (`12.JPG` → `12.json`, `val_0.png` → `val_0.json`); JSON içindeki `goruntu` alanı **uzantılı** dosya adıdır:

```json
{
  "goruntu": "test_0042.png",
  "genislik": 2900, "yukseklik": 1400,
  "model": {"dis": "dis_bulucu_final.pt", "tani": "tani_bulucu_final.pt", "conf_rapor": 0.3},
  "bulgular": [
    {"dis": 36, "tani": "derin çürük", "guven": 0.81, "kutu": [1420, 860, 1530, 1010],
     "dis_kutusu": [1400, 700, 1560, 1100], "eslesme_iou": 0.62, "dusuk_guven": false}
  ]
}
```

Proje belgesindeki şemaya (`goruntu`, `bulgular[dis, tani, guven, kutu]`) **ek alanlar**: `genislik`, `yukseklik`, `model`, `dis_kutusu`, `eslesme_iou`, `dusuk_guven`. Eski alanlar aynı anlamda korunur.
- `kutu` = tanı kutusu. `dis_kutusu` = eşleşen diş bulucu kutusu (K5'in göz oranı **diş kutusu** ile hesaplanır).
- `dusuk_guven: true` → IoU < eşik olduğu için en yakın merkezli diş seçildi.
- **Diş bulucu hiç diş bulamadıysa** `dis` ve `dis_kutusu` `null` olur, `eslesme_iou` `null`, `dusuk_guven: true`. Tüketenler (K4, K5) `None`'ı işlemek zorundadır; diş kutusu yoksa diş bazlı hesaba (göz oranı gibi) bu bulgu girmez, sayısı raporlanır.
- Görsel çıktı: aynı adla `.png`, kutular ve "36 · derin çürük · 0.81" etiketi çizili.

Doğrulayıcı: `src/report/sema.py` içinde `rapor_dogrula(sozluk) -> None` (hatalıysa `ValueError`). Tüketenler okurken bunu çağırır.
Yazıcı: `src/report/rapor.py` içinde `rapor_yaz(goruntu_adi, genislik, yukseklik, bulgular, model_bilgisi, cikti_klasoru, goruntu=None) -> str` (K3-A4; yazılan JSON yolunu döner, yazmadan önce `rapor_dogrula` çağırır).

---

## S7 — Uçtan uca akış · Üreten: K6 · Tüketen: K4, K3 (demo), K1 (baştan çalıştırma) · Sürüm 2

```python
# src/pipeline.py
def calistir(goruntu_yollari: list[str], cikti_klasoru: str,
             dis_agirlik: str, tani_agirlik: str,
             esik_dis: str = "configs/esik_dis.yaml",
             esik_tani: str = "configs/esik_tani.yaml",
             gorsel: bool = True,
             ap: bool = False,                          # tanı eşiği conf_ap (D-06)
             son_islemsiz_klasoru: str | None = None    # aynı çıkarımdan son_islem'siz ikinci rapor kümesi
             ) -> list[str]   # yazılan JSON yolları
```

Komut satırı: `python -m src.pipeline --girdi <klasor> --cikti <klasor> --dis <pt> --tani <pt>` (isteğe bağlı: `--ap`, `--son-islemsiz-cikti <klasor>`, `--haric <dosya>`)

`ap` ve `son_islemsiz_klasoru` isteğe bağlıdır; verilmezse davranış değişmez. `ap=True` iken `model.conf_rapor` alanına kullanılan eşik (`conf_ap`) yazılır.

İçeride sırası: diş bulucu → (K2) `son_islem` → tanı bulucu → (K3) `birlestir` → (K3) `rapor_yaz`. K6 bu fonksiyonların **içini değiştirmez**, yalnızca çağırır.

---

## S8 — Tufts yükleyici · Üreten: K4 · Tüketen: K5, K6, K1 (hata analizi) · Sürüm 1 (format K4-A'dan sonra kesinleşir)

```python
# src/tufts/yukle.py
def tufts_listele() -> list[str]                          # görüntü kimlikleri
def goruntu_yukle(kimlik: str) -> np.ndarray              # HxW uint8, gri
def goz_haritasi_yukle(kimlik: str) -> np.ndarray         # HxW float64, röntgen boyutunda, toplamı 1
def anormallik_maskeleri(kimlik: str) -> list[dict]       # [{"tufts_kategori": str, "dentex_tani": str|None, "maske": HxW bool}]
def dis_maskeleri(kimlik: str) -> list[dict]              # [{"fdi": int|None, "maske": HxW bool}]
def sesli_dusunme(kimlik: str) -> str | None
def fiksasyon_noktalari(kimlik: str) -> np.ndarray | None # Nx2 (x, y) varsa; yoksa None
```

> Göz haritası **K4 tarafından** röntgen boyutuna ölçeklenir ve toplamı 1 yapılır. K5 bunu tekrar yapmaz, sadece `assert` ile kontrol eder.
> `dentex_tani` alanı K4'ün kategori eşleme tablosundan (`configs/kategori_esleme.yaml`) gelir; eşleşmeyen kategoride `None`.

---

## S9 — Tufts eşleşme sonuçları · Üreten: K4 · Tüketen: K5, K1 · Sürüm 2

`results/tufts/eslesme.csv` (yalnızca sayılar ve kimlikler; görüntü yok → GitHub'a konabilir):
`goruntu, grup (dogru|yanlis_alarm|kacirilan|saglikli_rastgele), dentex_tani, dis_fdi, kutu_x1, kutu_y1, kutu_x2, kutu_y2, guven, kaynak (model|tufts_maske)`

- `kacirilan` satırlarında kutu = kaçırılan maskenin sınırlayıcı kutusu; diş kutusu varsa onun kutusu tercih edilir (K4 belgeler).
- `saglikli_rastgele`: bulgusu olmayan dişlerden, seed=42 ile görüntü başına en fazla 2 diş.
- `kaynak=model` ve `dis_fdi` boşsa o bulgunun diş kutusu yoktur (S6'da `dis: null`); `kutu_*` tanı kutusudur. K5 bu satırları diş bazlı göz oranına almaz, sayısını raporlar.
- İsteğe bağlı son sütun `en_cok_ortusen` (`True` / `False`; yalnız `dogru` satırlarında dolu, diğerlerinde boş): `True`, satırın kutusunun `duyarlilik_kati.csv`'deki katı kuralı değdiği aynı tanılı lezyonlardan en az biri için sağladığını gösterir (kutunun en çok örtüştüğü Tufts dişi = lezyonun en çok örtüştüğü Tufts dişi; lezyon hiçbir dişe değmiyorsa `True`). K5'in ana analizinde `dogru` grubuna yalnız `True` satırlar girer (`results/analiz/test_plani.md` V6). Sütunu K4 mevcut S6 raporlarından üretir; model yeniden çalıştırılmaz.

`results/tufts/duyarlilik.csv`: `dentex_tani, gercek_bulgu, yakalanan, duyarlilik`

---

## S10 — Model dikkat haritaları · Üreten: K1 (fonksiyon + katman seçimi), K2 (Tufts'ta toplu üretim) · Tüketen: K5, K1 (paneller) · Sürüm 2

```python
# src/dikkat/eigencam.py  (K1-J; K2'nin src/dikkat/tufts_haritalari.py bunu çağırır)
def eigencam_haritasi(model_yolu: str, goruntu: np.ndarray, katman: str) -> np.ndarray   # HxW float32, orijinal boyut, toplam 1
```

`<KOK>/outputs/dikkat_eigencam_tufts.zip` (K2-I üretir; tek arşiv) içinde `eigencam/<kimlik>.npy` ve `kayit.json`. Her `.npy` → HxW float32, **orijinal röntgen boyutunda**, negatif değer yok, toplamı 1.
`results/dikkat/katman_secimi.md` → seçilen katman adı, gerekçe, doğrulama görüntülerindeki örnekler. Katman bir kez seçilir, sonra değişmez.

---

## S11 — Deney kaydı · Üreten: herkes (kendi dosyası) · Birleştiren: K6 · Sürüm 1

Her kişi **yalnızca kendi** dosyasına satır ekler: `results/deneyler/K<n>.csv`
Sütunlar (proje belgesindekiler + kimlik): `deney_id, tarih, kim, ayar_dosyasi, imgsz, augmentasyonlar, seed, dogrulama_skoru, metrik_adi, agirlik_drive_yolu, notlar`
K6'nın `src/common/deney_kaydi.py` → `kaydet(...)` fonksiyonu satırı doğru dosyaya yazar; `birlestir()` hepsini `results/deneyler.csv` olarak toplar.

---

## S12 — Analiz sonuçları · Üreten: K5 · Tüketen: K6 (rapor), herkes · Sürüm 3

`results/analiz/goz_orani_gruplar.csv`: `grup, n, medyan, ortalama, ci95_alt, ci95_ust, harita`
`results/analiz/testler.csv`: `hipotez, test, istatistik, p_ham, p_holm, etki_buyuklugu, n1, n2, plan_sapmasi`
`results/analiz/harita_benzerlik.csv`: `goruntu, olcut (cc|sim|kl), model, ortalama_harita, merkez_harita, fark`

`harita` = `uzman` | `ortalama` (bir-dışarıda) | `merkez`: göz oranının hesaplandığı harita. Dört grup × üç harita tek dosyada 12 satırdır.

İsteğe bağlı son sütun `plan_sapmasi` (`testler.csv`): önceden kayıtlı test planından sapmanın açıklaması; boşsa sapma yok. İlk 8 sütun değişmedi, sütun adıyla okuyan tüketiciler etkilenmez. Satırlar yalnızca doğrulayıcı aile (H3, H4-CC, H4-SIM, H4-KL, H4-dis); Holm bu 5 teste uygulanır.
