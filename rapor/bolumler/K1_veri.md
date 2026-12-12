# Veri: DENTEX, Sızıntı Kontrolü, Ön İşleme ve Dikkat Haritaları

> Sahibi: K1 · Rapor bölümü (K1-H1) · Sürüm: 2026-12-12 (Taslak: Bölüm 2.7 Tufts hata panelleri `K1-F` sonrası eklenecektir).
> Bu bir araştırma prototipidir. Raporda klinik tanı iddiası yoktur; model hiçbir koşulda hekimin yerine geçmez.

## DENTEX Veri Seti ve Kapsam

Çalışmada **DENTEX** panoramik diş röntgeni veri seti kullanılmıştır (Hamamci ve ark., 2023). Eğitim ve değerlendirme için yalnızca ilgili alt kümeler indirilmiştir (`src/data/indir.py`, `results/veri/donusum_bilgisi.json`):

- **Diş bulucu seti (32 FDI numarası):** 634 görüntü, görüntü düzeyinde (`seed=42`) %90 / %10 oranıyla **571 eğitim** ve **63 doğrulama (val)** görüntüsüne bölünmüştür.
- **Tanı bulucu seti (4 sınıf: `çürük`, `derin çürük`, `periapikal lezyon`, `gömülü diş`):** Resmi bölme korunarak **705 eğitim**, **50 doğrulama (val)** ve **250 ham test** görüntüsü alınmıştır.
- **Kapsam dışı bırakılanlar:** Yalnızca kadran etiketi içeren 693 ve etiketsiz 1.571 görüntü kullanılmadığından indirilmemiştir. Doğrulama arşivindeki yinelenen `val_0-checkpoint.png` dosyası atlanmıştır. Test etiketlerinde DENTEX tanı listesinde karşılığı bulunmayan 557 kutu (`kanal`, `küretaj`, `çekim`, `kırık`, `sağlam`) değerlendirme dışı bırakılmıştır.

## YOLO Dönüşümü ve Anatomik Doğrulama

COCO biçimindeki piksel kutuları `src/data/donustur.py` (`coco_to_yolo`) ile normalize YOLO koordinatlarına çevrilmiş, tanı etiketleri sayısal ID yerine sınıf adına göre `TANI_ADLARI` sırasına eşlenmiştir.

- **Anatomik kontrol:** Eğitim ve doğrulama (val) setlerinden rastgele seçilen 20 görüntüde (`results/veri/gorsel_kontrol/*.png`) `1x/4x` kadranlarının görüntünün sol yarısında, `11/21` orta hatta komşu ve üst/alt çenenin doğru konumda olduğu gözle doğrulanmıştır (**0 ters etiket**).
- **Okuma doğrulaması:** `YOLO("yolov8n.pt").val(...)` taraması hem diş bulucu (`63` görüntü) hem tanı bulucu (`50` görüntü) doğrulama (val) setlerinde **0 bozuk dosya** ile tamamlanmıştır.

## İki Aşamalı Veri Sızıntısı Kontrolü

Eğitim görüntülerinin test setinde yer almasını önlemek için `src/data/sizinti.py` ile iki aşamalı sızıntı kontrolü yapılmıştır:

1. **MD5 (bayt düzeyinde aynılık):** 634 diş bulucu görüntüsü ve 705 tanı bulucu eğitim görüntüsü, 250 test görüntüsüyle karşılaştırılmıştır. Birebir aynı olan **86 görüntü** testten çıkarılmış ve **DENTEX test (164 görüntü)** olarak temizlenmiştir (`results/veri/test_cikarilanlar.txt`).
2. **Algısal hash (`imagehash.phash`, mesafe ≤ 5):** Yeniden kaydedilmiş kopyaları yakalamak için pHash taraması uygulanmıştır. Eşik altında kalan 2 çift (`test_239 ~ train_22`, `val_40 ~ train_352`) dolgu ve ortodontik tel farkları incelenerek farklı hastalara ait olduğu doğrulanmış ve korunmuştur (`results/veri/sizinti_notu.md`). Diş bulucu doğrulama (val) setiyle ortak 18 görüntü tanı bulucu tarafından görülmediği için korunmuştur.

## Sınıf Dengesizliği ve Görüntü Çözünürlükleri

İncelenen 1.553 görüntünün genişliği **1.976–3.139 piksel** aralığındadır (`results/veri/goruntu_boyutlari.csv`). Tanı bulucu eğitim setindeki (DENTEX train, 705 görüntü) sınıf dağılımı Tablo X'te özetlenmiştir.

| Sınıf | Eğitim kutu sayısı | Eğitim görüntü sayısı | Doğrulama (val) kutu sayısı |
|---|---|---|---|
| `çürük` | 2.189 | 619 | 101 |
| `gömülü diş` | 604 | 316 | 40 |
| `derin çürük` | 578 | 369 | 32 |
| `periapikal lezyon` | 158 | 127 | 9 |

Kaynak: `results/veri/sinif_dagilimi.csv`.

En sık (`çürük`, 2.189) ve en nadir (`periapikal lezyon`, 158) sınıflar arasındaki oran **13,9×** düzeyindedir.

## CLAHE Ön İşleme Deneyi

Panoramik röntgenlerde kontrast artırmanın (Zuiderveld, 1994) tanı başarımına etkisini ölçmek için `src/data/clahe.py` ve `configs/clahe.yaml` (`clipLimit = 2,0`, `tileGridSize = [8, 8]`) ile LAB parlaklık kanalına CLAHE uygulanmış ve görüntüler kayıpsız PNG olarak kaydedilmiştir (etiketler korunmuştur). Modeller aynı eğitim ayarlarıyla (`configs/tani_bulucu.yaml`, `imgsz=1024`, `seed=42`) **DENTEX val (50 görüntü)** üzerinde karşılaştırılmıştır (Tablo X).

| Yöntem | Deney ID | En iyi / Toplam dönem | AP50 (val) | AP (0,50:0,95) (val) | Kesinlik | Duyarlılık |
|---|---|---|---|---|---|---|
| Orijinal | `tani_v8s_1024` | 35 / 55 | 0,563 | 0,359 | 0,751 | 0,542 |
| CLAHE (`2,0`, `8×8`) | `tani_clahe_v8s_1024` | 44 / 64 | 0,571 | 0,368 | 0,740 | 0,539 |

Kaynak: `results/veri/clahe_karsilastirma.csv` (`results/deneyler/K3.csv` ve `results/deneyler/K1.csv`).

DENTEX val (50 görüntü) üzerinde `AP50` farkı `+0,008` (`+0,0077`) olup tek koşuda anlamlı fark göstermemiştir; bu nedenle ana akışta ham görüntülerle devam edilmiştir.

## EigenCAM Dikkat Haritası ve Katman Seçimi

Uzman göz haritası karşılaştırmasında (Aşama 2) modelin nereye odaklandığını görmek için EigenCAM (Muhammad & Yeasin, 2020) sarmalayıcısı (`src/dikkat/eigencam.py`) geliştirilmiş ve *letterbox* kenar kırpma testleri (`tests/test_dikkat.py`, `3/3`) doğrulanmıştır. `tani_bulucu_h1.pt` ile 10 DENTEX val görüntüsünde 4 aday katman kıyaslanmıştır (`results/dikkat/katman_secimi.md`, Şekil X: `results/dikkat/katman_karsilastirma.png`):

- `model.9`: %2,5 kutu içi dikkat (`0,43×` yoğunluk)
- **`model.15` (seçilen):** **%7,0** (`%7,04`) kutu içi dikkat (**`1,31×`** yoğunluk)
- `model.18`: %5,0 (`%4,96`, `0,88×`)
- `model.21`: %4,6 (`%4,63`, `0,77×`, odak alt kenara kaymış)

Kutu içi toplam dikkati en yüksek tutan **`model.15`** (FPN P3) katmanı sabitlenmiştir.

## Tufts Hata Analizi Panelleri

4'lü yan yana hata analizi paneli modülü (`src/hata_analizi/paneller.py`, `tests/test_veri_hata_panelleri.py`) hazırlanmıştır. `[K1-F2/F3 SONRASI DOLDURULACAK: K4-E ve K2-I çıktıları gelince yanlış alarm ve kaçırılan örneklerin Drive panel yolları ile sesli düşünme özetleri eklenecektir.]`

### Sınırlılıklar

- **Sınıf dengesizliği:** DENTEX tanı bulucu eğitim setinde `çürük` ile `periapikal lezyon` arasında 13,9× fark vardır; DENTEX val (50 görüntü) içinde yalnızca 9 periapikal lezyon kutusu bulunduğundan tek kutuluk değişimler doğrulama skorunu oynatır.
- **Sızıntı ve açık test uyuşmazlığı:** 86 sızıntılı görüntü çıkarıldıktan sonra DENTEX test (164 görüntü) kalmıştır; ayrıca test etiketlerinde `derin çürük` sınıfı yer almamaktadır.
- **CLAHE temel koşusu:** Karşılaştırılan temel `tani_v8s_1024` koşusu 30 Kasım ön çalışmasına ait olduğundan tek koşulu bu deneyden genelleyici sonuç çıkarılmamalıdır.
