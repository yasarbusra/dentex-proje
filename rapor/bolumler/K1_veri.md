# Veri: DENTEX, Sızıntı Kontrolü, Ön İşleme ve Dikkat Haritaları

> Sahibi: K1 · Rapor bölümü (K1-H1) · Sürüm: 2026-12-17
> Bu bir araştırma prototipidir. Raporda klinik tanı iddiası yoktur; model hiçbir koşulda hekimin yerine geçmez.

## DENTEX Veri Seti ve Kapsam

Çalışmada **DENTEX** panoramik diş röntgeni veri seti kullanılmıştır (Hamamci ve ark., 2023a, 2023b). Eğitim ve değerlendirme için yalnızca ilgili alt kümeler indirilmiştir (`src/data/indir.py`, `results/veri/donusum_bilgisi.json`):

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

İncelenen 1.553 görüntünün genişliği **1.976–3.139 piksel** aralığındadır (`results/veri/goruntu_boyutlari.csv`). Tanı bulucu eğitim setindeki (DENTEX train, 705 görüntü) sınıf dağılımı aşağıdaki tabloda özetlenmiştir.

| Sınıf | Eğitim kutu sayısı | Eğitim görüntü sayısı | Doğrulama (val) kutu sayısı |
|---|---|---|---|
| `çürük` | 2.189 | 619 | 101 |
| `gömülü diş` | 604 | 316 | 40 |
| `derin çürük` | 578 | 369 | 32 |
| `periapikal lezyon` | 158 | 127 | 9 |

Kaynak: `results/veri/sinif_dagilimi.csv`.

En sık (`çürük`, 2.189) ve en nadir (`periapikal lezyon`, 158) sınıflar arasındaki oran **13,9×** düzeyindedir.

## CLAHE Ön İşleme Deneyi

Panoramik röntgenlerde kontrast artırmanın (Zuiderveld, 1994) tanı başarımına etkisini ölçmek için `src/data/clahe.py` ve `configs/clahe.yaml` (`clipLimit = 2,0`, `tileGridSize = [8, 8]`) ile LAB parlaklık kanalına CLAHE uygulanmış ve görüntüler kayıpsız PNG olarak kaydedilmiştir (etiketler korunmuştur). Modeller aynı eğitim ayarlarıyla (`configs/tani_bulucu.yaml`, `imgsz=1024`, `seed=42`) **DENTEX val (50 görüntü)** üzerinde karşılaştırılmıştır.

| Yöntem | Deney ID | En iyi / Toplam dönem | AP50 (val) | AP (0,50:0,95) (val) | Kesinlik | Duyarlılık |
|---|---|---|---|---|---|---|
| Orijinal | `tani_v8s_1024` | 35 / 55 | 0,563 | 0,359 | 0,751 | 0,542 |
| CLAHE (`2,0`, `8×8`) | `tani_clahe_v8s_1024` | 44 / 64 | 0,571 | 0,368 | 0,740 | 0,539 |

Kaynak: `results/veri/clahe_karsilastirma.csv` (`results/deneyler/K3.csv` ve `results/deneyler/K1.csv`).

DENTEX val (50 görüntü) üzerinde `AP50` farkı `+0,008` (`+0,0077`) olup tek koşuda anlamlı fark göstermemiştir; bu nedenle ana akışta ham görüntülerle devam edilmiştir.

## EigenCAM Dikkat Haritası ve Katman Seçimi

Uzman göz haritası karşılaştırmasında (Aşama 2) modelin nereye odaklandığını görmek için EigenCAM (Muhammad & Yeasin, 2020) sarmalayıcısı (`src/dikkat/eigencam.py`) geliştirilmiş ve *letterbox* kenar kırpma testleri (`tests/test_dikkat.py`, `3/3`) doğrulanmıştır. `tani_bulucu_h1.pt` ile 10 DENTEX val görüntüsünde 4 aday katman kıyaslanmıştır (`results/dikkat/katman_secimi.md`, `results/dikkat/katman_karsilastirma.png`; görsel DENTEX val_15 röntgenini içerir, Hamamci ve ark., 2023, CC BY-NC-SA 4.0):

- `model.9`: %2,5 kutu içi dikkat (`0,43×` yoğunluk)
- **`model.15` (seçilen):** **%7,0** (`%7,04`) kutu içi dikkat (**`1,31×`** yoğunluk)
- `model.18`: %5,0 (`%4,96`, `0,88×`)
- `model.21`: %4,6 (`%4,63`, `0,77×`, odak alt kenara kaymış)

Kutu içi toplam dikkati en yüksek tutan **`model.15`** (FPN P3) katmanı sabitlenmiştir. Tufts dış test haritalarında (`<KOK>/outputs/dikkat_eigencam_tufts.zip`) gözlenen kenar şeridi üzerine yapılan ek incelemelerde, kare (`1024×1024`) yerine dikdörtgen *letterbox* kullanımının kenar yoğunluğunu düşürmediği (3 örnekte medyan `2,31 → 2,27`), röntgen kenar parlaklığını iç ortalamaya eşitlemenin de şeridi gidermediği (6 örnekte `Spearman r = 0,09`, yalnızca `2/6` düşüş, medyan `1,76 → 1,49`) görülmüştür. Gerçek K2-I haritalarının ilk 100'ünde kenar/alan payının `0,50–2,95` arasında dağılması (`56/100` > `1,5`; `17/100` < `0,8`; medyan `1,64`), bu davranışın sınıf hedeflemeyen EigenCAM ilk ana bileşenindeki işaret belirsizliği ve `model.15` sınır etkisiyle ilişkili olduğunu göstermektedir.

## Tufts Hata Analizi Panelleri

Tufts Dental Database (Panetta ve ark., 2022; 1.000 röntgen) üzerinde dondurulmuş modelin hata örüntülerini incelemek için `src/hata_analizi/paneller.py` ve `notebooks/07_hata_analizi.ipynb` ile 4'lü yan yana hata analizi panelleri (1. orijinal röntgen · 2. model tahmini · 3. EigenCAM dikkat · 4. uzman göz haritası) üretilmiştir. `results/tufts/eslesme.csv` (2.228 satır; `yanlis_alarm`: 62, `kacirilan`: 166 görüntü (en az bir kaçırılan satırı olan görüntü); toplam `46/217` periapikal lezyon yakalanmıştır) ve `results/tufts/numara_dogrulugu.csv` (`model_fdi` bulunanlarda yanlış numara içeren 628 görüntü) havuzlarından `seed=42` ile her kategoriden 6'şar olmak üzere toplam **18 örnek** seçilmiştir (`results/hata_analizi/secilen_ornekler.csv`). Tufts lisansı gereği 18 panel ve uzman sesli düşünme özet tablosu yalnızca Drive'da (`<KOK>/outputs/hata_analizi/{yanlis_alarm,kacirilan,yanlis_numara}/<kimlik>.png` ve `ozet_tablo.csv`) tutulmakta, depoya görsel veya ham uzman metni eklenmemektedir.

İncelenen örneklerdeki başlıca örüntüler şunlardır:

- **Yanlış alarmlar (incelenen 6 örnek: `698, 129, 53, 774, 281, 274`):** İncelenen 6 örneğin tamamı `periapikal lezyon` sınıfındadır; 5/6'sı `0,35` rapor eşiğinin belirgin biçimde üzerinde (`0,476–0,648` güven; ör. `774` FDI 31'de `0,648`, `129` FDI 25'te `0,577`), yalnızca 1/6'sı (`281`, FDI 28'de `0,390`) eşiğe yakın üretilmiştir.
- **Kaçırılan bulgular (incelenen 6 örnek: `383, 243, 189, 880, 163, 952`):** İncelenen 6 örneğin tamamı `periapikal lezyon` olup 2/6'sında (`383`, `243`) model görüntüde hiç bulgu üretmemiştir; 4/6'sında (`189, 880, 163, 952`) ise başka dişlerde bulgu üretmesine karşın hedef dişi yakalayamamıştır. İncelenen 6 örneğin 3'ünde (`383`, `163`, `952`) uzman sesli düşünme özetinde aynı diş/bölge periapikal/radyolusensi olarak belirtilmiştir.
- **Yanlış numaralandırma (incelenen 6 örnek: `718, 58, 56, 159, 367, 400`):** İncelenen 6 örneğin 5/6'sında hata aynı kadranda komşu diş (`±1`) kaymasıdır (`718`: `17→18`, `24→25` vb.; `56`: `16→17`, `17→18` vb.; `400`: `46→47`); 1/6'sında (`159`: `43→45`) iki dişlik kayma görülmüş, ayna veya kadran hatasına rastlanmamıştır. Bu 6 örneğin 3'ünde (`58`, `159`, `400`) toplam Tufts diş sayısı 28'in altındadır (eksik dişli çene), 1 örnekte (`367`, 30 diş) ise `son_islem` düzeltmesi sonrası `±1` kayması sürmüştür.

### Sınırlılıklar

- **Sınıf dengesizliği:** DENTEX tanı bulucu eğitim setinde `çürük` ile `periapikal lezyon` arasında 13,9× fark vardır; DENTEX val (50 görüntü) içinde yalnızca 9 periapikal lezyon kutusu bulunduğundan tek kutuluk değişimler doğrulama skorunu oynatır.
- **Sızıntı ve açık test uyuşmazlığı:** 86 sızıntılı görüntü çıkarıldıktan sonra DENTEX test (164 görüntü) kalmıştır; ayrıca test etiketlerinde `derin çürük` sınıfı yer almamaktadır.
- **CLAHE temel koşusu:** Karşılaştırılan temel `tani_v8s_1024` koşusu 30 Kasım ön çalışmasına ait olduğundan tek koşulu bu deneyden genelleyici sonuç çıkarılmamalıdır.
- **693'lük kadran seti:** Yalnızca kadran etiketi içeren 693 görüntü eğitimde kullanılmadığı için indirilmemiş ve sızıntı kontrolüne dahil edilmemiştir.
- **EigenCAM kenar etkisi:** Sınıf hedeflemeyen EigenCAM (`model.15`) haritalarında PCA işaret belirsizliği ve sınır etkisi nedeniyle görüntü kenarlarında parlak şerit gözlenebilmektedir.
- **Tufts sınıf kapsamı ve örneklem sınırı:** Tufts veri setinde `çürük` ve `derin çürük` etiketleri bulunmadığından dış test yalnızca `periapikal lezyon` için yapılabilmektedir; bu nedenle hata panellerindeki bulgular diğer tanı sınıflarına genellenemez. Hata panelleri kategori başına rastgele 6 görüntüyle (`n=18`) nitel inceleme amaçlıdır.

## Kaynaklar

- Hamamci, I. E., Er, S., Simsar, E., Yuksel, A., Gultekin, S., Ozdemir, S. D., Yang, K., Li, H. B., Pati, S., Stadlinger, B., Mehl, A., Gundogar, M., Menze, B., & Demirhan, H. (2023a). *DENTEX: An Abnormal Tooth Detection with Dental Enumeration and Diagnosis Benchmark for Panoramic X-rays*. arXiv:2305.19112.
- Hamamci, I. E., Er, S., Simsar, E., Sekuboyina, A., Gundogar, M., Stadlinger, B., Mehl, A., & Menze, B. (2023b). *Diffusion-Based Hierarchical Multi-Label Object Detection to Analyze Panoramic Dental X-rays*. MICCAI 2023.
- Muhammad, M. B., & Yeasin, M. (2020). *Eigen-CAM: Class Activation Map using Principal Components*. IJCNN 2020.
- Panetta, K., Rajendran, R., Ramesh, A., Rao, S. P., & Agaian, S. (2022). *Tufts Dental Database: A Multimodal Panoramic X-Ray Dataset for Benchmarking Diagnostic Systems*. IEEE Journal of Biomedical and Health Informatics, 26(4), 1650–1659.
- Zuiderveld, K. (1994). *Contrast Limited Adaptive Histogram Equalization*. Graphics Gems IV, 474–485.
