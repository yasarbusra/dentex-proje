# Temiz Kurulum Testi (`K1-G1`)

> **Tarih:** 2026-12-18 · **Sahip:** K1 · **Kapsam:** Sıfır Colab oturumunda yalnızca `README.md` adımları izlenerek kurulum, testler, DENTEX indirme (`11 GB`), sızıntı kontrolü, YOLO dönüşümü, ağırlık MD5 doğrulaması ve gerçek DENTEX `val` görüntüleriyle `src.pipeline` uçtan uca testi.

## 1. Ortam ve Sürümler

- **Çalışma zamanı:** Google Colab (T4 GPU)
- **Python:** `3.13.18`
- **torch:** `2.14.1+cu130`
- **torchvision:** `0.29.1+cu130`
- **ultralytics:** `8.4.225`
- **`drive_kok()`:** `/content/drive/MyDrive/dentex_proje`

## 2. Çalıştırılan Adımlar ve Sonuçlar

| Adım | Beklenen | Gerçekleşen | Durum |
|---|---|---|---|
| `git clone` + `pip install -r requirements.txt` | Paketlerin hatasız kurulması | Kuruldu; Colab'da önceden yüklü `bigframes 2.55.0` için zararsız `pillow>=13.0.0` uyarısı çıktı (`pillow 11.3.0`) | ✅ |
| `python -m pytest tests -q` | Tüm testlerin geçmesi | `403 passed, 3 skipped in 18.40s` | ✅ |
| `indir(Path("/content/data"))` (`01_veri`) | DENTEX verisinin indirilmesi ve açılması | **3.0 dk**: `enum=634`, `disease=705`, `val=50`, `test=250` (kimlik doğrulamasız `HF_TOKEN` uyarısı verdi ama indirme sorunsuz bitti) | ✅ |
| `sizinti_raporu` + `donustur` | Depodaki `donusum_bilgisi.json` ile birebir uyum | `86` sızıntı çıkarıldı; `571 / 63` ve `705 / 50 / 164` (`atlanan_kutular=557`) → **`Birebir eslesti mi?: True`** | ✅ |
| Ağırlık MD5 kontrolü | `results/*/final_agirlik.md` ile birebir eşleşme | `dis_bulucu_final.pt`: `07afd2a8fa45b2f62498b928bf28fe09` (eşleşti); `tani_bulucu_final.pt`: `70977ef451af490419dd150ce74cc803` (eşleşti) | ✅ |
| `python -m src.pipeline` (2 gerçek DENTEX `val` görüntüsü) | Geçerli S6 JSON üretilmesi | `val_0.json` (`2872x1504`, 5 bulgu) ve `val_1.json` (`1976x976`, 7 bulgu) geçerli S6 anahtarlarıyla üretildi; toplam süre **7.0 dk** | ✅ |

## 3. Tespit Edilen Dokümantasyon Uyumsuzlukları (`README.md`)

Kural gereği `README.md` (sahibi: K6) bu dalda **değiştirilmedi**; aşağıdaki maddeler `docs/BULGULAR.md` içinde K6'ya bildirildi:

| # | Adım / Bölüm | Beklenen (Güncel durum) | Gerçekleşen (`README.md`'deki ifade) | Sahip | Durum |
|---|---|---|---|---|---|
| 1 | Not defterleri | `01–07` tüm defterler tabloda yer almalı | Tabloda yalnızca `01–03` var; altta *"Henüz depoda olmayanlar: `04_tufts`, `05_analiz`, `06_dikkat` ve `07_hata_analizi`"* yazıyor (dördü de `notebooks/` altında mevcut) | K6 | kapandı (2026-12-18, `README.md`, branch `k6/readme-slayt13`) |
| 2 | Veri nerede durur (`outputs/`) | S10 arşiv yolu `outputs/dikkat_eigencam_tufts.zip` ve K1-F çıktısı `outputs/hata_analizi/` yazılmalı | `outputs/dikkat/eigencam/` yazıyor | K6 | kapandı (2026-12-18, `README.md`, branch `k6/readme-slayt13`) |
| 3 | `weights/` ve Kurallar | Ağırlık dondurma (12 Ara) ve nihai test (15 Ara) tamamlandı | Hâlâ *"15 Aralık'ta dondurulur"* ve *"16 Aralık'taki nihai koşuda bir kez bakar"* yazıyor | K6 | kapandı (2026-12-18, `README.md`, branch `k6/readme-slayt13`) |
| 4 | Kurulum (yerel) | Güncel test sayısı (`403 passed, 3 skipped`) | `2026-12-03` kaydı (`247 geçti, 2 atlandı`) duruyor | K6 | kapandı (2026-12-18, `README.md`, branch `k6/readme-slayt13`) |

## 4. Koşu 2 (`K1-G2`)

> **Tarih:** 2026-12-19 · **Kapsam:** K6'nın README düzeltmelerinden sonra sıfır oturumda aynı akışın yeniden çalıştırılması; bu kez `notebooks/01_veri.ipynb` hücreleri de çalıştırıldı.

**Ortam:** T4 GPU, Python `3.13.18`, torch `2.14.1+cu130`, ultralytics `8.4.225`, depo `3faa090` (`main`).

| Adım | Beklenen | Gerçekleşen | Durum |
|---|---|---|---|
| `git clone` + `pip install -r requirements.txt` | Hatasız kurulum | Kuruldu; yine zararsız `bigframes` / `pillow>=13` uyarısı | ✅ |
| `python -m pytest -q` | Testlerin geçmesi | `407 passed, 3 skipped in 27.46s` | ✅ |
| `01_veri.ipynb` hücreleri | Sayılar depodakiyle aynı | `571 / 63`, `705 / 50 / 164`, sızıntı `86`, atlanan kutu `557`, tanı sınıfları `2189 / 578 / 158 / 604` (`13,9×`); defterin 7 testi geçti; toplam **8,1 dk** | ✅ |
| Ağırlık MD5 | `final_agirlik.md` ile aynı | `dis_bulucu_final.pt` `07afd2a8…`, `tani_bulucu_final.pt` `70977ef4…` eşleşti | ✅ |
| `python -m src.pipeline` (3 DENTEX `val`) | Geçerli S6 JSON | `val_0` (`2872x1504`, 5 bulgu), `val_1` (`1976x976`, 7), `val_10` (`2874x1316`, 10); rapor boyutları görüntülerle aynı | ✅ |

**Gözlemler (engelleyici değil):**
- README'nin koşu 1'de bildirilen dört maddesi düzeltilmiş; yeni belge sorunu çıkmadı.
- Hugging Face "unauthenticated requests" uyarısı sürüyor; indirme sorunsuz bitti.
- `01_veri` defteri depoda izlenen `results/veri/` dosyalarını yeniden yazıyor: `donusum_bilgisi.json` (yalnızca `tarih`), üç CSV (satır sonu dışında fark yok, değerler aynı) ve 20 JPG (yeniden çizim). Bunlar commit'lenmedi, `git checkout` ile geri alındı.

**Sonuç:** Koşu 2 engelleyici sorun olmadan geçti; `K1-G2` kapandı.
