# Diş bulucu ve numaralandırma

> Sahibi: K2 · Rapor bölümü (K2-G1) · Sürüm: 2026-12-13 (akşam: Tufts numara hataları, K2-F eklendi)

Bu bölüm, panoramik röntgende her dişi bulup FDI numarası veren diş bulucuyu, numara hatalarını düzeltmek için
yazılan kural tabanlı son işlemi, rapor eşiğinin seçimini ve modelin dondurulmasını anlatır. Bütün sayılar DENTEX
numaralandırma setinin doğrulama bölmesinden (63 görüntü, 1821 diş kutusu) gelir; test sonucu ayrı bölümdedir (K6-F).

### Model ve eğitim

Diş bulucu, 32 sınıflı (FDI 11–48) tek bir YOLOv8s modelidir (D-01, D-02). Sınıf numarası
`(kadran − 1) × 8 + (diş − 1)` ile FDI'ya çevrilir (`src/common/fdi.py`, D-03). Eğitim DENTEX'in numaralandırma
alt setiyle yapıldı: 571 eğitim ve 63 doğrulama görüntüsü, seed 42 ile %90/%10 bölme (D-04).

Ayarlar `configs/dis_bulucu.yaml` dosyasındadır: `imgsz` 1024, `degrees` 5, `mosaic` 1,0, erken durma sabrı 20.
**Yatay çevirme kapalıdır (`fliplr` = 0).** Bir panoramiği aynalamak hastanın sağ ve sol dişlerinin yerini
değiştirir; 16 numaralı diş görüntüde 26'nın yerinde görünür ama etiketi 16 kalır. Bu yüzden ortak eğitim
sarmalayıcısı `fliplr` sıfırdan farklıysa ya da ayar dosyasında yoksa hata verir (`src/train/egit.py`, `ayar_oku`).

Eğitim Colab T4'te yaklaşık dönem başına 1 dakika sürdü. Doğrulama mAP50'si 10. dönem civarında 0,93'e çıkıp
plato yaptı; eğitim kayıpları düşmeye devam ederken doğrulama dfl kaybı 11. dönemden sonra yükseldi, yani hafif
aşırı öğrenme başladı. Erken durma en iyi dönem olarak 11'i seçti ve eğitim 31. dönemde durdu (Şekil X:
`results/dis_bulucu/egitim_egrisi.png`).

| Deney | Doğrulama mAP50 | mAP50–95 | En iyi dönem | Veri |
|---|---|---|---|---|
| `dis_v8s_1024` | 0,940 | 0,558 | 11 (31'de durdu) | DENTEX val, 63 görüntü |

Kaynak: `results/deneyler/K2.csv`, `results/dis_bulucu/egitim_sonuclari.csv`

### Diş başına sonuç

Ön dişlerde AP50 0,98–1,00 arasındadır. En zayıf dişler üst çenenin hastaya göre sağ tarafındaki premolar ve
molarlardır: 15 (0,851), 14 (0,870), 16 (0,872), 17 (0,881). Üst yirmilik dişlerde (18, 28) duyarlılık yüksek ama
kesinlik düşüktür (28'de 0,652): model bu bölgede olmayan dişi de bulmaya meyillidir (Şekil X:
`results/dis_bulucu/dis_ap_haritasi.png`).

Kaynak: `results/dis_bulucu/sinif_sonuclari.csv` (DENTEX val, 63 görüntü)

### Çıkarım ve son işlem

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

### Rapor eşiği ve son işlemin etkisi

Rapor eşiği (`conf`) 0,10–0,60 arasında taranarak doğrulama setinde seçildi. Doğruluk ölçütü: tahmin kutusu, IoU ≥ 0,5
ve aynı FDI numarasıyla bir gerçek kutuya eşleşirse doğrudur. Her iki akışta da en yüksek F1 0,35'tedir.

| Akış (conf 0,35) | Kesinlik | Doğru numara oranı | F1 | Tekrar eden numara |
|---|---|---|---|---|
| `agnostic_nms` | 0,918 | 0,907 | 0,913 | 14 |
| `agnostic_nms` + `son_islem` | 0,913 | 0,900 | 0,906 | 0 |

Kaynak: `results/dis_bulucu/esik_taramasi.csv` (DENTEX val, 63 görüntü); Şekil X: `results/dis_bulucu/esik_taramasi.png`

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

### Uçtan uca katkı

Tanı bulucuyla birleştirildiğinde doğru tanılanan bulguların %94,9'u doğru diş numarasını aldı (DENTEX val, 50 görüntü).
Kâhin deneyinde gerçek diş kutuları verildiğinde toplam skor 0,347'den 0,369'a çıktı; numaralandırma düzeyinde
AP50 0,456'dan 0,566'ya yükseldi. Diş bulucunun hatası numaralandırma düzeyinde görünür ama toplam skorda küçük
kalır; sistemin asıl sınırı tanı bulucudur.

Kaynak: `results/tani_bulucu/iou_esik_secimi.csv`, `results/dentex_hata/kahin_deneyi.csv` (K3)

### Dondurulmuş model

| Alan | Değer |
|---|---|
| Ağırlık | `<KOK>/weights/dis_bulucu_final.pt` (= `dis_bulucu_h1.pt`, Drive'da salt okunur) |
| MD5 | `07afd2a8fa45b2f62498b928bf28fe09` |
| Eşikler | `configs/esik_dis.yaml`: conf 0,35 · iou 0,7 · `agnostic_nms` açık · imgsz 1024 |
| Tarih | 2026-12-12 |

Kaynak: `results/dis_bulucu/final_agirlik.md`

### Tufts'ta numara hataları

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

### Eğitim altyapısı

Ortak eğitim sarmalayıcısı `egit()` (K2, K3 ve K1 kullanır) Colab'da Drive'a doğrudan yazarken çöküyordu: paylaşılan
klasöre kısayolla yazılınca `FileNotFoundError`, kişinin kendi Drive'ında bile ara sıra `OSError: [Errno 95]`. Eğitim
artık Colab'ın yerel diskine yazıyor ve her dönem sonunda ağırlıkları Drive'a kopyalıyor; kopya üç kez denenir ve
başarısız olsa da eğitim durmaz. Eğitim kesilirse `devam=True` gerekirse Drive yedeğini yerele alıp kaldığı dönemden
sürer. Bu, eğitim bilerek 3/30. dönemde öldürülüp 4/30'dan devam ettirilerek sınandı.

### Dikkat haritaları (Tufts)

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

### Sınırlılıklar

- Model Hafta 1 eğitimidir; pilot eğitim ve K1'in son dönüşümüyle yeniden eğitim yapılmadı (aynı %90/%10 bölme, seed 42).
- Rapor eşiği aynı 63 görüntülük doğrulama setinde seçildi; doğrulama sayıları iyimserdir, tarafsız ölçüm test setindedir.
- Son işlem net olarak skoru az da olsa düşürüyor; kural eşiği (`bosluk_carpani` 1,5) doğrulamada ayarlanmadı.
- Son işlem kadran hatasını (ör. 45 yerine 35) düzeltmez.
- Gelecek çalışma: son işlemin yalnızca tekrar eden numaraları çözmesi (sıra kuralı yok); ±1 kaymalarını azaltmak için eksik
  diş boşluğunun daha iyi tanınması (eksik dişli çenelerde doğruluk %87,1); gömülü yirmilik dişler için ayrı ağırlık ya da
  daha düşük eşik.
- Tufts dikkat haritalarının bir kısmında en yüksek değer görüntü kenarındadır (EigenCAM kenar etkisi; 5 örnekten 3'ü).
- Değerlendirme diş kutusu düzeyindedir (32 FDI sınıfı, COCO); resmi DENTEX hiyerarşik değerlendirmesi uçtan uca akışta K6'dadır.
