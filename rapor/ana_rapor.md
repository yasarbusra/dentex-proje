# Panoramik Diş Röntgenlerinde Diş Numaralandırma ve Tanı: DENTEX Üzerinde Eğitim, Tufts Üzerinde Dış Test ve Uzman Göz Analizi

**Bu bir araştırma prototipidir. Raporda klinik tanı iddiası yoktur; model hiçbir koşulda hekimin yerine geçmez.**

## Özet

Panoramik diş röntgeninde hangi dişte hangi bulgunun olduğunu otomatik raporlayan iki aşamalı bir sistem geliştirdik ve
üç soruyla sınadık: model kendi veri setinde ne kadar başarılı, başka bir kurumun verisinde ne kadar genelleniyor ve doğru
sebeple mi karar veriyor. Sistem iki YOLOv8s modelinden oluşur: 32 FDI numarasında diş bulan diş bulucu ve dört tanıyı
(çürük, derin çürük, periapikal lezyon, gömülü diş) bulan tanı bulucu. Her tanı kutusuna örtüşmeye göre bir diş numarası
atanır ve görüntü başına bir dental rapor yazılır. Diş bulucu DENTEX doğrulama setinde (63 görüntü) AP50 0,940, tanı
bulucu (50 görüntü) 0,569 verdi. Eğitim setiyle birebir aynı olan 86 test görüntüsü çıkarıldıktan sonra DENTEX testinde
(164 görüntü) üç düzeyli resmî ölçütün eşdeğeriyle (§5.3.1) hesaplanan genel AP50 0,491'dir. Testte derin çürük etiketi olmadığı için iki set aynı koşula
getirildiğinde doğrulama ve test arasındaki fark 0,009'dur (0,514 / 0,504). Tufts Dental Database'de (1000 görüntü)
hiçbir ayar değiştirilmeden yapılan dış testte periapikal lezyon duyarlılığı 0,212'dir; DENTEX testindeki 0,226'dan
belirgin bir düşüş gösterilemedi, düşüş yokluğu da kanıtlanmadı. Tufts'ta dişlerin %88,7'si bulundu ve bulunanların
%91,5'i doğru numarayı aldı. Uzman göz verisiyle yapılan önceden kayıtlı analizde modelin doğru bulguları uzmanın en çok
baktığı dişlerde toplanıyor (medyan göz oranı 6,94, yanlış alarmlarda 2,06); buna karşılık EigenCAM dikkat haritası
uzman bakışını piksel düzeyinde yansıtmıyor. Sistemin asıl sınırı tanı bulucudadır: hataların çoğu kaçırılan bulgudur,
özellikle çürük ve periapikal lezyonda. Bu bir araştırma prototipidir; klinik tanı iddiası yoktur.

## 1. Giriş ve amaç

Panoramik röntgen, diş hekimliğinde bütün çeneyi tek görüntüde gösteren en yaygın görüntüleme yöntemidir. Bir hekim bu
görüntüde her dişi numaralandırır ve her dişte bulgu arar. Otomatik bir sistemin işe yaraması için yalnızca "görüntüde
çürük var" demesi yetmez; "36 numaralı dişte derin çürük" diyebilmesi gerekir.

DENTEX veri seti (Hamamci ve ark., 2023) bu soruyu hiyerarşik olarak tanımlar: her bulgu bir kadran, kadran içinde bir
diş sırası ve bir tanıyla etiketlenir. Değerlendirme de bu üç düzeyde (kadran, numara, tanı) ayrı ayrı yapılır ve
skorların ortalaması alınır.

Bu çalışmada problemi iki aşamaya böldük. Diş bulucu her dişi bulup FDI numarası verir (bölüm 3). Tanı bulucu tanılı
dişleri bulur; birleştirme adımı her tanı kutusuna örtüşmesi en yüksek diş kutusunun numarasını atar ve sonuç görüntü
başına bir dental rapor olarak yazılır (bölüm 4). Akışın bütünü ve DENTEX değerlendirmesi bölüm 5'tedir.

Çalışma üç soruya cevap arar:

1. **Model kendi veri setinde ne kadar başarılı?** Bütün model ve eşik seçimleri doğrulama setinde yapıldı; test seti
   yalnızca bir kez, en sonda kullanıldı (bölüm 5).
2. **Başka bir kurumun verisinde genelleniyor mu?** Model hiçbir ayar değiştirilmeden Tufts Dental Database'de çalıştırıldı
   (Panetta ve ark., 2022; bölüm 6).
3. **Model doğru sebeple mi biliyor?** Modelin bulguları ve dikkat haritaları Tufts'taki uzman göz haritalarıyla
   önceden kayıtlı hipotezlerle karşılaştırıldı (bölüm 7 ve 8).

Katkılar:

- Diş numarası atanmış bulgu üreten, şema denetimli dental rapor yazan uçtan uca bir akış ve tek seferlik, sızıntısı
  temizlenmiş bir DENTEX test protokolü.
- Hatanın kaynağını ayıran analizler: kâhin deneyi, hata türleri ve doğrulama ile test arasındaki farkın etiket şemasından
  gelen kısmının ölçülmesi.
- Başka bir kurumun verisinde ayar yapılmadan dış test.
- Model bulgularının uzman göz verisiyle önceden kayıtlı testlerle karşılaştırılması.

## 2. Veri: DENTEX, sızıntı kontrolü ve ön işleme

### 2.1 DENTEX Veri Seti ve Kapsam

Çalışmada **DENTEX** panoramik diş röntgeni veri seti kullanılmıştır (Hamamci ve ark., 2023a, 2023b). Eğitim ve değerlendirme için yalnızca ilgili alt kümeler indirilmiştir (`src/data/indir.py`, `results/veri/donusum_bilgisi.json`):

- **Diş bulucu seti (32 FDI numarası):** 634 görüntü, görüntü düzeyinde (`seed=42`) %90 / %10 oranıyla **571 eğitim** ve **63 doğrulama (val)** görüntüsüne bölünmüştür.
- **Tanı bulucu seti (4 sınıf: `çürük`, `derin çürük`, `periapikal lezyon`, `gömülü diş`):** Resmi bölme korunarak **705 eğitim**, **50 doğrulama (val)** ve **250 ham test** görüntüsü alınmıştır.
- **Kapsam dışı bırakılanlar:** Yalnızca kadran etiketi içeren 693 ve etiketsiz 1.571 görüntü kullanılmadığından indirilmemiştir. Doğrulama arşivindeki yinelenen `val_0-checkpoint.png` dosyası atlanmıştır. Test etiketlerinde DENTEX tanı listesinde karşılığı bulunmayan 557 kutu (`kanal`, `küretaj`, `çekim`, `kırık`, `sağlam`) değerlendirme dışı bırakılmıştır.

### 2.2 YOLO Dönüşümü ve Anatomik Doğrulama

COCO biçimindeki piksel kutuları `src/data/donustur.py` (`coco_to_yolo`) ile normalize YOLO koordinatlarına çevrilmiş, tanı etiketleri sayısal ID yerine sınıf adına göre `TANI_ADLARI` sırasına eşlenmiştir.

- **Anatomik kontrol:** Eğitim ve doğrulama (val) setlerinden rastgele seçilen 20 görüntüde (`results/veri/gorsel_kontrol/*.png`) `1x/4x` kadranlarının görüntünün sol yarısında, `11/21` orta hatta komşu ve üst/alt çenenin doğru konumda olduğu gözle doğrulanmıştır (**0 ters etiket**).
- **Okuma doğrulaması:** `YOLO("yolov8n.pt").val(...)` taraması hem diş bulucu (`63` görüntü) hem tanı bulucu (`50` görüntü) doğrulama (val) setlerinde **0 bozuk dosya** ile tamamlanmıştır.

### 2.3 İki Aşamalı Veri Sızıntısı Kontrolü

Eğitim görüntülerinin test setinde yer almasını önlemek için `src/data/sizinti.py` ile iki aşamalı sızıntı kontrolü yapılmıştır:

1. **MD5 (bayt düzeyinde aynılık):** 634 diş bulucu görüntüsü ve 705 tanı bulucu eğitim görüntüsü, 250 test görüntüsüyle karşılaştırılmıştır. Birebir aynı olan **86 görüntü** testten çıkarılmış ve **DENTEX test (164 görüntü)** olarak temizlenmiştir (`results/veri/test_cikarilanlar.txt`).
2. **Algısal hash (`imagehash.phash`, mesafe ≤ 5):** Yeniden kaydedilmiş kopyaları yakalamak için pHash taraması uygulanmıştır. Eşik altında kalan 2 çift (`test_239 ~ train_22`, `val_40 ~ train_352`) dolgu ve ortodontik tel farkları incelenerek farklı hastalara ait olduğu doğrulanmış ve korunmuştur (`results/veri/sizinti_notu.md`). Diş bulucu doğrulama (val) setiyle ortak 18 görüntü tanı bulucu tarafından görülmediği için korunmuştur.

### 2.4 Sınıf Dengesizliği ve Görüntü Çözünürlükleri

İncelenen 1.553 görüntünün genişliği **1.976–3.139 piksel** aralığındadır (`results/veri/goruntu_boyutlari.csv`). Tanı bulucu eğitim setindeki (DENTEX train, 705 görüntü) sınıf dağılımı aşağıdaki tabloda özetlenmiştir.

| Sınıf | Eğitim kutu sayısı | Eğitim görüntü sayısı | Doğrulama (val) kutu sayısı |
|---|---|---|---|
| `çürük` | 2.189 | 619 | 101 |
| `gömülü diş` | 604 | 316 | 40 |
| `derin çürük` | 578 | 369 | 32 |
| `periapikal lezyon` | 158 | 127 | 9 |

Kaynak: `results/veri/sinif_dagilimi.csv`.

En sık (`çürük`, 2.189) ve en nadir (`periapikal lezyon`, 158) sınıflar arasındaki oran **13,9×** düzeyindedir.

### 2.5 CLAHE Ön İşleme Deneyi

Panoramik röntgenlerde kontrast artırmanın (Zuiderveld, 1994) tanı başarımına etkisini ölçmek için `src/data/clahe.py` ve `configs/clahe.yaml` (`clipLimit = 2,0`, `tileGridSize = [8, 8]`) ile LAB parlaklık kanalına CLAHE uygulanmış ve görüntüler kayıpsız PNG olarak kaydedilmiştir (etiketler korunmuştur). Modeller aynı eğitim ayarlarıyla (`configs/tani_bulucu.yaml`, `imgsz=1024`, `seed=42`) **DENTEX val (50 görüntü)** üzerinde karşılaştırılmıştır.

| Yöntem | Deney ID | En iyi / Toplam dönem | AP50 (val) | AP (0,50:0,95) (val) | Kesinlik | Duyarlılık |
|---|---|---|---|---|---|---|
| Orijinal | `tani_v8s_1024` | 35 / 55 | 0,563 | 0,359 | 0,751 | 0,542 |
| CLAHE (`2,0`, `8×8`) | `tani_clahe_v8s_1024` | 44 / 64 | 0,571 | 0,368 | 0,740 | 0,539 |

Kaynak: `results/veri/clahe_karsilastirma.csv` (`results/deneyler/K3.csv` ve `results/deneyler/K1.csv`).

DENTEX val (50 görüntü) üzerinde `AP50` farkı `+0,008` (`+0,0077`) olup tek koşuda anlamlı fark göstermemiştir; bu nedenle ana akışta ham görüntülerle devam edilmiştir.

## 3. Diş bulucu ve numaralandırma

Bu bölüm, panoramik röntgende her dişi bulup FDI numarası veren diş bulucuyu, numara hatalarını düzeltmek için
yazılan kural tabanlı son işlemi, rapor eşiğinin seçimini ve modelin dondurulmasını anlatır. Bütün sayılar DENTEX
numaralandırma setinin doğrulama bölmesinden (63 görüntü, 1821 diş kutusu) gelir; test sonucu ayrı bölümdedir (K6-F).

### 3.1 Model ve eğitim

Diş bulucu, 32 sınıflı (FDI 11–48) tek bir YOLOv8s modelidir (D-01, D-02). Sınıf numarası
`(kadran − 1) × 8 + (diş − 1)` ile FDI'ya çevrilir (`src/common/fdi.py`, D-03). Eğitim DENTEX'in numaralandırma
alt setiyle yapıldı: 571 eğitim ve 63 doğrulama görüntüsü, seed 42 ile %90/%10 bölme (D-04).

Ayarlar `configs/dis_bulucu.yaml` dosyasındadır: `imgsz` 1024, `degrees` 5, `mosaic` 1,0, erken durma sabrı 20.
**Yatay çevirme kapalıdır (`fliplr` = 0).** Bir panoramiği aynalamak hastanın sağ ve sol dişlerinin yerini
değiştirir; 16 numaralı diş görüntüde 26'nın yerinde görünür ama etiketi 16 kalır. Bu yüzden ortak eğitim
sarmalayıcısı `fliplr` sıfırdan farklıysa ya da ayar dosyasında yoksa hata verir (`src/train/egit.py`, `ayar_oku`).

Eğitim Colab T4'te yaklaşık dönem başına 1 dakika sürdü. Doğrulama mAP50'si 10. dönem civarında 0,93'e çıkıp
plato yaptı; eğitim kayıpları düşmeye devam ederken doğrulama dfl kaybı 11. dönemden sonra yükseldi, yani hafif
aşırı öğrenme başladı. Erken durma en iyi dönem olarak 11'i seçti ve eğitim 31. dönemde durdu (Şekil 1:
`results/dis_bulucu/egitim_egrisi.png`).

| Deney | Doğrulama mAP50 | mAP50–95 | En iyi dönem | Veri |
|---|---|---|---|---|
| `dis_v8s_1024` | 0,940 | 0,558 | 11 (31'de durdu) | DENTEX val, 63 görüntü |

Kaynak: `results/deneyler/K2.csv`, `results/dis_bulucu/egitim_sonuclari.csv`

### 3.2 Diş başına sonuç

Ön dişlerde AP50 0,98–1,00 arasındadır. En zayıf dişler üst çenenin hastaya göre sağ tarafındaki premolar ve
molarlardır: 15 (0,851), 14 (0,870), 16 (0,872), 17 (0,881). Üst yirmilik dişlerde (18, 28) duyarlılık yüksek ama
kesinlik düşüktür (28'de 0,652): model bu bölgede olmayan dişi de bulmaya meyillidir (Şekil 2:
`results/dis_bulucu/dis_ap_haritasi.png`).

Kaynak: `results/dis_bulucu/sinif_sonuclari.csv` (DENTEX val, 63 görüntü)

### 3.3 Çıkarım ve son işlem

Çıkarım `dis_tahmin()` ile yapılır (`src/train/tahmin.py`, sözleşme S4). Kutular orijinal piksel koordinatındadır;
bu, Colab'da üç doğrulama görüntüsünde (yaklaşık 2950 × 1316 px) kutuların 1024'ü aşıp görüntü genişliğini aşmadığı
gözlenerek doğrulandı. Aynı dişe farklı numaralı iki kutu çıkmasını azaltmak için `agnostic_nms` açıktır (D-05).

Ardından `son_islem()` uygulanır (`src/postprocess/numaralandirma.py`). Kurallar:

1. Bir görüntüde her FDI numarası en fazla bir kez geçer.
2. Bir kadranda numara orta hattan dışa doğru artar (kadran 1 ve 4 görüntünün solunda, 2 ve 3 sağında).
3. Komşu iki kutu merkezi arasındaki mesafe kadrandaki komşu mesafelerinin medyanının 1,5 katını aşıyorsa orada eksik
   diş vardır ve numara atlaması serbesttir.

Kurallar her kadranda dinamik programlamayla çözülür: kutular dışa doğru sıralanır, 1–8 arasından kesin artan bir
numara dizisi seçilir; değiştirilen kutuların güven toplamı en küçük olanı tercih edilir. Ultralytics her kutu için
yalnızca tek sınıf verdiğinden "ikinci en olası numara" kullanılmadı. Kod 11 sentetik testle sınandı.

### 3.4 Rapor eşiği ve son işlemin etkisi

Rapor eşiği (`conf`) 0,10–0,60 arasında taranarak doğrulama setinde seçildi. Doğruluk ölçütü: tahmin kutusu, IoU ≥ 0,5
ve aynı FDI numarasıyla bir gerçek kutuya eşleşirse doğrudur. Her iki akışta da en yüksek F1 0,35'tedir.

| Akış (conf 0,35) | Kesinlik | Doğru numara oranı | F1 | Tekrar eden numara |
|---|---|---|---|---|
| `agnostic_nms` | 0,918 | 0,907 | 0,913 | 14 |
| `agnostic_nms` + `son_islem` | 0,913 | 0,900 | 0,906 | 0 |

Kaynak: `results/dis_bulucu/esik_taramasi.csv` (DENTEX val, 63 görüntü); Şekil 3: `results/dis_bulucu/esik_taramasi.png`

Son işlem tekrar eden numaraları tamamen giderdi, ama net katkısı negatif oldu. Eşik 0,35'te 37 kutunun numarasını
değiştirdi: 8'i yanlış numarayı düzeltti, 24'ü doğru numarayı bozdu, 5'i iki durumda da yanlıştı.

Kaynak: `results/dis_bulucu/son_islem_etkisi.csv` (DENTEX val, 63 görüntü)

Model numarayı zaten çoğunlukla doğru veriyor; kesin artan sıra kuralı, eksik dişli ya da kutusu kaymış ağızlarda doğru
numaraları kaydırıyor. Aynı yön Tufts'ta daha büyük ölçekte görüldü (K4-F1, dondurulmuş akış): son işlemin numarasını
değiştirdiği 728 eşleşen dişte doğruluk %31,0 (226/728), değiştirmediği 21.680 dişte %93,5 (20.269/21.680). Kuralın
nedeni de K4'ün gerçek etiket deneyinde görüldü: bütün güvenleri eşit (0,9) verilmiş ve numaraları zaten doğru olan
Tufts etiketlerinde bile 10 görüntüde 26 diş yer değiştirdi. Kural, kadran içinde kutu merkezlerinin x sırasının numara
sırasıyla aynı olduğunu varsayıyor; çapraşık, eğik ya da orta hatta çok yakın dişlerde komşu iki dişin merkezleri yer
değiştirebiliyor ve kural doğru numaraları takas ediyor. Tekrar eden numara dental raporda kabul edilemeyeceği için son işlem akışta bırakıldı ve fark
(F1 −0,006) not edildi. Önerilen düzeltme, son işlemin yalnızca tekrar eden numaraları çözmesi ve sıra kuralını
uygulamamasıdır.

AP düzeyinde (conf 0,001) ham çıktı AP50 0,931, `agnostic_nms` 0,909 verdi. Son işlemli satır (AP50 0,642) bu eşikte
anlamlı değildir: son işlem eşik altındaki yüzlerce kutu için tasarlanmadı (kadran başına en çok 8 kutu tutar ve
sıraya zorlar), bu yüzden karşılaştırma rapor eşiğinde yapıldı.

Kaynak: `results/dis_bulucu/son_islem_karsilastirma.csv` (DENTEX val, 63 görüntü, COCO değerlendirmesi, 32 FDI sınıfı)

### 3.5 Uçtan uca katkı

Tanı bulucuyla birleştirildiğinde doğru tanılanan bulguların %94,9'u doğru diş numarasını aldı (DENTEX val, 50 görüntü).
Kâhin deneyinde gerçek diş kutuları verildiğinde toplam skor 0,347'den 0,369'a çıktı; numaralandırma düzeyinde
AP50 0,456'dan 0,566'ya yükseldi. Diş bulucunun hatası numaralandırma düzeyinde görünür ama toplam skorda küçük
kalır; sistemin asıl sınırı tanı bulucudur.

Kaynak: `results/tani_bulucu/iou_esik_secimi.csv`, `results/dentex_hata/kahin_deneyi.csv` (K3)

### 3.6 Dondurulmuş model

| Alan | Değer |
|---|---|
| Ağırlık | `<KOK>/weights/dis_bulucu_final.pt` (= `dis_bulucu_h1.pt`, Drive'da salt okunur) |
| MD5 | `07afd2a8fa45b2f62498b928bf28fe09` |
| Eşikler | `configs/esik_dis.yaml`: conf 0,35 · iou 0,7 · `agnostic_nms` açık · imgsz 1024 |
| Tarih | 2026-12-12 |

Kaynak: `results/dis_bulucu/final_agirlik.md`

### 3.7 Tufts'ta numara hataları

Dondurulmuş diş bulucu Tufts'ta (yeniden eğitimsiz) eşleşen 22.408 dişin %91,5'ine doğru numara verdi. Yanlış numaraların
%94,9'u (1816/1913) aynı kadranda komşu dişe kaymadır (±1); kadran hatası %3,0'dır (57). Etiketli diş sayısı 28'den az olan
392 görüntüde numara doğruluğu %87,1, 28 ve üstü olan 576 görüntüde %93,3'tür: eksik diş, numaralar sıralı sayıldığında
bütün kadranı bir kaydırabiliyor. K1'in 6 yanlış numara panelinde de 5 örnek ±1 kaymasıdır (`results/hata_analizi/`).

Kaynak: `results/dis_bulucu/tufts_numara_hata_turleri.csv` (türetildiği dosya `results/tufts/numara_dogrulugu.csv`, Tufts 1000 görüntü)

DENTEX val'de tek bir örnekte (val_15) uçtan uca rapordaki bir gömülü diş bulgusu 37 numaralı diş kutusuna 0,098 IoU ile
bağlandı. Tanı kutusu 37'nin hemen distalinde (x 2073–2304 px, 37 kutusu 1941–2117 px), yani 38'in yerinde; raporda 38 kutusu
yok. Diş bulucu bu yatay gömülü 38'i bulamamış (o denemede geçici eşik 0,25), birleştirme de tanıyı en yakın diş olan 37'ye
vermiştir. Gömülü yirmilik dişler alışılmış diş biçiminde olmadığından diş bulucu için zor bir durumdur (38'de val duyarlılığı
0,857).

Kaynak: `<KOK>/outputs/pipeline_val5/val_15.json` (K6-D3 denemesi, `dis_bulucu_h1.pt`); `results/dis_bulucu/sinif_sonuclari.csv`

### 3.8 Eğitim altyapısı

Ortak eğitim sarmalayıcısı `egit()` (K2, K3 ve K1 kullanır) Colab'da Drive'a doğrudan yazarken çöküyordu: paylaşılan
klasöre kısayolla yazılınca `FileNotFoundError`, kişinin kendi Drive'ında bile ara sıra `OSError: [Errno 95]`. Eğitim
artık Colab'ın yerel diskine yazıyor ve her dönem sonunda ağırlıkları Drive'a kopyalıyor; kopya üç kez denenir ve
başarısız olsa da eğitim durmaz. Eğitim kesilirse `devam=True` gerekirse Drive yedeğini yerele alıp kaldığı dönemden
sürer. Bu, eğitim bilerek 3/30. dönemde öldürülüp 4/30'dan devam ettirilerek sınandı.

## 4. Tanı bulucu, birleştirme ve dental rapor

### 4.1 Amaç

Diş bulucu (bölüm 3) her dişi bulup FDI numarası verir. Bu bölümün işi üç adımdır:

1. **Tanı bulucu:** röntgende dört tanıdan birini taşıyan dişleri bulmak (çürük, derin çürük, periapikal lezyon, gömülü diş).
2. **Birleştirme:** her tanı kutusuna diş bulucunun kutularından bir FDI numarası atamak ("36 numaralı dişte derin çürük").
3. **Dental rapor:** sonucu görüntü başına bir JSON dosyası ve bir görsel olarak yazmak (sözleşme S6).

DENTEX'te tanı kutusu lezyonu değil, **hastalıklı dişin tamamını** çevreler (Hamamci ve ark., 2023). Bu yüzden tanı kutusu
ile diş kutusu arasındaki örtüşme (kesişim / birleşim, IoU) birleştirme için anlamlı bir ölçüttür.

### 4.2 Veri

Tanı bulucu DENTEX'in tam etiketli bölümüyle (kadran + numara + tanı) eğitildi. Resmî bölme korundu: 705 eğitim ve 50 val
görüntüsü. Test setinin 86 görüntüsü eğitim setiyle birebir aynı olduğu için çıkarıldı (bölüm 2).

| Sınıf | Eğitim kutusu | Val kutusu |
|---|---|---|
| çürük | 2.189 | 101 |
| derin çürük | 578 | 32 |
| periapikal lezyon | 158 | 9 |
| gömülü diş | 604 | 40 |

Tablo 1: Tanı sınıflarının kutu sayıları. Kaynak: `results/veri/sinif_dagilimi.csv`

Periapikal lezyonun val'de yalnızca 9 kutusu (7 görüntü) vardır. Bu sınıfta tek bir kutu duyarlılığı yaklaşık 11 puan
oynatır; sonuçları buna göre okunmalıdır.

### 4.3 Tanı bulucunun eğitimi

Model YOLOv8s'dir (Jocher ve ark., 2023). Ayarlar diş bulucuyla aynıdır, yalnız veri farklıdır (`configs/tani_bulucu.yaml`):
görüntü boyutu 1024, en çok 100 dönem, iyileşme olmazsa 20 dönem sonra erken durma, seed 42, döndürme ±5°, mozaik açık.
**Yatay çevirme kapalıdır:** panoramik röntgende sol ile sağı değiştirmek FDI numaralarını bozar.

Eğitim 55. dönemde erken durdu; en iyi ağırlık 35. dönemdir (val AP50 0,563, AP (0,50:0,95) 0,359). 35. dönemden sonra val
sınıflandırma kaybı artarken eğitim kaybı düşmeye devam etti, yani model eğitim setini ezberlemeye başladı.
Kaynak: `results/deneyler/K3.csv`, eğitim eğrisi `results/tani_bulucu/egitim_egrisi.png`.

Sınıf dengesizliği için nadir sınıf görüntülerini tekrar listeleme düşünüldü ama yapılmadı (K3-B4). AP sınıf sıklığını
izlemiyor: en sık sınıf olan çürük (2.189 kutu) en düşük AP'yi veriyor. Ayrıca 35. dönemden sonraki aşırı öğrenme, aynı
görüntüleri tekrar göstermenin ezberi artıracağını düşündürüyor.

Dondurulan ağırlık bu modeldir: `<KOK>/weights/tani_bulucu_final.pt`, MD5 `70977ef451af490419dd150ce74cc803`
(`results/tani_bulucu/final_agirlik.md`). Daha büyük bir model (YOLOv8m) aynı ayarlarla eğitildi: 53. dönemde erken durdu,
en iyi dönem 33'te val AP50 0,550, AP (0,50:0,95) 0,367. YOLOv8s'yi (0,563 / 0,359) geçemediği için dondurulan ağırlık değişmedi
(aynı dosya).

### 4.4 Sınıf başına sonuçlar

| Sınıf | AP50 | AP (0,50:0,95) | Kesinlik | Duyarlılık |
|---|---|---|---|---|
| çürük | 0,394 | 0,270 | 0,515 | 0,396 |
| derin çürük | 0,580 | 0,381 | 0,788 | 0,438 |
| periapikal lezyon | 0,458 | 0,272 | 1,000 | 0,437 |
| gömülü diş | 0,841 | 0,532 | 0,737 | 0,900 |
| **ortalama** | **0,569** | **0,364** | | |

Tablo 2: Tanı bulucunun DENTEX val (50 görüntü) sonuçları; AP eşiği 0,001. Kesinlik ve duyarlılık, Ultralytics'in
sınıfların ortalama F1'ini en yüksek yapan tek bir güven eşiğinde verdiği değerlerdir (rapor eşiği değil). Kaynak: `results/tani_bulucu/sinif_sonuclari.csv` (`src/report/sinif_analizi.py`)

Gömülü diş açık ara en kolay sınıftır: büyük, şekli belirgin bir nesnedir. Çürük en zor sınıftır: küçük, sınırları belirsiz
bir kararmadır ve dolgu, üst üste binen dişler gibi görüntülerle karışır. Periapikal lezyonun kesinliği 1,0 ama yalnızca 9
kutuya dayanıyor.

Ortalama AP50 (0,569) eğitim kaydındaki değerden (0,563) biraz farklıdır: kayıt eğitimin son doğrulamasından, tablo ise
dondurulan ağırlıkla ayrıca çalıştırılan doğrulamadan gelir. Rapor boyunca tablodaki değer kullanılır.

### 4.5 Karışıklık: çürük ve derin çürük

| Gerçek \ Tahmin | çürük | derin çürük | periapikal lezyon | gömülü diş | arka plan (kaçırıldı) |
|---|---|---|---|---|---|
| çürük (101) | 43 | 2 | 0 | 0 | 56 |
| derin çürük (32) | 7 | 14 | 0 | 0 | 11 |
| periapikal lezyon (9) | 3 | 0 | 4 | 0 | 2 |
| gömülü diş (40) | 0 | 0 | 0 | 36 | 4 |
| arka plan (yanlış alarm) | 49 | 4 | 2 | 13 | — |

Tablo 3: Rapor eşiğinde (0,35) karışıklık matrisi, DENTEX val (50 görüntü). Kaynak: `results/tani_bulucu/karisiklik_matrisi.csv`;
normalize hali Şekil 4: `results/tani_bulucu/karisiklik_matrisi.png`

Matris rapor eşiğinde üretildi, çünkü dental rapora giren bulgular bunlardır. AP eşiğinde (0,001) arka plan satırı binlerce
düşük güvenli kutuyla dolar ve okunamaz.

İki gözlem öne çıkıyor:

- **Model derin çürüğü çürüğe indirgiyor.** Gerçek derin çürüğün 7/32'si çürük olarak bulundu; ters yönde yalnızca 2/101.
  İkisi de aynı türden bir kararmadır; ayrım derinliğe (pulpaya yakınlık) dayanır ve bu ince bir farktır.
- **Asıl kayıp karışıklık değil, kaçırmadır.** Çürüğün 56/101'i ve derin çürüğün 11/32'si hiç bulunmadı. 49 yanlış alarm
  da çürük sınıfında. Çürükte zorluk sınıfı ayırmak değil, lezyonu görmektir.

### 4.6 Çürük ve derin çürük birleşik skor

Çürük ile derin çürük aynı sürecin iki evresidir ve modelin en çok karıştırdığı ikilidir. Ayrımın ne kadar skor
kaybettirdiğini görmek için iki sınıf hem tahminde hem gerçek etikette tek sınıf olarak birleştirilip yeniden değerlendirildi.

| Sınıf | Val kutusu | AP50 |
|---|---|---|
| çürük (ayrı) | 101 | 0,378 |
| derin çürük (ayrı) | 32 | 0,493 |
| **çürük + derin çürük (birleşik)** | **133** | **0,519** |

Tablo 4: Birleşik çürük skoru, DENTEX val (50 görüntü). Kaynak: `results/tani_bulucu/birlesik_skor.csv` (`src/report/val_analiz.py`)

Birleşik skor, iki sınıfın ayrı skorlarından yüksektir: iki sınıf arasında karışan kutular birleşince doğru sayılır (rapor
eşiğinde 7 + 2 = 9 kutu). Kaçırılan kutular ise kurtarılmaz; bu yüzden artış sınırlıdır.

Bu tablodaki AP50 değerleri sınıf başına sonuç tablosundakilerden farklı bir hesapla üretildi (`val_analiz`: güven
sırasıyla açgözlü eşleşme, tüm noktalı enterpolasyon; sınıf tablosu: Ultralytics, 101 noktalı COCO enterpolasyonu).
Ayrı ve birleşik satırlar aynı hesapla üretildiği için kendi aralarında karşılaştırılabilir; diğer tablolarla
karşılaştırılmamalıdır.

### 4.7 Birleştirme ve eşik seçimi

#### 4.7.1 Birleştirme

Her tanı kutusu, IoU'su en yüksek diş kutusunun FDI numarasını alır (`src/postprocess/birlestirme.py`). En yüksek IoU eşiğin
altındaysa merkezi en yakın diş seçilir ve bulgu `dusuk_guven` olarak işaretlenir; diş bulunamazsa numara boş kalır ama
bulgu rapora yine yazılır.

#### 4.7.2 Birleştirme eşiği (IoU)

Eşik 0,10 ile 0,50 arasında tarandı. Ölçüt, rapor eşiğinde doğru tanılanmış bulguların doğru FDI numarasını alma oranıdır.
Diş kutuları diş bulucunun 1. hafta ağırlığından geldi (`dis_bulucu_h1.pt`, güven eşiği 0,25); bu ağırlık daha sonra
değiştirilmeden dondurulan diş ağırlığıdır (`dis_bulucu_final.pt`, `results/dis_bulucu/final_agirlik.md`).

Tarama düz çıktı: her eşikte 99 bulgunun %94,9'u doğru dişe atandı; eşiğin altında kalan bulgu yalnızca %1,0'dı. Eşik val'de
sonucu değiştirmediği için varsayılan değer olan **0,30** seçildi. Kaynak: `results/tani_bulucu/iou_esik_secimi.csv`

Tanı kutusu dişin tamamını çevrelediği için doğru diş kutusuyla IoU'su genellikle yüksektir; eşik yalnızca sınırdaki birkaç
bulguyu etkiler.

#### 4.7.3 Rapor eşiği (`conf_rapor`)

Rapor eşiği 0,10 ile 0,60 arasında tarandı. Ölçüt F1'dir (kesinlik ile duyarlılığın dengesi); eşitlikte yüksek eşik seçilir.

| Rapor eşiği | Kesinlik | Duyarlılık | F1 | Görüntü başına yanlış alarm |
|---|---|---|---|---|
| 0,25 | 0,507 | 0,571 | 0,538 | 2,02 |
| 0,30 | 0,526 | 0,566 | 0,545 | 1,86 |
| **0,35** | **0,569** | **0,544** | **0,556** | **1,50** |
| 0,40 | 0,584 | 0,517 | 0,548 | 1,34 |
| 0,50 | 0,649 | 0,478 | 0,551 | 0,94 |

Tablo 5: Rapor eşiği taraması (seçili satırlar), DENTEX val (50 görüntü, 182 kutu). Kaynak: `results/tani_bulucu/conf_rapor_secimi.csv`

Seçilen eşik **0,35**'tir. F1 0,30 ile 0,50 arasında neredeyse düzdür (0,545–0,556); 50 görüntülük val'de bu farklar
belirsizlik içindedir. Eşik yükseldikçe yanlış alarm azalır ama kaçırılan bulgu artar; bu dengeyi kullanım amacı belirler.

Dondurulan eşikler: `configs/esik_tani.yaml` (`conf_ap` 0,001, `conf_rapor` 0,35, `iou_birlestirme` 0,30, görüntü boyutu 1024).

### 4.8 DENTEX skoru, kâhin deneyi ve hata analizi

#### 4.8.1 Uçtan uca DENTEX skoru

Diş bulucu, tanı bulucu ve birleştirme birlikte çalıştırılıp DENTEX'in üç düzeyli değerlendirmesiyle ölçüldü
(kadran, numara, tanı; Hamamci ve ark., 2023).

| Düzey | AP | AP50 | AP75 | AR |
|---|---|---|---|---|
| Kadran | 0,406 | 0,623 | 0,481 | 0,707 |
| Numara | 0,286 | 0,456 | 0,308 | 0,614 |
| Tanı | 0,348 | 0,543 | 0,421 | 0,546 |
| **Genel (üçünün ortalaması)** | **0,347** | **0,540** | **0,403** | **0,622** |

Tablo 6: Uçtan uca DENTEX skoru, DENTEX val (50 görüntü). Kaynak: `results/dentex_hata/kahin_deneyi.csv` (diş bulucu satırları)

#### 4.8.2 Kâhin deneyi

Hatanın ne kadarının diş bulucudan, ne kadarının tanı bulucudan geldiğini ayırmak için diş bulucunun kutuları yerine
DENTEX'in gerçek diş kutuları kullanıldı ("kâhin"), tanı bulucu aynı kaldı.

| Düzey | Diş bulucu ile AP | Kâhin ile AP | Fark |
|---|---|---|---|
| Kadran | 0,406 | 0,413 | +0,007 |
| Numara | 0,286 | 0,347 | +0,061 |
| Tanı | 0,348 | 0,348 | 0,000 |
| **Genel** | **0,347** | **0,369** | **+0,022** |

Tablo 7: Kâhin deneyi, DENTEX val (50 görüntü). Kaynak: `results/dentex_hata/kahin_deneyi.csv`

Gerçek diş kutuları genel skoru yalnızca 0,022 artırdı; artışın tamamı numara düzeyinde. Tanı düzeyi değişmiyor, çünkü
tanı kutuları aynı. **Sonuç: sistemin asıl sınırlaması tanı bulucudadır**, diş bulucunun payı küçüktür.

Bu artış bir üst sınırdır: val setinde gerçek diş kutusu yalnızca tanılı dişler için vardır. Kâhin deneyinde aday diş sayısı
az olduğu için eşleşme gerçekte olduğundan kolaydır.

#### 4.8.3 Hata türleri

| Doğru | Doğru diş, yanlış tanı | Doğru tanı, yanlış numara | İkisi de yanlış | Yanlış alarm | Kaçırılan |
|---|---|---|---|---|---|
| 94 | 11 | 3 | 2 | 64 | 72 |

Tablo 8: Rapor eşiğinde (0,35) hata türleri, DENTEX val (50 görüntü, 182 kutu). Kaynak: `results/dentex_hata/hata_turleri_val.csv`

Numara hatası yalnızca 5 bulguda (3 + 2) var. Hataların büyük çoğunluğu yanlış alarm (64) ve kaçırılan bulgudur (72); kâhin
deneyiyle aynı sonucu gösterir.

#### 4.8.4 DENTEX test skoru

Dondurulan ağırlıklar ve eşiklerle akış DENTEX test setinde bir kez çalıştırıldı (K6-F, bölüm 5). Test setinin 86 görüntüsü
eğitim setiyle aynı olduğu için çıkarıldı; 164 görüntü kaldı. Açık test etiketlerinde derin çürük yoktur; ekip kararıyla
(karar A) yalnızca karşılığı olan üç tanı (çürük, periapikal lezyon, gömülü diş) değerlendirildi, derin çürük puanlanmadı.

| Düzey | Val AP | Val AP50 | Test AP | Test AP50 |
|---|---|---|---|---|
| Kadran | 0,406 | 0,623 | 0,397 | 0,595 |
| Numara | 0,286 | 0,451 | 0,227 | 0,328 |
| Tanı | 0,348 | 0,543 | 0,374 | 0,551 |
| **Genel (üçünün ortalaması)** | **0,347** | **0,539** | **0,333** | **0,491** |

Tablo 9: Uçtan uca DENTEX skoru, val (50 görüntü) ve test (164 görüntü), son işlemli koşu, aynı değerlendirme kodu.
Kaynak: test `results/dentex_test/sonuclar.csv` (`kosu` = son_islemli); val `results/dentex_test/kosu_kaydi.md` (prova, 2026-12-13). Val sütunu K6'nın test koduyla yapılan provadandır; 8.1'deki
kâhin deneyi koşusundan son basamakta farklıdır (numara AP50 0,451 / 0,456, genel 0,539 / 0,540).

| Sınıf (rapor eşiği 0,35, IoU ≥ 0,5) | Val duyarlılık | Test duyarlılık |
|---|---|---|
| çürük | 44/101 (0,436) | 152/479 (0,317) |
| derin çürük | 15/32 (0,469) | etiket yok |
| periapikal lezyon | 4/9 (0,444) | 10/53 (0,189) |
| gömülü diş | 36/40 (0,900) | 150/168 (0,893) |

Tablo 10: Sınıf başına duyarlılık, val ve test. Kaynak: test `results/dentex_test/sonuclar.csv` (`duzey` = Duyarlilik);
val `results/dentex_test/kosu_kaydi.md` (prova)

Genel AP50 val'den teste 0,539'dan 0,491'e indi. Düşüş en çok numara düzeyinde (0,451 → 0,328). Tanı düzeyi düşmedi
(0,543 → 0,551), ama iki değer doğrudan karşılaştırılamaz: val'de dört, testte üç tanı değerlendirildi ve en zor
sınıflardan biri (derin çürük) testte yok. İki set aynı koşula getirilince genel fark 0,009'a iner (4.8.6). Gömülü diş duyarlılığı testte de korundu (0,893). Çürükte duyarlılık 0,436'dan
0,317'ye, periapikal lezyonda 0,444'ten 0,189'a indi. Val'deki periapikal lezyon sayısı 9 kutuya dayandığı için bu sınıfın
tarafsız ölçümü testteki 53 kutudur.

#### 4.8.5 Test setinde hata türleri

| Doğru | Doğru diş, yanlış tanı | Doğru tanı, yanlış numara | İkisi de yanlış | Yanlış alarm | Kaçırılan |
|---|---|---|---|---|---|
| 295 | 26 | 12 | 3 | 218 | 364 |

Tablo 11: Rapor eşiğinde (0,35) hata türleri, DENTEX test (164 görüntü, son işlemli raporlar, 700 gerçek kutu). Kaynak:
`results/dentex_hata/hata_turleri_test.csv` (`src/report/hata_dentex.py`; eşleşme kuralı val tablosuyla aynı)

Val'deki tablo testte de aynı resmi veriyor: eşleşen 336 bulgunun yalnızca 15'inde (12 + 3) numara yanlış. Hataların büyük
çoğunluğu kaçırılan (364) ve yanlış alarmdır (218). Sınıflara bölünce:

- **Kaçırılanların 320'si çürük.** Testteki 479 çürük kutusunun 140'ı tanısı ve numarasıyla doğru bulundu. Periapikal
  lezyonda 53 kutunun 30'u, gömülü dişte 168 kutunun 14'ü kaçırıldı.
- **66 derin çürük bulgusu hata sayıldı** (49 yanlış alarm, 14 doğru diş/yanlış tanı, 3 ikisi de yanlış), çünkü testte bu
  sınıfın etiketi yok. 14'ünde aynı dişin gerçek etiketi çürüktür; açık test etiketlerinde derin çürük ayrı bir sınıf
  olmadığı için bu bulguların bir kısmı model hatası değil, etiket şeması farkı olabilir. Bu ayrım bu çalışmada yapılmadı.
- Yanlış alarmların 146'sı çürük, 17'si gömülü diş, 6'sı periapikal lezyon.

Şekil 5: Test setinde hata türü başına örnekler (yeşil = gerçek, kırmızı = tahmin; her türden en çok 5, "ikisi de yanlış"
için 3). Kaynak: `results/dentex_hata/ornekler_test/`. Görseller DENTEX'ten türetilmiştir (Hamamci ve ark., 2023;
CC BY-NC-SA 4.0).

#### 4.8.6 Val → test düşüşünün kaynağı

Eşleşen bulgularda numara hatası az olduğu için (4.8.5) numara düzeyindeki düşüş yanlış FDI atamasından gelmiyor. İki
kaynak ölçüldü (`src/report/numara_dusus.py`; değerlendirme `src.eval` ile aynı, val raporları dondurulmuş ağırlıklarla
yeniden üretildi ve K6 provasıyla aynı skoru verdi). Bu analiz test sonucu görüldükten sonra yapıldı; hiçbir ayar değişmedi.

**1. Etiket şeması asimetrisi.** Testte derin çürük etiketi yok. Tanı düzeyinde değerlendirme, etiketi olmayan sınıfı
hesaptan çıkarır; o sınıftaki tahminler ne doğru ne yanlış sayılır. Kadran ve numara düzeyinde ise aynı tahminler kendi
kadran ve numara sınıfında sayılır ve eşleşecek gerçek kutu olmadığı için çoğu yanlış alarm olur (testte 5.135 tahminin
561'i derin çürük). Val bu koşula getirilince (derin çürük etiketleri silinip tahminler bırakılınca) aynı örüntü val'de de
çıkıyor:

| Koşu | Kadran | Numara | Tanı | Genel |
|---|---|---|---|---|
| Val, resmî (dört tanı) | 0,623 | 0,451 | 0,543 | 0,539 |
| Val, derin çürük etiketi yok (testteki gibi) | 0,520 | 0,379 | 0,559 | 0,486 |
| Val, derin çürük dışarıda (etiket ve tahmin) | 0,565 | 0,416 | 0,559 | 0,514 |
| Test, resmî | 0,595 | 0,328 | 0,551 | 0,491 |
| Test, derin çürük dışarıda (tahmin) | 0,614 | 0,348 | 0,551 | 0,504 |

Tablo 12: AP50, val (50 görüntü) ve test (164 görüntü), son işlemli. Kaynak: `results/dentex_hata/numara_dusus.csv`

Val'i testteki etiket şemasına getirmek tek başına genel AP50'yi 0,539'dan 0,486'ya, numarayı 0,451'den 0,379'a indiriyor.
İki set aynı koşulda (derin çürük her ikisinde de dışarıda) karşılaştırılınca genel AP50 0,514 ve 0,504'tür; fark 0,009.
Kadran testte daha yüksek, tanı neredeyse aynı (0,559 / 0,551). **Resmî val ve test skorları arasındaki farkın büyük kısmı
modelden değil, iki setin etiket şemasından gelir.**

**2. Az kutulu numaralar.** Aynı koşulda bile numara düzeyinde 0,068'lik fark kalıyor (0,416 → 0,348). Numara AP'si sekiz
numaranın ağırlıksız ortalamasıdır; ön dişlerde tanılı kutu azdır:

| Numara (kadran içi) | Val gerçek kutu | Val AP50 | Test gerçek kutu | Test AP50 |
|---|---|---|---|---|
| 1 | 3 | 0,681 | 19 | 0,090 |
| 2 | 4 | 0,212 | 16 | 0,303 |
| 3 | 2 | 0,103 | 18 | 0,084 |
| 4 | 8 | 0,327 | 41 | 0,184 |
| 5 | 12 | 0,231 | 74 | 0,378 |
| 6 | 42 | 0,572 | 182 | 0,527 |
| 7 | 29 | 0,459 | 124 | 0,382 |
| 8 | 50 | 0,743 | 226 | 0,836 |

Tablo 13: Numara başına AP50, derin çürük dışarıda, val ve test. Kaynak: `results/dentex_hata/numara_basi.csv`

Kutusu çok olan 6, 7 ve 8 numaralarda val ve test yakındır. Kalan fark daha çok val'de 2–8 kutuya dayanan 1, 3 ve 4
numaralardan gelir: val'deki 1 numaranın 0,681'i üç kutudan hesaplanmıştır, testte aynı numara 19 kutuyla 0,090'dır. Bu
numaraların val skoru güvenilir değildi; tarafsız değer testteki değerdir. Ön dişlerde numara skorunun düşük olmasının
nedeni (diş bulucu mu, birleştirme mi) bu çalışmada ayrılmadı.

### 4.9 Dental rapor

Her röntgen için bir JSON dosyası ve bir görsel yazılır (`src/report/rapor.py`). JSON yazılmadan önce şema denetiminden
geçer (`src/report/sema.py`): tanı adı dört sınıftan biri, FDI numarası 11–48 arasında geçerli bir diş, kutu görüntü sınırları
içinde olmalıdır. Hatalı rapor dosyaya hiç yazılmaz.

Akışın bütünü (`src/pipeline.py`, K6) 5 val görüntüsünde çalıştırıldı; 5 raporun hepsi şema denetiminden geçti (K3-D4).

Şekil 6: Örnek dental rapor (val_0, 5 bulgu). Kaynak: `results/tani_bulucu/ornek_rapor_val_0.jpg`,
`results/tani_bulucu/ornek_rapor_val_0.json`

Örnekte her kutunun üstünde "FDI numarası · tanı · güven" yazar (ör. "47 · çürük · 0,69"). Raporlar bir araştırma prototipinin
çıktısıdır; klinik tanı yerine kullanılamaz.

## 5. Altyapı, uçtan uca akış ve DENTEX değerlendirmesi

### 5.1 Amaç

Bu bölüm üç şeyi anlatır: iki modelin (diş bulucu ve tanı bulucu) tek akışta nasıl çalıştırıldığını, DENTEX sonuçlarının hangi ölçütle hesaplandığını ve test setinin nasıl, kaç kez kullanıldığını. Modellerin eğitimi ve eşik seçimi ilgili bölümlerdedir (bölüm 3 ve 4). Dış test ve göz analizi bölüm 6 ve 8'dedir.

### 5.2 Uçtan uca akış

Akış tek bir fonksiyondur: `calistir()` (`src/pipeline.py`, arayüz S7). Bir panoramik röntgen için sırayla şunlar çalışır:

1. **Diş bulucu** (K2) 32 FDI sınıfında diş kutusu üretir; `agnostic_nms=True` ile aynı dişe iki numara verilmesi engellenir.
2. **Son işlem** (K2) kural tabanlı olarak numara çakışmalarını düzeltir.
3. **Tanı bulucu** (K3) dört tanı için kutu üretir.
4. **Birleştirme** (K3) her tanı kutusunu en yüksek IoU'ya sahip diş kutusuna bağlar. IoU 0,3'ün altındaysa en yakın merkez kullanılır ve bulgu `dusuk_guven` işaretlenir.
5. **Dental rapor** (K3) görüntü başına bir JSON (arayüz S6) ve bir görsel yazar.

K6 bu adımların içini değiştirmez, yalnızca sırayla çağırır. Aynı akış hem DENTEX testinde hem Tufts dış testinde (K4) kullanıldı; iki veri setinde de ağırlıklar ve eşikler aynıdır.

**İki ayrı güven eşiği** vardır ve karıştırılmaz: AP hesabı için `conf_ap = 0,001`, dental rapora girecek bulgular için `conf_rapor = 0,35`. Rapor eşiğiyle üretilmiş çıktıdan AP hesaplamak değeri düşürür. Eşikler DENTEX doğrulama setinde seçildi: diş bulucu için 63 görüntü (1.821 diş kutusu), tanı bulucu için 50 görüntü (182 kutu). Test setine bakılarak değiştirilmedi.

Kaynak: `configs/esik_dis.yaml`, `configs/esik_tani.yaml`.

**Doğrulama.** Akış için `tests/test_pipeline.py`, değerlendirme kodu için `tests/test_eval.py` yazıldı (sentetik ve sahte tahminlerle). Ortak yardımcılar (FDI ↔ sınıf dönüşümü, deney kaydı) tek kaynaktan gelir: `src/common/`.

### 5.3 DENTEX değerlendirmesi

#### 5.3.1 Ölçütler

DENTEX değerlendirmesi üç düzeyde yapılır (Hamamci ve ark., 2023): **kadran**, **numara** (kadran içindeki diş) ve **tanı**. Her düzey için COCO tanımıyla (Lin ve ark., 2014) AP (IoU 0,50:0,95), AP50, AP75 ve AR (görüntü başına en çok 100 tespit) hesaplanır. "Toplu" satırı üç düzeyin ortalamasıdır.

Resmi değerlendirme betiği Docker konteynerine bağlıdır. Bizim `src/eval/dentex_eval.py` aynı hesabı konteynersiz yapar. İki kodun eşdeğerliği **kod okunarak** karşılaştırıldı; resmi betik çalıştırılıp iki çıktı sayısal olarak karşılaştırılmadı. Bu yüzden skorlar aşağıda "yaklaşık" etiketiyle yorumlanır (§5.5.3).

#### 5.3.2 Sınıf başına duyarlılık

AP sınıf başına değil düzey başınadır. Sınıf başına sonucu görmek için ayrıca duyarlılık hesaplandı, rapor eşiği (`conf_rapor = 0,35`) ve üstündeki bulgularla ve iki kuralla:

- **IoU ≥ 0,5:** gerçek kutuyla bire bir eşleşme.
- **Değiyor:** tahmin kutusu ile gerçek kutu en az bir ortak piksel paylaşır. Tufts'ta ana ölçüt budur (karar D-09), çünkü DENTEX kutusu dişin tamamını çevreler, Tufts maskesi yalnızca lezyonu. DENTEX'ten Tufts'a düşüşü aynı kuralla kıyaslayabilmek için DENTEX testinde de bu ölçüt hesaplandı (düşüş karşılaştırması bölüm 6'dadır).

### 5.4 Test protokolü

DENTEX test setine **yalnızca bir kez** bakıldı (karar D-08), 15 Aralık 2026'da, dondurulmuş ağırlıklarla.

| Adım | Ne yapıldı |
|---|---|
| Ağırlık | Her iki `.pt` dosyasının MD5'i koşudan önce kaydedilenle karşılaştırıldı; eşleşti. |
| Eşikler | `configs/esik_dis.yaml` ve `configs/esik_tani.yaml` `main`'de commit'liydi (son değişiklik 12 Aralık); koşudan sonra değişmedi. |
| Görüntüler | Açık test klasöründe 250 görüntü var. 86'sı eğitim setleriyle birebir aynı olduğu için (sızıntı kontrolü, bölüm 2) çıkarıldı; **164 görüntü** değerlendirildi. |
| Koşu | Çıkarım bir kez yapıldı; "son işlemli" ve "son işlemsiz" iki rapor kümesi aynı tahminlerden üretildi. Toplam 5.135 bulgu. |
| Tekrar | Yapılmadı. Test sonucuna bakılarak eşik, ağırlık ya da ölçüt değiştirilmedi. |

Kaynak: `results/dentex_test/kosu_kaydi.md`, `results/dentex_test/kosu.log`, `results/veri/sizinti_notu.md`.

**Etiket sorunu ve ekip kararı.** Herkese açık test etiketleri yarışmanın etiketleri değildir: LabelMe biçimindedir, "derin çürük" sınıfı yoktur ve karşılığı olmayan sınıflar vardır (ör. kanal, küretaj). Yarışmanın COCO biçimli test etiketi bulunamadı. Ekip testten önce şunu kararlaştırdı (15 Aralık 2026): yalnızca karşılığı olan üç tanı (çürük, periapikal lezyon, gömülü diş) değerlendirilir; "küretaj" gibi sınıflardaki tahminler yanlış alarm sayılır; "derin çürük" puanlanmaz. Bu son nokta yalnız tanı düzeyi için geçerlidir: kadran ve numara düzeyinde derin çürük tahminleri kendi kadran ve numara sınıfında sayılır ve eşleşecek gerçek kutu olmadığı için çoğu yanlış alarm olur (bölüm 4, val → test düşüşünün kaynağı). Karar test sonucu görüldükten sonra değiştirilmedi.

### 5.5 Sonuçlar

Bütün sonuçlar DENTEX test, 164 görüntüdür.

#### 5.5.1 Üç düzeyde AP

**Tablo 14.** DENTEX test (164 görüntü): düzey başına AP ölçütleri.

| Düzey | Koşu | AP | AP50 | AP75 | AR |
|---|---|---|---|---|---|
| Kadran | son işlemli | 0,397 | 0,595 | 0,470 | 0,722 |
| Kadran | son işlemsiz | 0,397 | 0,595 | 0,470 | 0,722 |
| Numara | son işlemli | 0,227 | 0,328 | 0,275 | 0,583 |
| Numara | son işlemsiz | 0,234 | 0,335 | 0,284 | 0,598 |
| Tanı | son işlemli | 0,374 | 0,551 | 0,456 | 0,632 |
| Tanı | son işlemsiz | 0,374 | 0,551 | 0,456 | 0,632 |
| Toplu | son işlemli | 0,333 | 0,491 | 0,401 | 0,646 |
| Toplu | son işlemsiz | 0,335 | 0,494 | 0,404 | 0,651 |

Kaynak: `results/dentex_test/sonuclar.csv` (`bolme = test`, `duzey` = Quadrant / Enumeration / Diagnosis / Aggregates).

Kadran ve tanı düzeyinde son işlem hiçbir şeyi değiştirmez; yalnızca numara düzeyini etkiler. Numarada son işlemli koşu son işlemsizden **biraz daha düşük** çıktı (AP50 0,328 ve 0,335). Yani son işlem testte de net bir katkı vermedi; doğrulama setindeki bulguyla aynı yöndedir (8 düzeltme, 24 bozma; `results/dis_bulucu/son_islem_etkisi.csv`). Fark küçüktür ve tek bir test koşusundan geldiği için güven aralığı verilmedi.

#### 5.5.2 Sınıf başına duyarlılık

**Tablo 15.** DENTEX test (164 görüntü): sınıf başına duyarlılık, `conf_rapor = 0,35` ve üstü bulgularla. Son işlemli ve son işlemsiz koşularda değerler aynıdır.

| Tanı | Gerçek kutu | IoU ≥ 0,5 | Değiyor |
|---|---|---|---|
| Çürük | 479 | 0,317 (152) | 0,551 (264) |
| Derin çürük | 0 | — | — |
| Periapikal lezyon | 53 | 0,189 (10) | 0,226 (12) |
| Gömülü diş | 168 | 0,893 (150) | 0,899 (151) |

Parantez içi yakalanan kutu sayısıdır. Kaynak: `results/dentex_test/sonuclar.csv` (`duzey` = Duyarlilik / DuyarlilikDegiyor).

Gömülü diş büyük farkla en iyi sınıftır. Periapikal lezyon, hangi kuralla bakılırsa bakılsın beşte birine yakın yakalanır; çürükte iki kural arasındaki fark büyüktür (0,317 ve 0,551): bire bir IoU ≥ 0,5 eşleşmesi ile "değiyor" kuralı arasındaki bu fark, çürük tahminlerinin çoğunun gerçek kutuyla kısmen örtüştüğünü ama yeterli IoU'ya ulaşmadığını gösterir; nedeni (kutu boyutu vb.) ayrıca incelenmedi. Derin çürük açık test etiketlerinde bulunmadığı için bu sınıf için DENTEX testinde duyarlılık hesaplanamadı.

#### 5.5.3 Yarışma sonuçlarıyla kıyas (yaklaşık)

Yarışmanın düzenleyicilerinin makalesindeki Tablo II (Hamamci ve ark., 2023, arXiv:2305.19112v2) ile bizim skorlar yan yana verilebilir, ama **doğrudan kıyaslanamaz**:

| | Yarışma | Bizim koşu |
|---|---|---|
| Görüntü | 250 (gizli test) | 164 |
| Tanı sınıfları | dört (derin çürük dahil) | üç (derin çürük yok) |
| Etiket | düzenleyicilerin test etiketi | herkese açık LabelMe etiketi |
| Değerlendirme kodu | resmi konteyner | eşdeğeri, kod okunarak karşılaştırıldı |

**Tablo 16.** AP50: yarışma temel modeli (HierarchicalDet) ve bu çalışma (son işlemli koşu).

| Düzey | HierarchicalDet | Bu çalışma (yaklaşık) |
|---|---|---|
| Kadran | 0,651 | 0,595 |
| Numara | 0,476 | 0,328 |
| Tanı | 0,602 | 0,551 |

Kaynak: bu çalışma için `results/dentex_test/sonuclar.csv`; yarışma için `results/dentex_test/yarisma_kiyasi.md` (makale Tablo II'den aktarıldı, 2026-12-15'te makale sayfasıyla karşılaştırıldı).

Sayılar yan yana okunabilir: bu çalışmada numara düzeyi temel modelin belirgin altında, tanı düzeyi ise yakındır (AP 0,374 ve 0,376). Ancak test kümeleri, etiketler ve sınıf listeleri farklı olduğundan "yarışmada şu sıraya girerdik" biçiminde bir sonuç çıkarılmaz. Makale Tablo II'de yalnızca altı katılımcı takımı gösterir; diğer takımların skorları bilinmiyor.

### 5.6 Yorum

- **Numara düzeyi en düşük skoru veriyor.** Numara düzeyinde AP50 (0,328) kadran düzeyinin (0,595) belirgin altındadır. Bu fark esas olarak yanlış FDI atamasından gelmiyor: rapor eşiğinde eşleşen 336 bulgunun 15'inde numara yanlış. Düşüşün bir kısmı testte etiketi olmayan derin çürük tahminlerinden kaynaklanıyor (bunlar dışarıda bırakılınca numara AP50 0,348); ayrıca az kutulu numaraların AP'si ortalamayı etkiliyor (bölüm 4, hata türleri ve val → test düşüşünün kaynağı; `results/dentex_hata/hata_turleri_test.csv`, `numara_dusus.csv`). Bu analiz test sonucu görüldükten sonra yapıldı; hiçbir ayar değişmedi.
- **Sınıflar arasında büyük fark var.** Gömülü diş neredeyse tamamen bulunurken periapikal lezyonların yalnızca beşte biri yakalandı. Tufts'ta da periapikal lezyon duyarlılığı düşüktü (bölüm 6); iki veri setinde aynı zayıf sınıf çıkması, sorunun yalnızca veri kaymasından gelmediğini düşündürür. Bu bir nedensel iddia değildir; sınıf başına eğitim örneği sayısı ve kutu boyutuyla ilişkisi ayrıca incelenmedi.
- **Son işlem testte de yarar sağlamadı.** Eklenmesi gerekçeli bir tasarım kararıydı (D-05) ve sonuç iki ayrı sette aynı yönde çıktı.

### 5.7 Altyapı özeti

| Bileşen | Ne işe yarıyor | Nerede |
|---|---|---|
| Ortak modül | FDI ↔ sınıf dönüşümü, sabitler, Drive yolları, deney kaydı | `src/common/` |
| Uçtan uca akış | Diş bulucu → son işlem → tanı bulucu → birleştirme → dental rapor | `src/pipeline.py` |
| DENTEX değerlendirme | Kadran, numara, tanı AP ve sınıf başına duyarlılık | `src/eval/` |
| Deney kaydı | Kişi başına ayrı CSV, tek dosyada birleştirilmiş | `results/deneyler/`, `results/deneyler.csv` |
| Tekrarlanabilirlik | Sabit sürümler, `seed = 42`, `fliplr = 0` | `requirements.txt`, `README.md` |

Eğitim ve çıkarım Google Colab'da yapıldı. Veri ve ağırlıklar depoda değil Drive'dadır; ağırlıkların MD5'i `results/dis_bulucu/final_agirlik.md` ve `results/tani_bulucu/final_agirlik.md` dosyalarındadır.

## 6. Tufts Dental Database'de dış test

### 6.1 Amaç

DENTEX üzerinde eğitilen model, eğitimde hiç görmediği ve başka bir kurumdan gelen panoramik röntgenlerde de çalışıyor mu? Bu soruyu Tufts Dental Database (Panetta ve ark., 2022) ile sınadık. Model Tufts'ta **yeniden eğitilmedi ve hiçbir ayarı değiştirilmedi**. Eşikler ve ağırlıklar DENTEX doğrulama setinde seçilip donduruldu. Tufts sonuçlarına bakılarak hiçbir şey değiştirilmedi.

### 6.2 Veri

Tufts Dental Database 1000 panoramik röntgen içerir. Bütün röntgenler 1615 × 840 pikseldir; DENTEX röntgenlerinin genişliği ise 1976–3139 piksel arasındadır. Her röntgen için şu veriler vardır:

**Tablo 17.** Tufts Dental Database'deki veriler ve bu çalışmadaki kullanımları (Tufts, 1000 görüntü).

| Veri | Biçim | Bu çalışmada kullanımı |
|---|---|---|
| Uzman anormallik etiketi | Poligon (JSON) ve ikili maske | Dış testin gerçek etiketi |
| Öğrenci anormallik etiketi | Aynı yapıda | Göz analizinde uzman–öğrenci kıyası (K5) |
| Numaralı diş poligonları | JSON, Evrensel numaralandırma sistemi | Diş kimliği, sağlıklı diş grubu, numaralandırma doğruluğu |
| Uzman ve öğrenci göz haritası | Gri tonlu ısı haritası (JPEG) | Göz analizi (K5) |
| Açıklama metni | Serbest metin | Yalnız kategori eşlemesinin gerekçesinde |

Kaynak: `docs/TUFTS_VERI_YAPISI.md` §3, §5–§8.

Uzman anormallikleri **lezyonun konumuna** göre dört kategoride etiketlemiştir:

**Tablo 18.** Uzman etiketlerinin kategorilere dağılımı (Tufts, 1000 görüntü).

| Tufts kategorisi | Nesne | Görüntü |
|---|---|---|
| Normal (anormallik yok) | — | 660 |
| Periapikal (kök ucu çevresi) | 217 | 210 |
| Dişten kaynaklanmayan | 105 | 100 |
| Perikoronal (diş tacı çevresi) | 48 | 46 |
| Kökler arası | 4 | 4 |

Kaynak: `docs/TUFTS_VERI_YAPISI.md` §6.

Tufts'ta **çürük ve derin çürük etiketi yoktur**. Açıklama metinleri de bu eksikliği kapatmıyor: 1000 uzman açıklamasının yalnızca 6'sında çürük geçiyor ve normal etiketli 660 görüntünün hiçbirinde geçmiyor. Yani açıklamalar bütün dişleri taramıyor, yalnızca işaretlenen lezyonu anlatıyor.

Diş numaraları FDI sisteminde değil, Evrensel sistemde verilmiştir (kalıcı dişler 1–32, süt dişleri A–T). Kalıcı dişler FDI'ye çevrildi. Süt dişleri (746 etiket) DENTEX'te bulunmadığı için değerlendirme dışında tutuldu.

### 6.3 Verinin okunması ve doğrulanması

Bütün ekip Tufts'u tek bir okuma modülünden (`src/tufts/yukle.py`) okur. Böylece aynı düzeltmeler her analizde aynı şekilde uygulanır. Verideki üç sorun şöyle çözüldü:

- **Diş kutuları bozuk.** 26.005 diş kutusunun 117'si nokta büyüklüğündedir. Kutular bu yüzden kutu alanından değil, diş poligonlarından yeniden hesaplandı. Poligonu da çok küçük olan 6 diş atıldı; kalan diş sayısı 25.999.
- **Kutu koordinatlarının sırası farklı.** Tufts kutuları `[y1, x1, y2, x2]` sırasındadır. Bu sıra 5 röntgen üzerinde çizilerek doğrulandı.
- **Bir maske dosyası boş.** Görüntü 449'un maske dosyası boştur, poligonu ise geçerlidir. Bu yüzden anormallik maskeleri maske görüntülerinden değil, poligonlardan üretildi. Poligonla maskenin ikisinin de bulunduğu görüntülerde örtüşme (kesişim / birleşim) ortanca 1,0'dır.

Göz haritaları röntgenle aynı boyuttadır. Haritaların negatif değerleri sıfırlandı ve her harita toplamı 1 olacak şekilde ölçeklendi. Hizalama kontrolü: Anormallik içeren 339 görüntüde göz yoğunluğunun lezyona düşen payı, lezyonun alan payının ortanca 9,9 katıdır.

### 6.4 Kategori eşlemesi

Model DENTEX'in dört tanısını öğrendi; Tufts ise konuma göre etiketlenmiş. Her Tufts kategorisinin hangi tanıyla karşılaştırılacağı sonuçlar görülmeden önce sabitlendi (`configs/kategori_esleme.yaml`).

**Tablo 19.** Tufts kategorilerinin DENTEX tanılarıyla eşlemesi (Tufts, 1000 görüntü).

| Tufts kategorisi | DENTEX tanısı | Analizdeki yeri | Gerekçe |
|---|---|---|---|
| Periapikal | periapikal lezyon | **ana** | İki tanım aynı lezyonu anlatıyor. |
| Perikoronal | gömülü diş | **keşif** | İki etiket ilişkili ama eşdeğer değil. Perikoronal görüntülerin %50'sinin açıklamasında gömülü ya da sürmemiş diş geçiyor; öteki görüntülerde bu oran %1,4. Ancak Tufts lezyonsuz gömülü dişleri hiç etiketlememiş. |
| Dişten kaynaklanmayan | — | dışarıda | DENTEX'te karşılığı yok. |
| Kökler arası | — | dışarıda | DENTEX'te ayrı bir tanı değil; yalnızca 4 örnek var. |

Kaynak: `configs/kategori_esleme.yaml`, `docs/KATEGORI_ESLEME.md`.

**Tablo 20.** DENTEX tanılarının Tufts'ta değerlendirilme biçimi (Tufts, 1000 görüntü).

| DENTEX tanısı | Tufts'ta ne olur |
|---|---|
| periapikal lezyon | Duyarlılık hesaplanır (ana ölçüt). |
| gömülü diş | Yalnızca "lezyonlu gömülü diş" keşif analizi olarak, ayrı raporlanır. |
| çürük, derin çürük | **Değerlendirilemez.** Modelin bu tanıları yanlış alarm sayılmaz; yalnızca kaç tane olduğu raporlanır. |

Kaynak: `configs/kategori_esleme.yaml`, `docs/KATEGORI_ESLEME.md`.

### 6.5 Eşleştirme kuralı: "değiyor"

Model bir bulguyu kutu olarak verir; Tufts uzmanı ise lezyonu poligonla işaretler. Model bulgusu şu durumda **doğru** sayılır: tanı kutusu, aynı tanıya eşlenmiş bir Tufts lezyon maskesiyle **en az bir pikselde kesişiyorsa** (karar D-09). Gruplar şöyle tanımlandı:

- **Doğru:** Model bulgusu uygun bir lezyona değiyor.
- **Yanlış alarm:** Model bulgusu hiçbir uygun lezyona değmiyor.
- **Kaçırılan:** Hiçbir model bulgusunun değmediği Tufts lezyonu.
- **Sağlıklı (rastgele):** Hiçbir Tufts anormalliğine değmeyen kalıcı dişlerden, görüntü başına en fazla 2 diş. Seçim sabit tohumla (seed 42) yapıldı.

**Kesişim oranı yerine "değiyor" kuralının seçilme gerekçesi:**

1. **İki kutu aynı şeyi çevrelemiyor.** DENTEX'te tanı kutusu genelde dişin etkilenen bölümünü ya da dişin tamamını içine alır. Tufts maskesi ise yalnızca lezyonun kendisidir. Doğru bir tespitte bile kesişim/birleşim oranı düşük çıkar; 0,5 gibi bir eşik doğru tespitleri kaçırılmış sayar.
2. **Lezyon küçük, diş büyük.** Bir periapikal lezyon kök ucunda küçük bir alandır. Lezyonu kapsayan bir kutunun kesişim oranı, kutu dişi de kapsadığı için yapısal olarak küçüktür.
3. **Ana ölçüt duyarlılıktır.** Soru "lezyon yakalandı mı?"dır; bunun için lezyona değen herhangi bir kutu yeterlidir.

**Kuralın bilinen gevşekliği ve buna karşı alınan önlem:** Panoramik röntgende diş kutuları birbirine biner. Tufts'taki 217 periapikal lezyonun 52'si 1 kalıcı diş kutusuna, 57'si 2'sine, 34'ü 3'üne, 67'si 4 ya da daha fazlasına değiyor; 7'si hiçbir kalıcı diş kutusuna değmiyor. Lezyonun diş kutularıyla örtüşen alanı içinde en çok örtüştüğü kutunun payı ortanca %63; lezyonların %29'unda bu pay yarının altında (Tufts, 1000 görüntü, 210 görüntüde 217 lezyon; kaynak: `docs/TUFTS_VERI_YAPISI.md` §11.7). Bu yüzden model lezyonu komşu dişe atfetse bile "değiyor" kuralına göre doğru sayılabilir. Bunu ölçmek için ikinci, daha katı bir duyarlılık da raporlandı:

- **Katı ölçüt:** Lezyon, ancak onu yakalayan bulgunun dişi lezyonun **en çok örtüştüğü Tufts dişiyse** yakalanmış sayılır.
- Diş kimliği numarayla değil piksel örtüşmesiyle belirlenir. Böylece modelin numaralandırma hatası bu ölçüte karışmaz.

**Kutu ve koordinat ayrıntıları:**
- Değme testi tanı kutusuyla yapılır. Çıktı tablosuna (S9) diş kutusu yazılır; diş bulunamadıysa tanı kutusu yazılır ve diş numarası boş kalır.
- Kaçırılan lezyonun kutusu, lezyonun en çok örtüştüğü kalıcı dişin kutusudur. Lezyon hiçbir kalıcı dişe değmiyorsa lezyonun kendi kutusu kullanılır.
- Koordinatlar orijinal röntgen pikselidir. Kutu, göz analizindeki yuvarlamayla aynı şekilde aşağı/yukarı yuvarlanır ve görüntüye kırpılır.

### 6.6 Yöntemin kendi kendini sınaması

Model sonuçlarından önce, eşleştirme ve ölçüm kodunun doğru çalıştığı Tufts'un kendi gerçek etiketleriyle sınandı. Gerçek etiketler model çıktısı gibi kodun içinden geçirildi.

**Tablo 21.** Eşleştirme ve numaralandırma kodunun gerçek etiketlerle sınanması (Tufts; lezyon sınamaları periapikal ya da perikoronal lezyonlu 250 görüntü, diş numarası sınamaları 1000 görüntü).

| Sınama | Beklenen | Sonuç |
|---|---|---|
| Gerçek etiketten üretilen "rapor" → periapikal duyarlılık | %100 | 217/217 (%100) |
| Aynısı, katı ölçütle | %100 | 217/217 (%100) |
| Gerçek etiket → gömülü diş (keşif modu) | %100 | 48/48 (%100) |
| Bütün kutular görüntünün köşesine kaydırıldığında | %0 | 0/217 (%0) |
| Gerçek diş numaraları → numaralandırma doğruluğu | %100 | 25.254/25.254 kalıcı diş (%100) |
| Sağ ve sol karıştırılmış numaralar → numaralandırma doğruluğu | %0 | %0 (ayna hatası %100) |

Kaynak: `plans/K4.md` K4-D3 (lezyon sınamaları) ve K4-F1 (diş numarası sınamaları) kanıt satırları, 2026-12-02.

Ek gözlemler:
- 10 periapikal lezyon hiçbir kalıcı dişe değmiyor. Bunlar kaçırıldığında diş numarası boş kalır.
- Sağlıklı diş grubu 1000 görüntüde 1934 diş içeriyor.
- Numaralandırma doğruluğu 25.254 kalıcı diş üzerinden ölçülüyor; 745 süt dişi değerlendirme dışında.

### 6.7 Modelin Tufts'ta çalıştırılması

- **Akış:** Her röntgen ekibin uçtan uca akışından (diş bulucu, numaralandırma son işlemi, tanı bulucu, birleştirme, rapor) geçirildi. Röntgenler akışa orijinal dosya baytlarıyla verildi; yeniden kodlama yapılmadı.
- **Parçalı çalıştırma:** İş 100 görüntülük parçalar halinde yürütüldü. Bir parçanın bitmiş sayılması için her rapor şu üç denetimden geçmeli: rapor şemasına uymalı, boyutu röntgenle aynı olmalı ve kendi görüntüsünü göstermeli. Yarıda kalan bir çalıştırma, yalnızca eksik parçalardan devam eder.
- **Ayarların değişmediğinin kanıtı:** Kullanılan ağırlık ve eşik dosyalarının MD5 özetleri çalıştırma kaydına yazıldı ve dondurulmuş dosyalarınkiyle karşılaştırıldı. Farklı ayarlarla devam etmeye çalışmak hata verir.
- **Numaralandırma doğruluğu:** Her Tufts kalıcı dişi, sınırlayıcı kutusu en yüksek kesişim oranını veren model diş kutusuyla birebir eşlendi (eşik 0,5, önceden sabit). Eşlenen dişte model numarasının Tufts numarasıyla aynı olup olmadığına bakıldı.
  - Maske yerine maskenin sınırlayıcı kutusu kullanıldı. Bunun nedeni, diş maskesinin kutusunu yalnızca yaklaşık %73–78 oranında doldurmasıdır; maske ile kutu arasındaki kesişim oranı, kutu kusursuz olsa bile bu kadarla sınırlı kalır.
  - Ayrıca sağ–sol karışması (ör. 36 yerine 26) ayrı sayıldı.

### 6.8 Sonuçlar

Model, 13 Aralık 2026'da dondurulmuş ağırlık ve eşik dosyalarıyla 1000 Tufts röntgeninin tamamında çalıştırıldı. 1000 raporun hepsi denetimlerden geçti. Çalıştırma kaydındaki MD5 özetleri dondurulmuş dosyalarınkiyle aynı. Bu bölümdeki bütün sayılar `results/tufts/` altındaki CSV dosyalarından alındı. Güven aralıkları %95 Wilson aralığıdır.

#### 6.8.1 Periapikal lezyon duyarlılığı

**Tablo 22.** Periapikal lezyon duyarlılığı (Tufts, 1000 görüntü; 210 görüntüde 217 lezyon).

| Ölçüt | Yakalanan / lezyon | Duyarlılık | %95 güven aralığı |
|---|---|---|---|
| "Değiyor" kuralı (ana ölçüt) | 46 / 217 | **0,212** | 0,163 – 0,271 |
| Katı ölçüt (doğru diş) | 30 / 217 | 0,138 | 0,099 – 0,190 |

Kaynak: `results/tufts/duyarlilik.csv`, `results/tufts/duyarlilik_kati.csv`; güven aralıkları bu sayılardan hesaplandı.

- **Lezyonların beşte biri yakalandı.** 217 periapikal lezyonun 171'ine hiçbir model bulgusu değmedi.
- **Görüntü düzeyinde de sonuç aynı.** Periapikal lezyonlu 210 röntgenin 46'sında en az bir lezyon yakalandı; 164'ünde hiçbiri yakalanmadı. Röntgen başına lezyon sayısı neredeyse 1 olduğundan (217 / 210), aynı röntgendeki lezyonların birbirine bağımlı olması aralığı belirgin biçimde değiştirmez.
- **Yakalananların üçte biri komşu dişe atfedildi.** Katı ölçüt "değiyor" kuralından 16 lezyon daha az sayıyor. Bu 16 lezyonda model bulgusu lezyona değiyor, ama bulgunun dişi lezyonun en çok örtüştüğü diş değil.
- **Kaçırılan 10 lezyon hiçbir kalıcı dişe değmiyor.** Bunların satırlarında diş numarası boş (§6.6).
- **Kaçırılan lezyonlara gözle bakış (keşif).** 171 kaçırılan lezyondan seed 42 ile rastgele seçilen 5'i, uzman açıklamalarıyla birlikte incelendi. Bu inceleme uzman olmayan bir göz tarafından yapıldı; görseller depo dışında. Beşinin hiçbiri sağlam bir dişin kök ucunda tipik, sınırları belirgin bir radyolüsensi değildi:
  - İkisi diş eksik bölgede kök artıkları çevresindeydi; biri sinüs tabanıyla üst üste biniyordu.
  - Biri yaygın sklerozan osteit, biri yalnızca kök ucundaki periodontal aralığın genişlemesiydi.
  - Biri de uzman açıklamasına göre gömülü bir kesici dişe ait gelişimsel bir radyoopasiteydi.

  Örnek küçük olduğu için bu gözlem bütün kaçırılanlara genellenemez.

Modelin periapikal lezyon bulguları da şöyle:

**Tablo 23.** Modelin periapikal lezyon bulguları (Tufts, 1000 görüntü).

| Model bulgusu | Sayı | Röntgen | Ortanca güven |
|---|---|---|---|
| Bir Tufts lezyonuna değen (doğru) | 56 | 46 | 0,651 |
| Hiçbir Tufts lezyonuna değmeyen (yanlış alarm) | 67 | 62 | 0,486 |

Kaynak: `results/tufts/eslesme.csv` (`grup` = dogru ve yanlis_alarm; `goruntu`, `guven` sütunları).

Model 1000 röntgenin yalnızca 104'ünde periapikal lezyon bildirdi. Yanlış alarm veren 62 röntgenin 11'inde periapikal lezyon var, 51'inde yok. Yanlış alarm ana ölçüt değildir, çünkü Tufts uzmanı her lezyonu işaretlemiş olmayabilir (Sınırlılıklar madde 3). Güven farkı yalnızca betimleyicidir. Eşik, Tufts sonucuna bakılarak değiştirilmedi ve değiştirilmeyecek.

#### 6.8.2 DENTEX testi ile karşılaştırma

Karşılaştırma ölçütü, DENTEX test sonucu görülmeden, 13 Aralık 2026'da belirlendi (`docs/BULGULAR.md`, K4 → K6) ve sonuçtan sonra değiştirilmedi. DENTEX testi 15 Aralık 2026'da bir kez koşuldu (K6).

**Tablo 24.** Periapikal lezyon duyarlılığı, iki veri setinde de "değiyor" kuralıyla (DENTEX test, 164 görüntü; Tufts, 1000 görüntü).

| Veri seti | Yakalanan / lezyon | Duyarlılık | %95 güven aralığı |
|---|---|---|---|
| DENTEX test | 12 / 53 | 0,226 | 0,135 – 0,355 |
| Tufts | 46 / 217 | 0,212 | 0,163 – 0,271 |
| Fark (DENTEX − Tufts) | — | **0,014** | −0,095 – 0,152 |

Kaynak: `results/tufts/dusus.csv` (`karsilastirma` = ana); girdileri `results/dentex_test/sonuclar.csv` (`DuyarlilikDegiyor`) ve `results/tufts/duyarlilik.csv`. Oranların aralığı Wilson, farkın aralığı Newcombe yöntemiyle hesaplandı (`src/tufts/dusus.py`).

- **Tufts'ta belirgin bir düşüş gösterilemedi.** İki duyarlılık birbirine yakın ve farkın güven aralığı sıfırı içeriyor. Beklenen düşüş (H2) bu veriyle desteklenmedi.
- **Bu, düşüş olmadığının kanıtı değildir.** DENTEX testinde yalnızca 53 periapikal lezyon var. Güven aralığı, duyarlılıkta 0,152'ye varan bir düşüşle de 0,095'e varan bir artışla da uyumlu.
- **Düşük duyarlılık Tufts'a özgü değil.** Model, kendi veri setinin testinde de periapikal lezyonların yalnızca yaklaşık beşte birini yakaladı.

**Tablo 25.** İkincil ölçütlerle periapikal lezyon duyarlılığı (DENTEX test, 164 görüntü; Tufts, 1000 görüntü).

| Veri seti | Ölçüt | Yakalanan / lezyon | Duyarlılık | %95 güven aralığı |
|---|---|---|---|---|
| DENTEX test | Kesişim oranı ≥ 0,5, bire bir | 10 / 53 | 0,189 | 0,106 – 0,314 |
| Tufts | Katı ölçüt (doğru diş) | 30 / 217 | 0,138 | 0,099 – 0,190 |

Kaynak: `results/tufts/dusus.csv` (`karsilastirma` = ikincil).

Bu iki satır farklı kurallarla hesaplandı; bu yüzden aralarındaki fark verilmedi ve yorumlanmadı. Yalnızca her veri setinde sonucun ölçüt seçimine ne kadar bağlı olduğunu gösterirler.

**Ölçütle ilgili notlar:**
- **"Değiyor" kuralı DENTEX'te şöyle uygulandı:** Bir periapikal lezyon kutusu, aynı tanıyı taşıyan ve güveni rapor eşiğinde (0,35) ya da üstünde olan bir model bulgusuyla en az bir pikselde kesişiyorsa yakalanmış sayılır. Sayım kaydedilmiş test raporlarından yapıldı; model yeniden çalıştırılmadı.
- **Neden kesişim oranı değil:** Tufts maskesi yalnızca lezyonu, model kutusu ise dişi çevreler (§6.5). Bu yüzden kesişim oranı Tufts'ta doğru tespitleri de kaçırılmış sayar. İki veri setine aynı kural ancak "değiyor" ile uygulanabilir.
- **Bilinen sınır:** DENTEX'te de "değiyor" kuralı cömert olabilir, çünkü komşu diş kutuları birbirine bindiği için komşu dişe konan bir periapikal bulgu da gerçek kutuya değip yakalanmış sayılabilir.

#### 6.8.3 Keşif analizi: lezyonlu gömülü diş

**Tablo 26.** Keşif analizi: lezyonlu gömülü diş duyarlılığı (Tufts, 1000 görüntü; 46 görüntüde 48 lezyon).

| Ölçüt | Yakalanan / lezyon | Duyarlılık | %95 güven aralığı |
|---|---|---|---|
| Perikoronal lezyona değen "gömülü diş" bulgusu | 40 / 48 | 0,833 | 0,704 – 0,913 |

Kaynak: `results/tufts/kesif_duyarlilik.csv`; güven aralığı bu sayılardan hesaplandı.

Bu sonuç dikkatle okunmalıdır:
- Ölçülen şey gömülü diş tespiti değil; perikoronal lezyonun yanında bir "gömülü diş" bulgusu olup olmadığıdır (§6.4).
- Model 1000 röntgende toplam 1124 gömülü diş bulgusu verdi (`results/tufts/ozet.csv`). Bu kadar çok bulgu varken bir perikoronal lezyona değen bir bulgu çıkması kolaylaşır.
- Tufts lezyonsuz gömülü dişleri etiketlemediği için bu bulguların ne kadarının gerçekten gömülü diş olduğu ölçülemiyor.
- Örnek sayısı küçük (46 röntgende 48 lezyon). Bu sonuç ana sonuç değildir ve hipotez testine girmez.

#### 6.8.4 Değerlendirilemeyen tanılar (çürük, derin çürük)

Model 1000 Tufts röntgeninde 1583 çürük ve 416 derin çürük bulgusu verdi (`results/tufts/ozet.csv`). Tufts'ta çürük etiketi olmadığı için bu bulguların doğru mu yanlış mı olduğu söylenemez. Bunlar yanlış alarm sayılmadı ve duyarlılık satırları boş bırakıldı (`duyarlilik.csv`'de `gercek_bulgu = 0`).

#### 6.8.5 Numaralandırma doğruluğu

Tufts'ta numaralı kalıcı diş bulunan 968 röntgende 25.254 kalıcı diş değerlendirildi.

**Tablo 27.** Diş bulma ve numaralandırma doğruluğu (Tufts, 968 görüntü, 25.254 kalıcı diş).

| Ölçüt | Sayı | Oran |
|---|---|---|
| Model diş kutusuyla eşlenen Tufts dişi (kesişim oranı ≥ 0,5) | 22.408 / 25.254 | %88,7 |
| Eşlenen dişte numara doğru | 20.495 / 22.408 | **%91,5** |
| Eşlenen dişte kadran doğru | 22.351 / 22.408 | %99,7 |
| Sağ–sol karışması (ayna hatası) | 54 / 22.408 | %0,2 |

Kaynak: `results/tufts/numara_dogrulugu.csv`.

Eşlenen dişlerde ortanca kesişim oranı 0,733.

**Tablo 28.** Diş türüne göre bulma ve numaralandırma doğruluğu (Tufts, 968 görüntü, 25.254 kalıcı diş).

| Diş türü | Tufts dişi | Eşlenen | Numara doğru (eşlenenler içinde) |
|---|---|---|---|
| Kesici | 7170 | %87,1 | %95,5 |
| Köpek dişi | 3671 | %84,6 | %94,9 |
| Küçük azı | 6667 | %86,2 | %92,8 |
| Büyük azı | 6268 | %95,3 | %83,0 |
| Yirmi yaş dişi | 1478 | %90,8 | %96,8 |

Kaynak: `results/tufts/numara_dogrulugu.csv` (diş türü `tufts_fdi` sütunundan).

- **Hatalar çoğunlukla bir komşu kaymadır.** Kadranı doğru ama numarası yanlış 1856 dişin 1816'sında (%97,8) model numarası bir yandaki dişin numarası.
- **Büyük azılarda numara doğruluğu en düşük.** Bu dişler en iyi bulunan grup, ama numarası en sık kayan grup da bunlar. En sık iki hata, numarayı bir diş geriye kaydırıyor: 2. büyük azıya yirmi yaş dişinin numarası verilmesi (582 diş) ve 1. büyük azıya 2. büyük azının numarası verilmesi (350 diş).
- **Numaralandırma son işlemi Tufts'ta çoğunlukla zarar verdi.** Son işlemin numarasını değiştirdiği 728 dişte doğruluk %31,0 (226 / 728). Değiştirmediği 21.680 dişte %93,5. Bu bulgu K2'ye bildirildi (`docs/BULGULAR.md`, 2026-12-13); dondurulmuş akış bu sonuca bakılarak değiştirilmedi.

### 6.9 Yorum

**Model periapikal lezyonların iki veri setinde de yalnızca yaklaşık beşte birini yakaladı; Tufts'ta belirgin bir düşüş görülmedi.** Duyarlılık DENTEX testinde 0,226, Tufts'ta 0,212 (§6.8.2). Model Tufts'ta periapikal lezyonu 1000 röntgenin yalnızca 104'ünde bildirdi; yani sorun çok sayıda yanlış bulgu değil, bulgunun çoğu lezyonda hiç üretilmemesi.

Bu sonuç iki noktaya işaret ediyor:
- Zayıflık modelin kendi veri setinde de var. Bu yüzden Tufts'taki düşük duyarlılık yalnızca kurum, cihaz ya da çözünürlük farkıyla açıklanamaz. Olası bir neden eğitimdeki örnek azlığı: DENTEX eğitim setinde periapikal lezyon 158 kutuyla en küçük sınıf (`results/veri/sinif_dagilimi.csv`). Bu çalışmada bu neden ayrıca sınanmadı.
- Benzer duyarlılık, modelin Tufts'a sorunsuz genellendiği anlamına gelmez. Karşılaştırma tek bir tanıyla, az sayıda DENTEX lezyonuyla ve farklı etiketleme kurallarıyla yapıldı (§9.5, madde 5 ve 9).

**Numaralandırma Tufts'ta yüksek doğrulukta.** Model Tufts dişlerinin %88,7'sini buldu ve bulduklarının %91,5'ine doğru numara verdi. DENTEX'te aynı ölçütle hesaplanmış bir sayı olmadığı için bu doğruluğun ne kadar korunduğu söylenemez.

Bu bulgular bir araştırma prototipine aittir; klinik kullanım hakkında bir sonuç çıkarılmamalıdır.

## 7. Dikkat haritaları

### 7.1 EigenCAM Dikkat Haritası ve Katman Seçimi

Uzman göz haritası karşılaştırmasında (Aşama 2) modelin nereye odaklandığını görmek için EigenCAM (Muhammad & Yeasin, 2020) sarmalayıcısı (`src/dikkat/eigencam.py`) geliştirilmiş ve *letterbox* kenar kırpma testleri (`tests/test_dikkat.py`, `3/3`) doğrulanmıştır. `tani_bulucu_h1.pt` ile 10 DENTEX val görüntüsünde 4 aday katman kıyaslanmıştır (`results/dikkat/katman_secimi.md`, `results/dikkat/katman_karsilastirma.png`; görsel DENTEX val_15 röntgenini içerir, Hamamci ve ark., 2023, CC BY-NC-SA 4.0):

- `model.9`: %2,5 kutu içi dikkat (`0,43×` yoğunluk)
- **`model.15` (seçilen):** **%7,0** (`%7,04`) kutu içi dikkat (**`1,31×`** yoğunluk)
- `model.18`: %5,0 (`%4,96`, `0,88×`)
- `model.21`: %4,6 (`%4,63`, `0,77×`, odak alt kenara kaymış)

Kutu içi toplam dikkati en yüksek tutan **`model.15`** (FPN P3) katmanı sabitlenmiştir. Tufts dış test haritalarında (`<KOK>/outputs/dikkat_eigencam_tufts.zip`) gözlenen kenar şeridi üzerine yapılan ek incelemelerde, kare (`1024×1024`) yerine dikdörtgen *letterbox* kullanımının kenar yoğunluğunu düşürmediği (3 örnekte medyan `2,31 → 2,27`), röntgen kenar parlaklığını iç ortalamaya eşitlemenin de şeridi gidermediği (6 örnekte `Spearman r = 0,09`, yalnızca `2/6` düşüş, medyan `1,76 → 1,49`) görülmüştür. Gerçek K2-I haritalarının ilk 100'ünde kenar/alan payının `0,50–2,95` arasında dağılması (`56/100` > `1,5`; `17/100` < `0,8`; medyan `1,64`), bu davranışın sınıf hedeflemeyen EigenCAM ilk ana bileşenindeki işaret belirsizliği ve `model.15` sınır etkisiyle ilişkili olduğunu göstermektedir.

### 7.2 Tufts Hata Analizi Panelleri

Tufts Dental Database (Panetta ve ark., 2022; 1.000 röntgen) üzerinde dondurulmuş modelin hata örüntülerini incelemek için `src/hata_analizi/paneller.py` ve `notebooks/07_hata_analizi.ipynb` ile 4'lü yan yana hata analizi panelleri (1. orijinal röntgen · 2. model tahmini · 3. EigenCAM dikkat · 4. uzman göz haritası) üretilmiştir. `results/tufts/eslesme.csv` (2.228 satır; `yanlis_alarm`: 62, `kacirilan`: 166 görüntü (en az bir kaçırılan satırı olan görüntü); toplam `46/217` periapikal lezyon yakalanmıştır) ve `results/tufts/numara_dogrulugu.csv` (`model_fdi` bulunanlarda yanlış numara içeren 628 görüntü) havuzlarından `seed=42` ile her kategoriden 6'şar olmak üzere toplam **18 örnek** seçilmiştir (`results/hata_analizi/secilen_ornekler.csv`). Tufts lisansı gereği 18 panel ve uzman sesli düşünme özet tablosu yalnızca Drive'da (`<KOK>/outputs/hata_analizi/{yanlis_alarm,kacirilan,yanlis_numara}/<kimlik>.png` ve `ozet_tablo.csv`) tutulmakta, depoya görsel veya ham uzman metni eklenmemektedir.

İncelenen örneklerdeki başlıca örüntüler şunlardır:

- **Yanlış alarmlar (incelenen 6 örnek: `698, 129, 53, 774, 281, 274`):** İncelenen 6 örneğin tamamı `periapikal lezyon` sınıfındadır; 5/6'sı `0,35` rapor eşiğinin belirgin biçimde üzerinde (`0,476–0,648` güven; ör. `774` FDI 31'de `0,648`, `129` FDI 25'te `0,577`), yalnızca 1/6'sı (`281`, FDI 28'de `0,390`) eşiğe yakın üretilmiştir.
- **Kaçırılan bulgular (incelenen 6 örnek: `383, 243, 189, 880, 163, 952`):** İncelenen 6 örneğin tamamı `periapikal lezyon` olup 2/6'sında (`383`, `243`) model görüntüde hiç bulgu üretmemiştir; 4/6'sında (`189, 880, 163, 952`) ise başka dişlerde bulgu üretmesine karşın hedef dişi yakalayamamıştır. İncelenen 6 örneğin 3'ünde (`383`, `163`, `952`) uzman sesli düşünme özetinde aynı diş/bölge periapikal/radyolusensi olarak belirtilmiştir.
- **Yanlış numaralandırma (incelenen 6 örnek: `718, 58, 56, 159, 367, 400`):** İncelenen 6 örneğin 5/6'sında hata aynı kadranda komşu diş (`±1`) kaymasıdır (`718`: `17→18`, `24→25` vb.; `56`: `16→17`, `17→18` vb.; `400`: `46→47`); 1/6'sında (`159`: `43→45`) iki dişlik kayma görülmüş, ayna veya kadran hatasına rastlanmamıştır. Bu 6 örneğin 3'ünde (`58`, `159`, `400`) toplam Tufts diş sayısı 28'in altındadır (eksik dişli çene), 1 örnekte (`367`, 30 diş) ise `son_islem` düzeltmesi sonrası `±1` kayması sürmüştür.

### 7.3 Dikkat haritaları (Tufts)

Tufts'taki 1000 röntgenin hepsi için EigenCAM haritası üretildi (`src/dikkat/tufts_haritalari.py`, sözleşme S10). K1'in
`eigencam_haritasi()` fonksiyonu, tanı bulucunun dondurulmuş ağırlığıyla (`tani_bulucu_final.pt`, MD5 denetlenerek) ve
K1'in seçtiği `model.15` katmanıyla çağrıldı; Tufts'ta hiçbir ayar değiştirilmedi. Her harita yazılmadan önce röntgenle
aynı boyutta (840 × 1615), float32, negatifsiz ve toplamı 1 olduğu denetlendi; 1000 haritanın hepsi geçti.

İki teknik sorun çözüldü. Birincisi, kullanılan kütüphanenin izdüşüm adımı her görüntüde gereksiz büyük bir SVD matrisi
hesaplıyordu; aynı sonucu veren indirgenmiş SVD ile 1000 harita T4'te 9,3 dakikada üretildi. İkincisi, paylaşılan
Drive klasörüne Colab'dan dosya dosya yazmak her dosya için ayrı klasör ağacı açtı; haritalar yerelde üretilip tek arşiv
olarak taşındı: `<KOK>/outputs/dikkat_eigencam_tufts.zip` (içinde `eigencam/<kimlik>.npy` ve `kayit.json`, 3,6 GB).
Arşivin yolu ve içindeki `eigencam/` klasör adı kesindir, değişmez (K5 arşivi açmadan okuyor).

Beş haritanın gözle kontrolünde üçünde en yüksek değerin görüntü köşesinde ya da kenarında olduğu görüldü
(ör. satır 0, sütun 1609). Bu, EigenCAM'in kenar ve dolgu bölgelerinde yüksek değer üretme eğilimiyle uyumludur; göz
analizinde (K5) haritanın kütlesi kullanıldığı için tek tepe noktası belirleyici değildir, ama kenar etkisi sınırlılık
olarak not edildi. K5'in 1000 röntgendeki karşılaştırması da (H4) model haritalarında kenar boyunca parlak bir şerit gösterdi;
K1'in tanı testleri letterbox dolgusunun değil, EigenCAM'in birinci temel bileşeninin işaret belirsizliğinin ve `model.15`'in
görüntü sınırındaki davranışının (konvolüsyonların sıfır dolgusu sınırda keskin bir aktivasyon farkı üretir; sınıfa özgü
olmayan birinci bileşen bu deseni de taşır) etkisini gösterdi. Haritalar ve kontrol görselleri Tufts lisansı gereği depoya girmez (D-17), Drive'dadır.

## 8. Uzman göz analizi ve istatistik

### 8.1 Amaç

Üçüncü araştırma sorusu: **model doğru sebeple mi biliyor?** Bu bölümde "model", DENTEX'te eğitilen diş bulucu, tanı bulucu ve birleştirme adımından oluşan akıştır. Model bir dişe tanı koyduğunda radyoloğun dikkatinin ne kadarının o dişe düştüğünü sayısal olarak ölçüyoruz. İki hipotezi sınıyoruz:

- **H3:** Uzman, modelin **doğru** tanı koyduğu dişlere, **yanlış alarm** verdiği dişlerden farklı ölçüde bakar (beklenen yön: doğru grupta daha fazla).
- **H4:** Modelin dikkat haritası uzmanın göz haritasına, uzmanın genel bakış alışkanlığından (bir-dışarıda ortalama harita) daha çok benzer.

Göz haritasının bir zaman boyutu yoktur ve dikkat haritası göz haritasıyla aynı şey değildir. Bu yüzden sonuçlar "model ile uzman aynı bölgelere ağırlık veriyor mu?" sorusunun cevabıdır. Klinik bir iddia değildir.

### 8.2 Veri

Bütün analizler Tufts Dental Database'de (Panetta ve ark., 2022) yapıldı: 1000 panoramik röntgen, hepsi 1615 × 840 piksel. Model Tufts'ta yeniden eğitilmedi; eşikler DENTEX doğrulama setinde donduruldu (K4 bölümü). Kullanılan girdiler, göz analizi veri kaynakları tablosundadır.

**Tablo 29.** Göz analizinin veri kaynakları ve arayüz sözleşmeleri (Tufts, 1000 görüntü).

| Kaynak | İçerik | Sözleşme |
|---|---|---|
| Tufts uzman göz haritaları | Her röntgen için uzmanın gri tonlu göz haritası. Bakış noktası listesi ve zaman bilgisi **yok**. Haritalar röntgenle aynı boyutta (1615 × 840) | S8, `docs/TUFTS_VERI_YAPISI.md` §3, §4 |
| Göz haritası yükleyicisi (K4) | Haritayı röntgen boyutunda ve toplamı 1 olacak biçimde verir; K5 bunu yeniden yapmaz, yalnızca toplamı denetler | S8 `goz_haritasi_yukle` |
| Tufts eşleşme tablosu (K4) | Her satır bir diş ya da bulgu: grup (`dogru`, `yanlis_alarm`, `kacirilan`, `saglikli_rastgele`), FDI numarası, kutu, kaynak | S9 `results/tufts/eslesme.csv` |
| Model dikkat haritaları (K2, K1'in fonksiyonuyla) | EigenCAM (Muhammad ve Yeasin, 2020), tanı bulucunun `model.15` katmanı; orijinal röntgen boyutunda, toplamı 1. Katman DENTEX doğrulama setinde seçildi ve sonuca bakılarak değiştirilmez | S10, `results/dikkat/katman_secimi.md` |

Kaynak: `docs/ARAYUZLER.md` (S8, S9, S10), `docs/TUFTS_VERI_YAPISI.md`.

Tufts'ta çürük ve derin çürük etiketi bulunmadığından dış testin kapsamı ekip kararına bağlıdır (`PROJECT_STATUS.md` §8 madde 10). S9'daki `dogru`, `yanlis_alarm` ve `kacirilan` satırlarının hepsi periapikal lezyondur (§4.1; Sınırlılıklar).

### 8.3 Yöntem

#### 8.3.1 Diş bazında göz oranı

Ana ölçüt (karar D-10) diş bazında göz oranıdır:

$$
\text{oran} = \frac{\sum_{(i,j)\,\in\,\text{kutu}} G_{ij}}{\text{kutu alanı} \,/\, \text{görüntü alanı}}, \qquad \sum_{i,j} G_{ij} = 1
$$

Burada G uzmanın göz haritasıdır. Uzman görüntünün her yerine eşit baksaydı oran tam 1 olurdu. Oran bu nedenle kutu büyüklüğünden bağımsız olarak "rastgele bakışa göre kaç kat" anlamına gelir: 1'den büyükse uzman bu dişe alanının gerektirdiğinden fazla bakmıştır.

- Kutu orijinal röntgen pikselindedir (`[x1, y1, x2, y2]`). `x1, y1` aşağı, `x2, y2` yukarı yuvarlanır; böylece kutunun değdiği her piksel dahil olur. Kutu görüntü sınırına kırpılır.
- Ayrıntılı tanım ve gerekçe: `results/analiz/goz_orani_tanimi.md`. Kod: `src/analysis/goz_orani.py`.

#### 8.3.2 Dört grup

Her satırın grubu K4'ün eşleşme kuralından gelir (S9; "değiyor" kuralı, karar D-09). Kuralın ayrıntısı K4 bölümündedir; dört grubun tanımları göz analizi grup tablosunda özetlenmiştir.

**Tablo 30.** Göz analizinde kullanılan dört grup ve göz oranının hesaplandığı kutu.

| Grup | Anlamı | Kutu |
|---|---|---|
| `dogru` | Modelin tanısı Tufts maskesine değiyor | Diş kutusu |
| `yanlis_alarm` | Modelin tanısı hiçbir maskeye değmiyor | Diş kutusu |
| `kacirilan` | Maske var, model tanı koymamış | Diş kutusu varsa o, yoksa maskenin sınırlayıcı kutusu |
| `saglikli_rastgele` | Bulgusu olmayan dişlerden görüntü başına en çok 2 diş (seed = 42) | Diş kutusu |

Kaynak: `docs/ARAYUZLER.md` S9, `rapor/bolumler/K4_tufts.md` §5.

Grup tanımları ve dışlamalar sonuçlar görülmeden kaydedildi (§8.3.6, V6 ve V7). Bir periapikal lezyon çoğu zaman 2–3 dişe değdiği için `dogru` grubuna lezyon başına yalnızca **en çok örtüştüğü diş** girer. Her grupta aynı röntgende aynı kutuya düşen satırlar bir kez sayılır (test planı §6.1). Dışlanan satırlar silinmez, nedeniyle işaretlenir ve grup başına sayılır. Kod: `src/analysis/gruplar.py`, `src/analysis/s9_analiz.py`.

#### 8.3.3 Taban haritalar

Uzman oranının yüksek çıkması yalnızca "dişler genelde bakılan yerde duruyor" anlamına da gelebilir. Bunu ayırmak için aynı oran iki taban haritada da hesaplanır:

- **Bir-dışarıda ortalama harita:** O röntgen hariç bütün uzman göz haritalarının ortalaması (toplamı 1). Uzmanın röntgenden bağımsız genel bakış alışkanlığını temsil eder. H4'ün ana taban çizgisidir.
- **Merkez haritası:** Görüntü merkezinde Gauss (standart sapma = genişlik ve yüksekliğin 0,25'i), toplamı 1. En basit kıyas noktasıdır; betimsel olarak raporlanır.

Kod: `src/analysis/taban.py`, `src/analysis/gruplar.py` (`birdisarida_getirici`).

#### 8.3.4 Harita benzerlik ölçütleri

Bylinskii ve ark. (2019) tanımları kullanılır. G uzman göz haritası, M model dikkat haritası ya da taban haritadır. İki harita aynı boyuttadır ve SIM ile KL'de ikisi de toplamı 1'e normalize edilir.

**Tablo 31.** Harita benzerlik ölçütlerinin tanımı ve yorumu.

| Ölçüt | Tanım | Aralık ve yorum |
|---|---|---|
| CC | Pearson korelasyonu, ρ(G, M) | [−1, 1]; yüksek = daha benzer |
| SIM | Σ min(G, M) | [0, 1]; yüksek = daha benzer |
| KL | Σ G · log(ε + G / (ε + M)), ε = 2,2 × 10⁻¹⁶ | ≥ 0; **düşük** = daha benzer; simetrik değildir (sıra: uzman, model) |

Kaynak: Bylinskii ve ark. (2019); ε için `results/analiz/test_plani.md` §6.

Tufts'ta bakış noktası olmadığı için nokta tabanlı ölçütler (NSS, AUC-Judd) hesaplanmaz (V1). Kod: `src/analysis/benzerlik.py`.

#### 8.3.5 İstatistik

İki bağımsız grubun karşılaştırmasında Mann–Whitney U testi (Mann ve Whitney, 1947), eşleşmiş karşılaştırmalarda ve tek örneklemde Wilcoxon işaretli sıra testi (Wilcoxon, 1945) kullanıldı. Çoklu test düzeltmesi Holm (1979) yöntemidir. Güven aralıkları yüzdelik bootstrap ile (Efron ve Tibshirani, 1993), dişler değil röntgenler yeniden örneklenerek hesaplandı. Etki büyüklüğü rank-biserial korelasyondur (Kerby, 2014). Kararlar istatistik kararları tablosundadır.

**Tablo 32.** Önceden kayıtlı istatistik kararları.

| Konu | Karar |
|---|---|
| Anlamlılık düzeyi | α = 0,05; bütün doğrulayıcı testler çift yönlü, etkinin yönü ayrıca raporlanır |
| Çoklu test | Doğrulayıcı aile 5 testtir (doğrulayıcı aile tablosu); Holm düzeltmesi uygulanır; her test için ham ve düzeltilmiş p verilir |
| Bağımsızlık (D-14) | Aynı röntgendeki dişler aynı okumadan gelir ve bağımsız değildir. Diş düzeyindeki her sonucun yanında **görüntü düzeyinde küme bootstrap** güven aralığı verilir: dişler değil röntgenler yerine koyarak yeniden örneklenir |
| Bootstrap | 1000 tekrar, seed = 42, yüzdelik %95 güven aralığı |
| Etki büyüklüğü | Mann–Whitney: rank-biserial r = 2U / (n₁n₂) − 1 · Wilcoxon: medyan fark ve eşleşmiş rank-biserial r |

Kaynak: `results/analiz/test_plani.md` (7 Aralık, `5c6765f`).

**Tablo 33.** Doğrulayıcı aile: önceden kayıtlı beş test.

| Kimlik | Sıfır hipotezi | Birim | Test |
|---|---|---|---|
| H3 | Uzman göz oranı `dogru` ve `yanlis_alarm` gruplarında aynı dağılımdan gelir | Diş | Mann–Whitney U + grup medyan farkı için küme bootstrap %95 GA |
| H4-CC | Model↔uzman CC'si, ortalama harita↔uzman CC'sine eşittir | Görüntü | Eşleşmiş Wilcoxon işaretli sıra |
| H4-SIM | Aynısı, SIM ile | Görüntü | Eşleşmiş Wilcoxon |
| H4-KL | Aynısı, KL ile | Görüntü | Eşleşmiş Wilcoxon |
| H4-dis | Modelin tanı koyduğu dişlerde uzman oranı, ortalama haritanın aynı kutudaki oranına eşittir | Görüntü | Görüntü başına medyan(oran_uzman − oran_ortalama) üzerinde tek örneklem Wilcoxon + diş düzeyi küme bootstrap %95 GA |

Kaynak: `results/analiz/test_plani.md` §3.

H3'te Mann–Whitney ile küme bootstrap güven aralığı çelişirse (p < 0,05 ama aralık 0'ı içeriyor, ya da tersi) bu açıkça yazılır ve yorum güven aralığına dayanır. Model dikkat haritaları gelmezse (S10 gecikmesi) H4-CC/SIM/KL "yapılamadı (ikincil)" olarak raporlanır ve aileden çıkar; ana ölçüt (H3, H4-dis) etkilenmez (D-10).

Kod: `src/analysis/istatistik.py` (`mann_whitney`, `wilcoxon_eslesmis`, `holm`, `kume_bootstrap`).

#### 8.3.6 Önceden kayıtlı plan

Test planı (`results/analiz/test_plani.md`) model çıktıları ve dikkat haritaları üretilmeden, 7 Aralık'ta commit'lendi (`5c6765f`). Veri kararları, önceden kayıtlı veri kararları tablosundadır.

**Tablo 34.** Önceden kayıtlı veri kararları (V1–V7).

| # | Konu | Karar |
|---|---|---|
| V1 | Bakış noktası yok | NSS ve AUC-Judd hesaplanmaz; yalnızca CC, SIM, KL |
| V2 | Öğrenci göz verisi tek kişiye ait | Öğrenci↔uzman kıyası keşif analizi; "tek gözlemci" olarak raporlanır |
| V3 | Boş göz haritası | Görüntü o analizden dışlanır, sayısı raporlanır; yerine harita konmaz |
| V4 | Bakışın maskeye hiç düşmediği görüntü | Görüntü numarasına göre dışlama yapılmaz; yalnızca genel kurallar uygulanır |
| V5 | Düşük harita değerleri | Ham harita kullanılır, eşikleme yok (K4'ün ölçümüne göre 5'in altını sıfırlamak sonucu değiştirmiyor: sıra korelasyonu 0,9998) |
| V6 | Bir periapikal lezyon birden çok dişe değiyor | `dogru` grubuna lezyon başına yalnızca en çok örtüşen diş girer |
| V7 | Genel dışlamalar | (a) Diş kutusu olmayan model bulgusu (D-20), (b) görüntü dışında kalan kutu, (c) hiçbir dişe değmeyen periapikal lezyon diş bazlı analize girmez; her birinin sayısı grup başına raporlanır |

Kaynak: `results/analiz/test_plani.md` §2.

**Veri görülmeden yapılan değişiklik (test planı §6, 12 Aralık):** KL'deki ε, ilk kayıttaki 10⁻⁷ değerinden makine epsilonuna (2,2 × 10⁻¹⁶; Bylinskii ve ark.'nın özgün kodundaki değer) çekildi. Tufts haritası 1615 × 840 piksel ve toplamı 1 olduğu için ortalama piksel değeri ≈ 7,4 × 10⁻⁷'dir. ε = 10⁻⁷ bununla aynı büyüklükte olduğundan, sentetik haritalarla yapılan ölçümde bir haritanın kendisiyle KL'si sıfır yerine −0,10 ile −0,13 arasında çıktı. KL değerleri de haritanın ne kadar odaklı olduğuna bağlı olarak sıkıştı. Bu, H4-KL'de model ile ortalama haritayı farklı etkileyebilirdi. Değişiklik S9 ve S10 üretilmeden yapıldı; plan sapması değildir. Kaynak: `results/analiz/test_plani.md` §6.

**Plan sapmaları:** Plandan sapma olmadı. S9 sürüm 2'de `en_cok_ortusen` sütunu geldi (K4, 13 Aralık; D-22); H3 ve H4-dis ana tanımla (V6) koşuldu. Kaynak: `results/analiz/testler.csv` (`plan_sapmasi` sütunu bütün satırlarda boş).

**Sonuç görülmeden yazılan uygulama ayrıntısı (test planı §6.1, 13 Aralık):** Her grupta aynı röntgende aynı kutuya düşen satırlar bir kez sayıldı; en yüksek güvenli satır kaldı. Gerekçe V6'nınkiyle aynı: aynı dişin bir gruba birden çok kez girmesi grubu şişirir. Bu kural doğru grubundan 2, yanlış alarmdan 1 satır çıkardı (§8.4.1). Kural S9 sürüm 2 görüldükten sonra, ama hiçbir göz oranı hesaplanmadan yazıldı.

**Sonuç görüldükten sonra eklenen keşif analizi (test planı §7, D-25):** H4 sonucu görüldükten sonra K6'nın kararıyla bir kenar maskesi ve yumuşatma analizi plana eklendi ve ayarları sabitlendi. Analiz yapılmadı (isteğe bağlıydı, K6 kararıyla bırakıldı). Önceden kayıtlı değildi; yokluğu H4'ün sonucunu değiştirmez.

#### 8.3.7 Yazılım ve doğrulama

Bütün analiz kodu `src/analysis/` altındadır ve sentetik verilerle birim testlerinden geçer (`tests/test_analiz_goz_orani.py`, `test_analiz_istatistik.py`, `test_analiz_gruplar.py`, `test_analiz_benzerlik.py`, `test_analiz_harita_benzerlik.py`, `test_analiz_s9_analiz.py`). Colab çıktılarındaki bütün grup özetleri ve test değerleri, diş bazındaki tablodan yerelde yeniden hesaplanarak doğrulandı. Bütün rastgelelik seed = 42'ye bağlıdır; aynı girdiyle iki koşu birebir aynı sonucu verir.

### 8.4 Sonuçlar

> Her sayı `results/analiz/` altındaki bir CSV satırından gelir (S12 ve yan dosyaları); §8.4.7'nin kaynağı Drive'daki CSV'dir. H4 benzerlik tablolarında ve H3 ile H4-dis tablolarında "p (ham)" düzeltilmemiş p'dir; Holm düzeltmesi bütün doğrulayıcı aileye (H3, H4-CC/SIM/KL, H4-dis) §8.4.6'da uygulanır. Colab koşusu: `notebooks/05_analiz.ipynb` hücre 1, 2, 7, 8 (2026-12-14); CSV'lerdeki bütün değerler diş bazındaki tablodan (`goz_orani_dis.csv`) yerelde yeniden hesaplandı ve birebir tuttu.

#### 8.4.1 Analize giren ve dışlanan satırlar

S9 sürüm 2'de (`results/tufts/eslesme.csv`, `en_cok_ortusen` sütunuyla) Tufts'un 970 röntgeninden 2228 satır vardır. Bütün `dogru`, `yanlis_alarm` ve `kacirilan` satırları periapikal lezyondur. Dışlamalar önceden kayıtlı kurallarla (V6, V7) ve sonuç görülmeden yazılan uygulama ayrıntısıyla (test planı §6.1) yapıldı; satırlar silinmedi, nedeniyle işaretlendi.

**Tablo 35.** Gruplara göre analize giren ve dışlanan satırlar (Tufts, S9: 970 görüntü, 2228 satır; analize giren: 968 görüntü, 2189 satır).

| Grup | S9 satırı | Dışlanan | Neden | Analize giren | Röntgen |
|---|---|---|---|---|---|
| Doğru | 56 | 26 | 24 en çok örtüşen diş değil (V6); 2 aynı kutu tekrarı (test planı §6.1) | 30 | 30 |
| Yanlış alarm | 67 | 3 | 2 diş kutusu yok (D-20, V7a); 1 aynı kutu tekrarı (test planı §6.1) | 64 | 60 |
| Kaçırılan | 171 | 10 | 10 periapikal lezyon hiçbir dişe değmiyor (V7c) | 161 | 157 |
| Rastgele sağlıklı | 1934 | 0 | — | 1934 | 968 |
| **Toplam** | **2228** | **39** | | **2189** | **968** |

Kaynak: `results/analiz/goz_orani_dislanma.csv` (dışlanma nedeni ve sayısı), `results/analiz/goz_orani_dis.csv` (`dahil`, `dislanma_nedeni`; satır ve röntgen sayıları).

- Görüntü dışında kalan kutu (V7b) çıkmadı. Uzman göz haritası boş olan görüntü yok (V3 uygulanmadı; 1000 haritanın hepsi K5-B3'te doğrulandı).
- `dogru` grubundaki 30 satır, katı ölçütte yakalanan 30 periapikal lezyonla aynı sayıdadır (30 / 217). Kaynak: `results/tufts/duyarlilik_kati.csv`.
- Aynı kutu tekrarlarından ikisi görüntü 784'tedir: modelin üç bulgusu aynı 36 numaralı dişte. Görüntü 449 (V4) için numaraya göre dışlama yapılmadı. Bu görüntüdeki lezyonlar periapikal olmadığı için S9'da lezyon satırı yok; görüntü yalnızca 2 rastgele sağlıklı dişle analize girer. Kaynak: `results/analiz/goz_orani_dis.csv`.

#### 8.4.2 Dört grupta göz oranı

Uzman göz haritasıyla diş bazında göz oranı (1 = rastgele bakış). %95 GA medyan içindir: görüntü düzeyinde küme bootstrap, 1000 tekrar, seed = 42. Ortalama, sağa çarpık dağılım yüzünden medyandan büyüktür ve GA'nın dışında kalabilir.

**Tablo 36.** Dört grupta uzman göz haritasıyla göz oranı (Tufts, 968 görüntü, 2189 diş).

| Grup | n (diş) | Medyan | Ortalama | Medyan için %95 GA |
|---|---|---|---|---|
| Doğru | 30 | 6,94 | 8,47 | [6,01; 8,22] |
| Yanlış alarm | 64 | 2,06 | 2,74 | [1,14; 3,55] |
| Kaçırılan | 161 | 10,10 | 11,22 | [9,03; 11,11] |
| Rastgele sağlıklı | 1934 | 1,14 | 1,75 | [1,08; 1,22] |

Kaynak: `results/analiz/goz_orani_gruplar.csv` (`harita = uzman` satırları), `results/analiz/goz_orani_gruplar_kunye.csv` (`dogru` tanımı: `en_cok_ortusen (V6)`; 1000 tekrar, seed 42).

**Tablo 37.** Aynı kutularda taban haritaların göz oranı, medyan [%95 GA] (Tufts, 968 görüntü, 2189 diş).

| Grup | Bir-dışarıda ortalama harita | Merkez haritası |
|---|---|---|
| Doğru | 1,64 [1,51; 1,73] | 1,66 [1,59; 1,79] |
| Yanlış alarm | 1,56 [1,49; 1,63] | 1,88 [1,77; 2,00] |
| Kaçırılan | 1,81 [1,75; 1,86] | 1,93 [1,87; 1,99] |
| Rastgele sağlıklı | 1,65 [1,64; 1,67] | 2,14 [2,11; 2,16] |

Kaynak: `results/analiz/goz_orani_gruplar.csv` (`harita = ortalama` ve `harita = merkez` satırları).

![Şekil](results/analiz/goz_orani_gruplar.png)

**Şekil 7.** Dört grupta göz oranının dağılımı; uzman, bir-dışarıda ortalama ve merkez haritaları (Tufts, 968 görüntü, 2189 diş; kutu grafiği, yalnızca sayılar, D-17). Kaynak: `results/analiz/goz_orani_dis.csv`; görsel `results/analiz/goz_orani_gruplar.png`.

- Uzman oranı lezyonlu gruplarda (kaçırılan 10,10; doğru 6,94) yüksek, yanlış alarmda (2,06) ve rastgele sağlıklı dişlerde (1,14) düşük.
- Taban haritalarda dört grubun medyanı 1,56 ile 2,14 arasında ve birbirine yakın. Gruplar arasındaki uzman farkı, dişlerin görüntüdeki konumundan ya da uzmanın genel bakış alışkanlığından kaynaklanmıyor.
- Uzmanın en çok baktığı grup, modelin **kaçırdığı** periapikal lezyonlardır. Bu betimseldir; kaçırılan ile doğru arasında test yapılmadı (önceden kayıtlı değil).

#### 8.4.3 H3: doğru ve yanlış alarm

**Sonuç (önceden kayıtlı H3, çift yönlü):** Uzman, modelin **doğru** tanı koyduğu dişlere **yanlış alarm** verdiği dişlerden belirgin biçimde daha fazla bakıyor. Beklenen yön tuttu.

**Tablo 38.** H3: doğru ve yanlış alarm dişlerinde uzman göz oranı (Tufts, 87 görüntü, 94 diş).

| | Değer |
|---|---|
| Birim | Diş: doğru n₁ = 30, yanlış alarm n₂ = 64 (87 röntgen) |
| Medyan göz oranı | doğru 6,94 · yanlış alarm 2,06 |
| Mann–Whitney U | U = 1727; p (ham) = 5,1 × 10⁻¹⁰; p (Holm) = 1,0 × 10⁻⁹ |
| Etki büyüklüğü | rank-biserial r = +0,80. Rastgele seçilen bir doğru dişin oranı, rastgele bir yanlış alarm dişininkinden %89,9 olasılıkla büyük (U / (n₁n₂) = 1727 / 1920 = 0,899) |
| Medyan farkı ve küme bootstrap %95 GA | 4,87 [3,07; 6,78] (görüntü düzeyinde, 1000 tekrar, geçersiz tekrar 0) |
| Çelişki | Yok: Holm p < 0,05 ve GA 0'ı içermiyor |

Kaynak: `results/analiz/testler.csv` (H3 satırı: U, p, r, n₁, n₂), `results/analiz/testler_ayrinti.csv` (H3 satırı: medyan fark, GA, görüntü ve diş sayısı, çelişki), `results/analiz/goz_orani_gruplar.csv` (medyanlar).

**Yorum:** Mann–Whitney dişleri bağımsız sayar. Görüntü düzeyindeki küme bootstrap da aynı yönü verdiği için sonuç bu varsayıma bağlı değil. Dikkat edilecek iki nokta:
- **`dogru` dişlerde tanım gereği periapikal lezyon var, yanlış alarm dişlerinde yok.** Uzmanın lezyonlu dişe daha çok baktığı model olmadan da görülüyor (§8.4.7; kaçırılan lezyonlarda oran daha da yüksek, §8.4.2). Bu yüzden H3, uzmanın dikkatinin modelin doğru bulgularında yoğunlaştığını gösterir. Modelin bu bulgulara uzmanla aynı gerekçeyle ulaştığını tek başına göstermez.
- Doğru grubu küçüktür (30 diş, 30 röntgen) ve tek uzmana dayanır.

#### 8.4.4 H4: harita benzerliği

**Veri:** Tufts'taki 1000 röntgenin hepsi. S10 arşivinde 1000 model dikkat haritası vardı (EigenCAM, `model.15`); hepsi S10 denetiminden geçti ve dışlanan görüntü olmadı (`PROJECT_STATUS.md` §4 S10). Her röntgen için uzman göz haritasının model dikkat haritasına, bir-dışarıda ortalama haritaya ve merkez haritasına benzerliği CC, SIM ve KL ile hesaplandı.

**Sonuç (önceden kayıtlı H4, çift yönlü):** Model dikkat haritası uzman göz haritasına, bir-dışarıda ortalama haritadan da merkez haritasından da **daha az** benziyor. Bu, H4'ün beklediği yönün tersidir. Üç ölçüt aynı yönü gösteriyor ve fark neredeyse her röntgende tekrarlanıyor.

**Tablo 39.** Uzman göz haritasına benzerlik: model dikkat haritası ve taban haritalar (Tufts, 1000 görüntü).

| Ölçüt (daha iyi) | Model↔uzman, medyan | Ortalama↔uzman, medyan | Merkez↔uzman, medyan | Modelin ortalamadan iyi olduğu röntgen |
|---|---|---|---|---|
| CC (yüksek) | −0,030 | 0,462 | 0,311 | 12 / 1000 |
| SIM (yüksek) | 0,252 | 0,508 | 0,445 | 2 / 1000 |
| KL (düşük) | 7,11 | 0,80 | 1,00 | 0 / 1000 |

Kaynak: `results/analiz/harita_benzerlik.csv` (röntgen × ölçüt satırları; medyanlar ve röntgen sayıları bu dosyadan).

Eşleşmiş Wilcoxon işaretli sıra testi, çift yönlü, n = 1000 röntgen, **ham p**. Medyan fark = medyan(model − karşılaştırma). r eşleşmiş rank-biserial; pozitifse modelin değeri büyüktür. KL'de büyük değer daha az benzer demektir.

**Tablo 40.** H4 benzerlik testleri: model dikkat haritası ile taban haritaların karşılaştırması (Tufts, 1000 görüntü).

| Hipotez | Aile | Karşılaştırma | W | p (ham) | Medyan fark | r |
|---|---|---|---|---|---|---|
| H4-CC | doğrulayıcı | model − ortalama harita | 231 | 6,7 × 10⁻¹⁶⁵ | −0,488 | −0,999 |
| H4-SIM | doğrulayıcı | model − ortalama harita | 14 | 3,5 × 10⁻¹⁶⁵ | −0,244 | −1,000 |
| H4-KL | doğrulayıcı | model − ortalama harita | 0 | 3,3 × 10⁻¹⁶⁵ | +6,21 | +1,000 |
| H4-CC-merkez | keşif | model − merkez haritası | 2731 | 1,2 × 10⁻¹⁶¹ | −0,341 | −0,989 |
| H4-SIM-merkez | keşif | model − merkez haritası | 99 | 4,5 × 10⁻¹⁶⁵ | −0,185 | −1,000 |
| H4-KL-merkez | keşif | model − merkez haritası | 0 | 3,3 × 10⁻¹⁶⁵ | +6,03 | +1,000 |

Kaynak: `results/analiz/h4_benzerlik_testleri.csv`; kod `src/analysis/harita_benzerlik.py`, Colab `notebooks/05_analiz.ipynb` hücre 5 (2026-12-13).

p değerleri normal yaklaşımla hesaplanır. Bu büyüklükteki değerler yalnızca "son derece küçük" diye okunmalıdır; yorum etki büyüklüğüne ve yöne dayanır. Holm düzeltmesi §8.4.6'da bütün aileye uygulandı; sonucu değiştirmedi (Holm p ≤ 2,0 × 10⁻¹⁶⁴; kaynak: `results/analiz/testler.csv`).

**Gözle kontrol (nitel, K5, Colab, seed 42 ile seçilen 5 röntgen; görseller Drive'da, D-17):**
- **Hizalama doğru:** Model dikkat haritası anatomiyle hizalı; diş ve çene hatlarını izliyor. Düşük benzerlik bir koordinat ya da boyut hatasından kaynaklanmıyor. Bütün haritalar S10 denetiminden de geçti (boyut = röntgen boyutu, toplam 1).
- **Haritaların biçimi farklı:** EigenCAM haritası görüntüye yayılmış bir kenar ve doku haritası. Uzman göz haritası ise birkaç yumuşak lekeden oluşuyor. CC ve SIM piksel bazında örtüşmeyi ölçtüğü için bu biçim farkı benzerliği düşürebilir; ne kadar düşürdüğü ölçülmedi.
- **Kenar şeridi:** Model dikkat haritalarında görüntü kenarları boyunca parlak bir şerit var. Bu, K2'nin S10 teslim notundaki kenar etkisiyle uyumlu: 5 örneğin 3'ünde haritanın en yüksek değeri kenarda (`PROJECT_STATUS.md` §4 S10; `rapor/bolumler/K2_dis_bulucu.md`). Uzman göz haritasında karşılığı olmayan bu kütle benzerliği düşürebilir; etkisi ölçülmedi.

**Yorum:** Denetimler bir uygulama hatasına işaret etmiyor. Düşük benzerliğin nedeni sınanmadı; olası açıklama kullanılan yöntemdir. EigenCAM, seçilen katmandaki etkinliğin ilk temel bileşenini gösterir (Muhammad ve Yeasin, 2020); **sınıfa ve tanıya özgü değildir**. Yani modelin belirli bir tanı için "neye dayandığını" değil, katmanın genel olarak neye tepki verdiğini özetler. Bu nedenle H4'ün sonucu "model, tanı koyarken uzmanın baktığı yerlere bakmıyor" diye okunmamalıdır. Doğru okuma şudur: "EigenCAM'in gösterdiği genel etkinlik deseni, uzmanın bakış dağılımına taban haritalardan daha az benziyor." Göz analizinin ana ölçütü olan diş bazında göz oranı (H3, H4-dis; D-10) bu haritaya dayanmaz; sonuçları §8.4.3 ve §8.4.5'tedir.

**Yapılmayan keşif analizi (D-25):** Kenar şeridini maskeleme ve model dikkat haritasını yumuşatma analizi önceden kayıtlı planda yoktur. K6, sonuçlar görüldükten sonra yalnızca keşif olarak yapılmasına karar verdi (D-25). Ayarlar analizden önce test planı §7'ye yazıldı: kenarlardan %5 maske, model dikkat haritasına σ = genişliğin %2'si Gauss. Analiz yapılmadı (isteğe bağlıydı, K6 kararıyla bırakıldı). Kenar şeridinin ve biçim farkının düşük benzerliğe katkısı bu yüzden bilinmiyor.

#### 8.4.5 H4-dis: tanı konan dişte uzman ve ortalama harita

**Ne sınanıyor:** Modelin tanı koyduğu dişlerde (`kaynak=model`; doğru ve yanlış alarm, 94 diş, 87 röntgen) uzman göz oranı, bir-dışarıda ortalama haritanın aynı kutudaki oranından farklı mı? Her röntgende `oran_uzman − oran_ortalama` farklarının medyanı alınır; bu 87 görüntü medyanı 0'a karşı tek örneklem Wilcoxon ile, çift yönlü sınanır.

**Sonuç (önceden kayıtlı H4-dis):** Uzman, modelin tanı koyduğu dişlere genel bakış alışkanlığının öngördüğünden **daha fazla** bakıyor.

**Tablo 41.** H4-dis: modelin tanı koyduğu dişlerde uzman ve bir-dışarıda ortalama harita göz oranı farkı (Tufts, 87 görüntü, 94 diş).

| | Değer |
|---|---|
| Birim | Görüntü: n = 87 (94 diş; sıfır fark yok) |
| Görüntü medyanlarının medyanı (uzman − ortalama) | +2,28; 87 röntgenin 61'inde pozitif |
| Wilcoxon | W = 551; p (ham) = 8,0 × 10⁻⁹; p (Holm) = 8,0 × 10⁻⁹ |
| Etki büyüklüğü | eşleşmiş rank-biserial r = +0,71 |
| Diş düzeyi medyan fark ve küme bootstrap %95 GA | 2,44 [0,76; 2,94] (94 diş, görüntü düzeyinde, 1000 tekrar) |
| Çelişki | Yok: Holm p < 0,05 ve GA 0'ı içermiyor |

Kaynak: `results/analiz/testler.csv` (H4-dis satırı: W, p, r, n), `results/analiz/testler_ayrinti.csv` (H4-dis satırı: medyan fark, GA, sıfır fark, çelişki), `results/analiz/goz_orani_dis.csv` (pozitif görüntü sayısı).

**Yorum:** Bu sonuç §8.4.4'teki H4 ile birlikte okunmalıdır. Diş düzeyinde uzmanın bakışı modelin işaret ettiği dişlerde yoğunlaşıyor. Piksel düzeyinde ise EigenCAM haritası uzman göz haritasına benzemiyor. İki sonuç çelişmez: H4-dis modelin **kutusuna**, H4 ise modelin tanıya özgü olmayan **dikkat haritasına** dayanır (§8.4.4; Sınırlılıklar). H3'teki gibi, tanı konan dişlerin bir kısmında periapikal lezyon vardır. Gruplar ayrı sınanmadı; betimsel olarak yanlış alarm dişlerinde de uzman medyanı (2,06) ortalama haritanınkinden (1,56) yüksektir (§8.4.2).

#### 8.4.6 Doğrulayıcı aile ve Holm düzeltmesi

Holm düzeltmesi yalnızca önceden kayıtlı 5 doğrulayıcı teste uygulandı; keşif testleri (merkez haritası kıyasları, öğrenci kıyası) aileye girmez. Etki büyüklüğü rank-biserial r'dir (Mann–Whitney için bağımsız, Wilcoxon için eşleşmiş); pozitif değer ilk büyüklüğün (doğru; model; uzman) büyük olduğunu gösterir.

**Tablo 42.** Doğrulayıcı aile: ham ve Holm düzeltmeli p değerleri (Tufts; H3 ve H4-dis 87 görüntü, H4-CC/SIM/KL 1000 görüntü).

| Hipotez | Test | İstatistik | p (ham) | p (Holm) | Etki büyüklüğü (r) | n₁ | n₂ | Sonuç (α = 0,05) |
|---|---|---|---|---|---|---|---|---|
| H3 | Mann–Whitney U | U = 1727 | 5,1 × 10⁻¹⁰ | 1,0 × 10⁻⁹ | +0,80 | 30 | 64 | H0 reddedildi; beklenen yönde |
| H4-CC | Wilcoxon (eşleşmiş) | W = 231 | 6,7 × 10⁻¹⁶⁵ | 2,0 × 10⁻¹⁶⁴ | −0,999 | 1000 | 1000 | H0 reddedildi; beklenenin **tersi** yönde |
| H4-SIM | Wilcoxon (eşleşmiş) | W = 14 | 3,5 × 10⁻¹⁶⁵ | 1,7 × 10⁻¹⁶⁴ | −1,000 | 1000 | 1000 | H0 reddedildi; beklenenin **tersi** yönde |
| H4-KL | Wilcoxon (eşleşmiş) | W = 0 | 3,3 × 10⁻¹⁶⁵ | 1,7 × 10⁻¹⁶⁴ | +1,000 | 1000 | 1000 | H0 reddedildi; beklenenin **tersi** yönde (KL'de büyük = daha az benzer) |
| H4-dis | Wilcoxon (tek örneklem, görüntü medyanı) | W = 551 | 8,0 × 10⁻⁹ | 8,0 × 10⁻⁹ | +0,71 | 87 | 87 | H0 reddedildi; uzman oranı ortalama haritanınkinden yüksek |

Kaynak: `results/analiz/testler.csv` (S12: ilk 8 sütun + `plan_sapmasi`), `results/analiz/testler_ayrinti.csv` (`h0_reddedildi_holm`, `celiski`); kod `src/analysis/s9_analiz.py`.

- Beş testin hepsinde sıfır hipotezi Holm düzeltmesinden sonra da reddedildi. Düzeltme hiçbir testin sonucunu değiştirmedi.
- H3 ve H4-dis'te küme bootstrap GA'sı ile test arasında çelişki yok (§8.4.3, §8.4.5).
- Plan sapması yok: `testler.csv`'nin `plan_sapmasi` sütunu bütün satırlarda boş.

#### 8.4.7 Akıl sağlığı kontrolü (model yok)

Bu analiz **hipotez testi değildir** ve Holm ailesine girmez (test planı §4 madde 4). Model kullanılmadı; amaç, göz oranı yönteminin ve koordinat hizalamasının beklenen yönde çalıştığını göstermektir. Uzman, gerçek bir periapikal lezyonun bulunduğu dişe sağlam dişlerden fazla bakıyorsa, göz oranı bunu yakalamalıdır.

**Yöntem:** Tufts'ta periapikal lezyonu olan 210 görüntüden 204'ü kullanıldı. Dışlanan 6 görüntü: 4'ünde lezyon hiçbir diş kutusuna değmiyor (V7c), 2'sinde diş kutusu yok. Her görüntüde lezyonun en çok örtüştüğü diş (V6), aynı görüntüdeki en fazla 2 sağlam dişle karşılaştırıldı (seed = 42; sağlam dişlerin ortancası alındı). Birim görüntüdür (D-14): her görüntü için bir lezyonlu diş oranı ile bir sağlam diş oranı eşleşir. Test görüntü düzeyinde eşleşmiş Wilcoxon işaretli sıra (çift yönlü); fark için görüntüler yeniden örneklenerek bootstrap %95 güven aralığı (1000 tekrar, seed = 42) hesaplandı.

**Tablo 43.** Akıl sağlığı kontrolü: periapikal lezyonlu ve sağlam dişte ortanca göz oranı (Tufts, 204 görüntü).

| Harita | Ortanca göz oranı, lezyonlu diş | Ortanca göz oranı, sağlam diş |
|---|---|---|
| Uzman göz haritası | 9,68 | 1,51 |
| Bir-dışarıda ortalama harita | 1,81 | 1,72 |
| Merkez haritası | 1,88 | 2,25 |

Kaynak: `dentex_proje/outputs/K5/C2_prova.csv` (Drive, depoda değil; Tufts verisi içerdiği için); Colab koşusu, 2026-12-12 (K5-C2). Kod: `notebooks/05_analiz.ipynb` (hücre 4).

- Görüntülerin %96'sında lezyonlu dişin uzman oranı sağlam dişlerinkinden yüksek.
- Eşleşmiş Wilcoxon: W = 181, p = 6,6 × 10⁻³⁴; medyan fark 7,64; eşleşmiş rank-biserial r = 0,98.
- Görüntü bootstrap %95 GA (medyan fark): [6,58; 8,60].

Kaynak: `dentex_proje/outputs/K5/C2_prova.csv` (Drive, depoda değil).

**Yorum:** Beklenen yön tuttu. Uzman göz haritası periapikal lezyonlu dişi sağlam dişlerden belirgin biçimde ayırıyor; iki taban harita ise ayırmıyor (ortalama haritada ortancalar birbirine yakın, merkez haritasında sağlam dişlerin ortancası daha yüksek). Yüksek uzman oranı, dişlerin yalnızca "genelde bakılan yerde durmasından" kaynaklanmıyor. Bu sonuç göz oranının ve hizalamanın çalıştığını gösterir; modelin doğru sebeple bilip bilmediği hakkında bir şey söylemez (o soru H3 ve H4'ündür).

#### 8.4.8 Keşif analizleri

Bu bölümdeki analizler **keşif** analizleridir; Holm ailesine girmez. Merkez haritasıyla H4 karşılaştırmaları H4 benzerlik testleri tablosunda "keşif" satırları olarak verildi.

**Öğrenci kıyası (K5-G1, test planı V2):** Tufts'ta öğrenci göz haritası **tek bir öğrenciye** aittir. Bu yüzden sonuç bir insan grubunu ya da ulaşılabilecek bir üst sınırı temsil etmez; "tek bir gözlemcinin uzmanla uyumu" olarak okunmalıdır. Her röntgende öğrenci↔uzman ve model↔uzman benzerliği hesaplandı. Öğrenci göz haritası tamamen boş olan 2 röntgen (V3) dışlandı, 998 röntgen kaldı.

**Tablo 44.** Keşif: öğrenci göz haritası ve model dikkat haritasının uzman göz haritasına benzerliği (Tufts, 998 görüntü).

| Ölçüt (daha iyi) | Öğrenci↔uzman, medyan | Model↔uzman, medyan | Medyan fark (model − öğrenci) | Modelin öğrenciden iyi olduğu röntgen | W | p (ham, keşif) | r |
|---|---|---|---|---|---|---|---|
| CC (yüksek) | 0,088 | −0,030 | −0,119 | 259 / 998 | 80.849 | 2,5 × 10⁻⁷⁶ | −0,676 |
| SIM (yüksek) | 0,274 | 0,252 | −0,011 | 455 / 998 | 201.605 | 1,7 × 10⁻⁷ | −0,191 |
| KL (düşük) | 11,06 | 7,11 | −3,63 | 787 / 998 | 63.871 | 4,4 × 10⁻⁹² | −0,744 |

Kaynak: `results/analiz/ogrenci_benzerlik.csv` (medyanlar ve röntgen sayıları), `results/analiz/g1_ogrenci_testleri.csv` (W, p, r, medyan fark); Colab `notebooks/05_analiz.ipynb` hücre 6 (2026-12-13). Test: eşleşmiş Wilcoxon işaretli sıra, çift yönlü.

**Yorum:**
- **Öğrenci de uzmana az benziyor:** Öğrencinin göz haritası da uzmanın göz haritasına piksel bazında az benziyor (CC medyanı 0,088). Bu tek gözlemcide de uzman göz haritasına yüksek piksel benzerliği görülmedi.
- **CC ve SIM:** Model CC'de öğrencinin altında (medyan fark −0,119; röntgenlerin 259/998'inde model daha iyi). SIM'de ise öğrenciye çok yakın, biraz altında (medyan fark −0,011; 455/998).
- **KL:** Model öğrenciden daha düşük, yani KL'ye göre uzmana daha yakın (787/998). Olası açıklama: KL, karşılaştırılan haritanın sıfıra yakın olduğu yerlerde uzman göz haritasında yoğunluk varsa çok büyük ceza verir. Model dikkat haritası bütün görüntüye yayıldığı için bu cezadan kaçınır, seyrek bir harita ise cezalanır. Öğrenci göz haritasının seyrekliği ölçülmedi; bu açıklama doğrulanmış değildir.
- **Ölçütler çelişiyor:** CC ve SIM bir yönü, KL öbür yönü gösteriyor. Bu yüzden "model öğrenci kadar iyi" ya da "öğrenciden iyi" denemez.

Test planı §4'teki ek grup karşılaştırmaları (ör. `kacirilan` ile `dogru` arasında Mann–Whitney) ve V6 gevşek tanım tekrarı isteğe bağlıdır; yapılmadı. Dört grubun betimsel değerleri §8.4.2'dedir.

### 8.5 Tartışma

Bu bölümün sorusu "model doğru sebeple mi biliyor?" idi. Sonuçlar bu soruya tek bir evet ya da hayır vermiyor; cevap, modelin hangi çıktısına baktığımıza bağlı.

**Kutu düzeyinde uyum var.** Modelin tanı koyduğu dişlerde uzmanın bakışı, uzmanın genel bakış alışkanlığının öngördüğünden daha yoğun (H4-dis, §8.4.5). Bu yoğunlaşma modelin doğru bulgularında çok daha belirgin: doğru dişlerde medyan göz oranı 6,94, yanlış alarm dişlerinde 2,06 (H3, §8.4.3). Başka bir deyişle, modelin doğru bulguları uzmanın dikkatinin yoğunlaştığı dişlerde, yanlış alarmları ise uzmanın görece az baktığı dişlerde toplanıyor. Bu, iki grubun göz oranı dağılımlarının karşılaştırmasıdır; bakış düzeyine göre modelin isabet oranı ölçülmedi. Taban haritalarda dört grubun değerlerinin birbirine yakın olması (betimsel; §8.4.2), bu ayrımın dişlerin görüntüdeki konumundan ya da genel bakış alışkanlığından değil, uzmanın o röntgendeki gerçek bakışından geldiğini gösteriyor.

Bu bulgu dikkatli okunmalıdır. Doğru dişlerde tanım gereği periapikal lezyon var, yanlış alarm dişlerinde yok; uzmanın lezyonlu dişe daha çok baktığı model olmadan da görülüyor (§8.4.7). Bu yüzden H3 "model uzmanla aynı gerekçeyle karar veriyor" demez; "modelin doğru bulguları, uzmanın dikkatinin yoğunlaştığı yerlerde" der. Bir araştırma önerisi olarak: uzman bakışının düşük olduğu dişlerdeki model tanıları, yanlış alarm olma olasılığı yüksek bulgular olarak ayrıca incelenebilir. Bu öneri bu çalışmada sınanmadı.

**Piksel düzeyinde uyum yok.** EigenCAM dikkat haritası uzman göz haritasına, bir-dışarıda ortalama haritadan ve en basit kıyas noktası olan merkez haritasından daha az benziyor; üç ölçütte de ve röntgenlerin neredeyse hepsinde (§8.4.4). Bu sonuç ilk bakışta H4-dis ile çelişiyor gibi görünse de iki test farklı şeyleri ölçer. H4-dis modelin kutusuna, yani tanı koyduğu yere dayanır. H4 ise EigenCAM'in ürettiği, sınıfa ve tanıya özgü olmayan genel etkinlik haritasına dayanır. Gözle kontrolde bu haritanın görüntüye yayılmış bir kenar ve doku deseni olduğu ve görüntü kenarlarında parlak bir şerit taşıdığı görüldü (§8.4.4). Uzmanın birkaç yumuşak lekeden oluşan göz haritasıyla piksel piksel örtüşmemesi bu biçim farkıyla açıklanabilir. Bu açıklama sınanmadı: düşük benzerliğin ne kadarının açıklama yönteminden, ne kadarının modelden geldiği bu çalışmada ayrılmadı. EigenCAM tanıya özgü olmadığı için H4'ün sonucundan modelin karar mantığı hakkında bir sonuç çıkarılamaz.

Öğrenci kıyası (§8.4.8) bu yorumla uyumlu: tek bir öğrencinin göz haritası da uzmanınkine piksel düzeyinde az benziyor (CC medyanı 0,088). Piksel bazlı benzerlik iki insan gözlemci arasında bile düşük kalabiliyor; bu ölçütlerde düşük değer almak tek başına "yanlış yere bakmak" anlamına gelmiyor. Öğrenci verisi tek kişiye ait olduğu için bu yalnızca bir işarettir (V2).

**Kaçırılan periapikal lezyonlar.** Uzmanın en çok baktığı grup, modelin kaçırdığı periapikal lezyonlardır (medyan göz oranı 10,10; §8.4.2). Bu betimsel bir bulgudur ve test edilmedi. Yine de uzmanın açıkça dikkat ettiği lezyonların bir kısmını modelin bulamadığını gösteriyor; modelin geliştirilmesi gereken yer burasıdır.

**Sonuçları destekleyen yöntem kararları.** (1) Testler, grup tanımları ve dışlamalar sonuçlar görülmeden kaydedildi; plan sapması olmadı (§3.6). (2) Diş düzeyindeki sonuçlar, aynı röntgendeki dişlerin bağımsız olmamasına karşı görüntü düzeyinde küme bootstrap ile desteklendi; test ile güven aralığı H3'te de H4-dis'te de çelişmedi (§8.4.3, §8.4.5). (3) Her uzman sonucu iki taban haritayla karşılaştırıldı (§8.4.2). (4) Model kullanılmadan yapılan akıl sağlığı kontrolü, göz oranının ve koordinat hizalamasının beklenen yönde çalıştığını gösterdi (§8.4.7).

**Sonraki adımlar.** Piksel düzeyindeki soru için tanıya ya da kutuya özgü bir dikkat haritası (ör. kutuya özgü Grad-CAM; Selvaraju ve ark., 2017) EigenCAM'den daha uygun bir adaydır. Kenar şeridinin etkisi, ayarları tanımlanan ama yapılmayan D-25 keşif analiziyle ölçülebilir (§8.3.6). Birden çok uzmanın göz verisiyle uzmanlar arası değişkenlik ölçülebilir; diğer tanılar etiketlendiğinde analiz çürük ve derin çürük sınıflarına genişletilebilir.

**Özet.** Modelin doğru bulguları, uzmanın dikkatinin yoğunlaştığı dişlerde; bu ilişki önceden kayıtlı testlerle ve güçlü bir etkiyle gösterildi (H3, H4-dis). Buna karşılık EigenCAM dikkat haritası uzmanın bakışını piksel düzeyinde yansıtmıyor (H4). Bu çalışmanın "model doğru sebeple mi biliyor?" sorusuna cevabı şudur: kutu düzeyinde modelin doğru bulguları uzmanın dikkatiyle örtüşüyor; modelin iç gerekçesini uzmanla karşılaştırmak için ise tanıya özgü bir açıklama yöntemi gerekiyor.

## 9. Sınırlılıklar

Her bölümün kendi sınırlılıkları, bölüm sırasıyla:

### 9.1 Veri ve dikkat haritaları (bölüm 2, 7)

- **Sınıf dengesizliği:** DENTEX tanı bulucu eğitim setinde `çürük` ile `periapikal lezyon` arasında 13,9× fark vardır; DENTEX val (50 görüntü) içinde yalnızca 9 periapikal lezyon kutusu bulunduğundan tek kutuluk değişimler doğrulama skorunu oynatır.
- **Sızıntı ve açık test uyuşmazlığı:** 86 sızıntılı görüntü çıkarıldıktan sonra DENTEX test (164 görüntü) kalmıştır; ayrıca test etiketlerinde `derin çürük` sınıfı yer almamaktadır.
- **CLAHE temel koşusu:** Karşılaştırılan temel `tani_v8s_1024` koşusu 30 Kasım ön çalışmasına ait olduğundan tek koşulu bu deneyden genelleyici sonuç çıkarılmamalıdır.
- **693'lük kadran seti:** Yalnızca kadran etiketi içeren 693 görüntü eğitimde kullanılmadığı için indirilmemiş ve sızıntı kontrolüne dahil edilmemiştir.
- **EigenCAM kenar etkisi:** Sınıf hedeflemeyen EigenCAM (`model.15`) haritalarında PCA işaret belirsizliği ve sınır etkisi nedeniyle görüntü kenarlarında parlak şerit gözlenebilmektedir.
- **Tufts sınıf kapsamı ve örneklem sınırı:** Tufts veri setinde `çürük` ve `derin çürük` etiketleri bulunmadığından dış test yalnızca `periapikal lezyon` için yapılabilmektedir; bu nedenle hata panellerindeki bulgular diğer tanı sınıflarına genellenemez. Hata panelleri kategori başına rastgele 6 görüntüyle (`n=18`) nitel inceleme amaçlıdır.

### 9.2 Diş bulucu (bölüm 3)

- Model Hafta 1 eğitimidir; pilot eğitim ve K1'in son dönüşümüyle yeniden eğitim yapılmadı (aynı %90/%10 bölme, seed 42).
- Rapor eşiği aynı 63 görüntülük doğrulama setinde seçildi; doğrulama sayıları iyimserdir, tarafsız ölçüm test setindedir.
- Son işlem net olarak skoru az da olsa düşürüyor; kural eşiği (`bosluk_carpani` 1,5) doğrulamada ayarlanmadı.
- Son işlem kadran hatasını (ör. 45 yerine 35) düzeltmez.
- Gelecek çalışma: son işlemin yalnızca tekrar eden numaraları çözmesi (sıra kuralı yok); ±1 kaymalarını azaltmak için eksik
  diş boşluğunun daha iyi tanınması (eksik dişli çenelerde doğruluk %87,1); gömülü yirmilik dişler için ayrı ağırlık ya da
  daha düşük eşik.
- Tufts dikkat haritalarının bir kısmında en yüksek değer görüntü kenarındadır (EigenCAM kenar etkisi; 5 örnekten 3'ü).
- Değerlendirme diş kutusu düzeyindedir (32 FDI sınıfı, COCO); resmi DENTEX hiyerarşik değerlendirmesi uçtan uca akışta K6'dadır.

### 9.3 Tanı bulucu ve dental rapor (bölüm 4)

- **Val seti küçük (50 görüntü).** Eşik seçimleri ve sınıf sonuçları belirsizlik içerir; periapikal lezyon yalnızca 9 kutuya
  dayanır. Eşikler val'de seçildiği için val skorları iyimserdir; tarafsız ölçüm DENTEX testidir (8.4): genel AP50 0,539'dan
  0,491'e indi.
- **Birleştirme eşiği seçilmedi, varsayıldı.** Tarama val'de düz çıktı (bütün eşiklerde %94,9); 0,30 bir ölçümden değil,
  varsayılandan geliyor.
- **Kâhin deneyi iyimserdir.** Gerçek kutular yalnızca tanılı dişler için var; diş bulucunun payı en fazla bu kadardır.
- **İki ayrı AP hesabı var.** Sınıf tablosu Ultralytics ile, birleşik skor ve DENTEX skoru kendi kodumuz ve pycocotools ile
  üretildi; tablolar arası doğrudan karşılaştırma yapılmamalıdır.
- **Model 35. dönemden sonra ezberliyor.** Veri artırma ya da daha büyük model bu sınırı değiştirebilir; bu çalışmada yalnızca
  daha büyük model (YOLOv8m) denendi.
- **DENTEX test setinde derin çürük etiketi yok** (bölüm 2); test tanı düzeyi val ile ve yarışma sonuçlarıyla doğrudan
  kıyaslanamaz, 66 derin çürük bulgusu hata sayıldı.
- **Test hata analizi tek koşudur** (164 görüntü, son işlemli raporlar). Val → test farkının kaynağı (8.6) test sonucu
  görüldükten sonra incelendi; ön dişlerdeki düşük numara skorunun diş bulucudan mı birleştirmeden mi geldiği ayrılmadı.

### 9.4 Altyapı ve DENTEX değerlendirmesi (bölüm 5)

- **Derin çürük etiketi yok.** Açık test etiketlerinde bu sınıf yok; tanı düzeyinde puanlanmadı, kadran ve numara düzeyinde bu sınıfın tahminleri çoğunlukla yanlış alarm sayıldı. Tanı düzeyi yarışmayla doğrudan kıyaslanamaz.
- **Test seti 164 görüntü.** 86 görüntü eğitimle çakıştığı için çıkarıldı. Nadir sınıflarda (periapikal lezyon: 53 kutu) bir kutunun sonucu değiştirmesi mümkündür; güven aralığı hesaplanmadı.
- **Etiket farkı.** Açık test etiketleri yarışmanınkiyle aynı olmayabilir; kıyas yaklaşık etiketlidir.
- **Değerlendirme kodu doğrudan sınanmadı.** Resmi konteyner çalıştırılıp sayısal karşılaştırma yapılmadı; eşdeğerlik kodun okunmasına dayanır.
- **"Küretaj" gibi sınıflar yanlış alarm sayıldı.** Bu sınıflardaki doğru olabilecek tahminler skoru düşürmüş olabilir.
- **Tek koşu.** Test seti bir kez kullanıldığı için farklı rastgele tohumlarla değişkenlik ölçülmedi.
- **Klinik iddia yoktur.** Sonuçlar bir araştırma prototipinin DENTEX test setindeki ölçümleridir; model hekimin yerine geçmez.

### 9.5 Tufts dış testi (bölüm 6)

1. "Başka hastanede çalışıyor mu?" sorusu Tufts'ta **yalnızca periapikal lezyon** için cevaplanabiliyor. Çürük ve derin çürük için karşılaştırılacak etiket yok.
2. Gömülü diş için ölçülen şey, gömülü diş tespiti değil, "lezyonlu gömülü diş" duyarlılığıdır. Örnek sayısı da azdır (46 görüntü).
3. Tufts uzmanı her lezyonu işaretlemiş olmayabilir. Bu yüzden yanlış alarm sayısı ana ölçüt olarak kullanılmadı.
4. "Değiyor" kuralı gevşektir: Lezyonu komşu dişe atfeden bir bulgu da doğru sayılabilir. Bu etki katı ölçütle ayrıca raporlandı. DENTEX tarafındaki karşılığı §8.2'dedir.
5. Tufts röntgenleri DENTEX'tekilerden küçüktür (1615 × 840). Kurum ve çözünürlük farkının duyarlılığa etkisi bu çalışmada birbirinden ayrılamıyor; zıt yönde etkiler birbirini gizlemiş de olabilir.
6. Süt dişleri değerlendirme dışında tutuldu. Karışık dişlenmeli (çocuk) röntgenlerde numaralandırma doğruluğu yalnızca kalıcı dişlerle ölçüldü.
7. Uzman etiketleri tek bir uzmana, öğrenci etiketleri tek bir öğrenciye aittir.
8. Tufts'taki hata analizi yalnızca periapikal lezyonu kapsar. Buna K1'in hata panelleri (18 örnek, seed 42; `results/hata_analizi/secilen_ornekler.csv`) ve §8.1'deki gözle inceleme dahildir. Tufts'ta başka tanı etiketi olmadığı için bu gözlemler çürük ve derin çürüğe genellenemez.
9. DENTEX testi ile karşılaştırma yalnızca 53 DENTEX lezyonuna dayanır ve iki veri setinin etiketleri farklı kurallarla yapılmıştır: DENTEX kutusu dişi ya da bir bölümünü, Tufts maskesi yalnızca lezyonu işaretler. Güven aralıkları lezyonları birbirinden bağımsız sayar.

### 9.6 Uzman göz analizi (bölüm 8)

- **Tek uzman:** Her röntgen için tek bir uzman göz haritası vardır; uzmanlar arası değişkenlik ölçülemez. Öğrenci verisi de tek bir kişiye aittir; öğrenci kıyası bir grubu temsil etmez (V2).
- **Zamansız harita:** Göz haritası bakışın toplam yoğunluğudur. "Uzman önce şuraya baktı" gibi sıra yorumları yapılamaz. Bakış noktası olmadığı için nokta tabanlı ölçütler de kullanılamaz (V1).
- **Haritanın üretimi belgelenmemiş:** Tufts göz haritalarının nasıl üretildiği (örneğin bulanıklaştırma çekirdeğinin genişliği) belgelenmemiştir (`docs/TUFTS_VERI_YAPISI.md` §3). Geniş bir bulanıklaştırma, yoğunluğu kutu dışına taşırarak küçük dişlerde oranı düşürebilir.
- **Bağımsızlık:** Aynı röntgendeki dişler bağımsız değildir (D-14). Mann–Whitney bağımsızlık varsayar; bu yüzden her diş düzeyi sonuç görüntü düzeyinde küme bootstrap ile birlikte verilir.
- **Komşu dişler:** Diş kutuları örtüşebilir; aynı göz yoğunluğu birden çok dişin oranına girebilir. Oranlar diş başına yorumlanır, toplanmaz. Bir periapikal lezyonun birden çok dişe değmesi V6 ile sınırlandırıldı.
- **Dikkat haritası ≠ göz haritası:** EigenCAM, modelin bir katmanındaki etkinliğin özetidir; modelin "nereye baktığının" doğrudan ölçüsü değildir. Benzerlik iki haritanın aynı bölgeleri öne çıkarıp çıkarmadığını gösterir, nedensellik göstermez.
- **EigenCAM sınıfa ve tanıya özgü değil:** Harita, katman etkinliğinin ilk temel bileşenidir (Muhammad ve Yeasin, 2020); belirli bir tanının gerekçesini göstermez. Bu yüzden H4'teki düşük benzerlik "model tanı koyarken uzmanın baktığı yere bakmıyor" diye okunamaz (§4.4). Tanıya özgü bir dikkat haritası (ör. kutuya özgü Grad-CAM, Selvaraju ve ark., 2017; isteğe bağlı K2-J paketi) üretilmedi (K2-J, K6 kararıyla ⏭️, 2026-12-13) ve önceden kayıtlı H4'e girmez.
- **Harita biçimi ve kenar etkisi:** EigenCAM haritası yaygın bir kenar ve doku haritası, uzman göz haritası ise birkaç yumuşak leke. Model dikkat haritalarında görüntü kenarı boyunca parlak bir şerit de var (EigenCAM kenar etkisi, K2'nin S10 notu). Piksel bazlı ölçütler (CC, SIM, KL) bu biçim farklarına duyarlıdır. Bunları düzelten bir duyarlılık analizi önceden kayıtlı değildir; D-25 kapsamında yalnızca keşif olarak planlandı, yapılmadı (isteğe bağlıydı, K6 kararıyla bırakıldı) (§3.6).
- **Dış testin kapsamı:** Tufts'ta çürük ve derin çürük etiketi yoktur; gruplar ekip kararına göre sınırlı tanıları içerir (`PROJECT_STATUS.md` §8 madde 10).
- **Yalnızca periapikal lezyon:** S9'daki `dogru`, `yanlis_alarm` ve `kacirilan` satırlarının hepsi periapikal lezyondur (`results/tufts/eslesme.csv`, `dentex_tani`), çünkü Tufts'ta DENTEX tanılarından yalnızca bu etiketlidir. K1'in Tufts hata analizinde de incelenen 6 yanlış alarm ve 6 kaçırılan örneğin hepsi periapikal sınıftadır (`rapor/bolumler/K1_veri.md`, `results/hata_analizi/secilen_ornekler.csv`). Bu yüzden göz analizi ve hata analizi bulguları çürük ve derin çürük sınıflarına genellenemez.
- **KL'deki ε:** Önceden kayıtlı değer veri görülmeden değiştirildi (§3.6); değişikliğin gerekçesi ve ölçümü test planında kayıtlıdır.

## 10. Sonuç

Her bölümün ana bulgusu:

- **Veri (bölüm 2):** DENTEX test setinin 86 görüntüsü eğitim setiyle birebir aynıydı; çıkarılınca 164 görüntü kaldı.
  CLAHE ön işleme doğrulama setinde anlamlı bir fark göstermedi (AP50 +0,008).
- **Diş bulucu (bölüm 3):** Doğrulama setinde AP50 0,940; en zayıf dişler üst çenenin sağ premolar ve molarlarıdır.
- **Tanı bulucu (bölüm 4):** Gömülü diş güvenilir biçimde bulunuyor, çürük en zor sınıf. Asıl kayıp sınıf karışıklığı değil,
  bulgunun hiç görülmemesi. Kâhin deneyi sistemin sınırının tanı bulucuda olduğunu gösteriyor.
- **DENTEX testi (bölüm 4, 5):** Genel AP50 0,491. Doğrulama ile test arasındaki farkın çoğu iki setin etiket şemasından
  gelir; aynı koşulda fark 0,009.
- **Dış test (bölüm 6):** Periapikal lezyon duyarlılığı Tufts'ta 0,212, DENTEX testinde 0,226; zayıflık modelin kendi veri
  setinde de var. Numaralandırma Tufts'ta yüksek doğrulukta (%91,5 doğru numara).
- **Dikkat haritaları (bölüm 7):** EigenCAM sınıfa özgü değildir ve görüntü kenarında parlak bir şerit üretir.
- **Uzman göz analizi (bölüm 8):** Modelin doğru bulguları uzmanın dikkatinin yoğunlaştığı dişlerde; EigenCAM haritası uzman
  bakışını piksel düzeyinde yansıtmıyor.

Genel değerlendirme: diş bulucu dişleri ve numaralarını iyi buluyor (testte eşleşen bulguların yalnız 15/336'sında numara
yanlış); yine de DENTEX testinde numara düzeyi AP50 0,328 ile en düşük skordur ve bunun bir kısmı etiketsiz derin çürük
tahminlerinden gelir (§4.8.6). Sistem gömülü dişi güvenilir biçimde tanıyor; çürük ve
periapikal lezyonda bulguların çoğunu kaçırıyor. Geliştirmenin önceliği tanı bulucunun duyarlılığıdır. Modelin karar
gerekçesini uzmanla piksel düzeyinde karşılaştırmak için tanıya özgü bir açıklama yöntemi gerekir. Bu sonuçlar bir
araştırma prototipine aittir; klinik kullanım hakkında bir sonuç çıkarılmamalıdır.

## Kaynaklar

- Bylinskii, Z., Judd, T., Oliva, A., Torralba, A., Durand, F. (2019). What Do Different Evaluation Metrics Tell Us About
  Saliency Models? IEEE Transactions on Pattern Analysis and Machine Intelligence, 41(3), 740–757.
- Efron, B., Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall.
- Hamamci, I. E., Er, S., Simsar, E., Yuksel, A. E., Gultekin, S., Ozdemir, S. D., Yang, K., Li, H. B., Pati, S.,
  Stadlinger, B., ve ark. (2023a). DENTEX: An Abnormal Tooth Detection with Dental Enumeration and Diagnosis Benchmark
  for Panoramic X-rays. arXiv:2305.19112. https://doi.org/10.48550/arXiv.2305.19112
- Hamamci, I. E., Er, S., Simsar, E., Sekuboyina, A., Gundogar, M., Stadlinger, B., Mehl, A., Menze, B. (2023b).
  Diffusion-Based Hierarchical Multi-label Object Detection to Analyze Panoramic Dental X-Rays. MICCAI 2023,
  Lecture Notes in Computer Science, 389–399. Springer. https://doi.org/10.1007/978-3-031-43987-2_38
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics, 6(2), 65–70.
- Jocher, G., Chaurasia, A., Qiu, J. (2023). YOLO by Ultralytics (sürüm 8.0.0). https://github.com/ultralytics/ultralytics
  (Bu çalışmada 8.4.225 kullanıldı.)
- Kerby, D. S. (2014). The simple difference formula: An approach to teaching nonparametric correlation. Comprehensive
  Psychology, 3, 11.IT.3.1. https://doi.org/10.2466/11.IT.3.1
- Lin, T.-Y., Maire, M., Belongie, S., ve ark. (2014). Microsoft COCO: Common Objects in Context. ECCV 2014, Lecture Notes
  in Computer Science 8693, 740–755. https://doi.org/10.1007/978-3-319-10602-1_48
- Mann, H. B., Whitney, D. R. (1947). On a test of whether one of two random variables is stochastically larger than the
  other. Annals of Mathematical Statistics, 18(1), 50–60. https://doi.org/10.1214/aoms/1177730491
- Muhammad, M. B., Yeasin, M. (2020). Eigen-CAM: Class Activation Map using Principal Components. IJCNN 2020, 1–7.
  https://doi.org/10.1109/IJCNN48605.2020.9206626
- Panetta, K., Rajendran, R., Ramesh, A., Rao, S. P., Agaian, S. (2022). Tufts Dental Database: A Multimodal Panoramic
  X-Ray Dataset for Benchmarking Diagnostic Systems. IEEE Journal of Biomedical and Health Informatics, 26(4), 1650–1659.
- Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., Batra, D. (2017). Grad-CAM: Visual Explanations from
  Deep Networks via Gradient-Based Localization. ICCV 2017, 618–626.
- Wilcoxon, F. (1945). Individual comparisons by ranking methods. Biometrics Bulletin, 1(6), 80–83.
  https://doi.org/10.2307/3001968
- Zuiderveld, K. (1994). Contrast Limited Adaptive Histogram Equalization. P. S. Heckbert (Ed.), Graphics Gems IV
  içinde (474–485). Academic Press.

Metin içinde ek harf almayan "Hamamci ve ark. (2023)" DENTEX veri seti makalesini (2023a) gösterir.

## Ek A. Terim sözlüğü

Bütün bölümlerde aynı terim kullanılır.

| Terim | Tanım |
|---|---|
| tanı bulucu | 4 tanı sınıfını bulan YOLOv8s modeli |
| diş bulucu | 32 FDI sınıfında diş kutusu bulan YOLOv8s modeli |
| çürük, derin çürük, periapikal lezyon, gömülü diş | DENTEX'in dört tanısı |
| FDI numarası | İki basamaklı diş numarası (11–48) |
| birleştirme | Tanı kutusuna diş numarası atanması (IoU eşiğiyle) |
| eşleştirme (dış test) | Tufts'ta model bulgusunun uzman lezyonuyla "değiyor" kuralına göre karşılaştırılması (bölüm 6) |
| dental rapor | Görüntü başına dental rapor JSON'u (S6) ve görseli |
| rapor eşiği (`conf_rapor`) | Dental rapora girecek bulguların en düşük güveni |
| AP eşiği (`conf_ap = 0,001`) | AP hesabında kullanılan eşik; rapor eşiğiyle karıştırılmaz |
| doğrulama seti (val) | Eşik ve model seçiminin yapıldığı set |
| test seti | Yalnız bir kez, nihai koşuda kullanılan set |
| sızıntı | Test görüntüsünün eğitim setinde de bulunması |
| dış test | Hiç ayar yapılmadan başka kurumun verisinde (Tufts) ölçüm |
| dikkat haritası | EigenCAM / Grad-CAM çıktısı |
| göz haritası | Tufts'taki uzman ya da öğrenci bakış yoğunluğu |
| AP50, AP (0,50:0,95), duyarlılık, kesinlik | COCO tanımları |
