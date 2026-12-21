# Panoramik Röntgenlerde Diş Numaralandırma ve Tanı: Dış Test ve Uzman Göz Verisiyle Karşılaştırma

:: *Tooth Numbering and Diagnosis in Panoramic Radiographs: External Testing and Comparison with Expert Gaze Data*

:: **Büşra Yaşar, İkbal Kuga, Mehmet Emre Erdoğan, Alaattin Emre Erkuş, Kübra Tüten, Furkan Kızıltoprak**

## Özet

Panoramik diş röntgenine dayalı bir karar destek sisteminin bulguyu ilgili diş numarasıyla birlikte vermesi gerekir. Bu çalışmada, 32 FDI numarasında diş bulan ve dört tanıyı (çürük, derin çürük, periapikal lezyon, gömülü diş) tespit eden iki YOLOv8s modelinden oluşan bir sistem geliştirilmiş; sistem DENTEX test kümesinde, ayar yapılmadan Tufts Dental Database'de ve uzman göz verisiyle değerlendirilmiştir. Eğitim verisiyle birebir aynı 86 görüntü çıkarıldıktan sonra kalan 164 test görüntüsünde kadran, numara ve tanı düzeylerinde AP50 sırasıyla 0,595, 0,328 ve 0,551, ortalama AP50 0,491'dir; skorlar, yarışma betiğiyle sayısal olarak karşılaştırılmamış bir değerlendirme koduyla hesaplanmıştır. Periapikal lezyon duyarlılığı DENTEX testinde 0,226, Tufts'ta (217 lezyon) 0,212'dir; iki değer arasında anlamlı bir düşüş gösterilememiştir. Uzman, modelin doğru bulgularının olduğu dişlere yanlış alarm dişlerinden daha fazla bakmıştır (medyan göz oranı 6,94 ve 2,06); doğru gruptaki dişlerde lezyon bulunduğundan bu fark tek başına modelin uzmanla aynı gerekçeyle karar verdiğini göstermez. Buna karşılık sınıfa özgü olmayan EigenCAM dikkat haritası, uzman göz haritasına ortalama uzman haritasından daha az benzemiştir. Sonuçlar, sistemin temel sınırının tanı modelinin kaçırdığı bulgular olduğunu göstermektedir. Sistem bir araştırma prototipidir; klinik tanı iddiası taşımaz.

**Anahtar Kelimeler:** panoramik radyografi, diş numaralandırma, nesne tespiti, dış doğrulama, göz izleme, açıklanabilirlik

## Abstract

A decision support system for panoramic dental radiographs needs to report each finding together with the corresponding tooth number. In this study, a system consisting of two YOLOv8s models, one detecting teeth in 32 FDI classes and one detecting four diagnoses (caries, deep caries, periapical lesion, impacted tooth), was developed and evaluated on the DENTEX test set, on the Tufts Dental Database without any tuning, and against expert eye-tracking data. On the 164 test images remaining after removing 86 images identical to training data, AP50 was 0.595, 0.328 and 0.551 at the quadrant, enumeration and diagnosis levels, respectively, with a mean AP50 of 0.491; the scores were computed with evaluation code that was not numerically compared with the official challenge script. Sensitivity for periapical lesions was 0.226 on the DENTEX test set and 0.212 on Tufts (217 lesions); no significant drop could be shown between the two. The expert looked more at teeth with correct model findings than at teeth with false alarms (median gaze ratio 6.94 versus 2.06); since teeth in the correct group contain a lesion, this difference alone does not show that the model decides for the same reason as the expert. In contrast, the class-agnostic EigenCAM attention map was less similar to the expert gaze map than the average expert map. The results indicate that the main limitation of the system is the findings missed by the diagnosis model. The system is a research prototype and makes no claim of clinical diagnosis.

**Keywords:** panoramic radiography, tooth numbering, object detection, external validation, eye tracking, explainability

## 1. Giriş

Panoramik radyografi iki çeneyi tek görüntüde gösterir ve diş hekimliğinde ilk değerlendirme görüntülerinden biridir. Bir karar destek sisteminin çıktısının raporlamada kullanılabilmesi için görüntüde bir bulgu olduğunu söylemesi yetmez; bulgunun hangi dişte olduğunu da belirtmesi gerekir. DENTEX veri seti bu problemi hiyerarşik olarak tanımlar: her anormal diş bir kadran, kadran içinde bir diş numarası ve bir tanıyla etiketlenir [1]. Tek bir veri setinde ölçülen başarı ise modelin başka bir kurumun görüntülerinde nasıl davranacağını ve kararını hangi görüntü bölgelerine dayandırdığını göstermez.

Bu çalışmada, panoramik röntgende 32 FDI numarasında diş bulan ve dört tanıyı (çürük, derin çürük, periapikal lezyon, gömülü diş) tespit eden iki YOLOv8s modelinden oluşan bir sistem geliştirilmiştir. Tanı kutuları, en çok örtüştükleri diş kutusunun numarasıyla birleştirilerek görüntü başına bir dental rapor üretilir. Sistem DENTEX test kümesinde, ayar yapılmadan Tufts Dental Database'de ve uzman göz verisiyle değerlendirilmiştir.

Üç soru ele alınmıştır:

1. Sistem, eğitildiği veri setinin test kümesinde ne kadar başarılıdır?
2. Başka bir kurumun verisinde, ayar yapılmadan ne ölçüde genellenir?
3. Sistemin bulguları ve dikkat haritası, uzman radyoloğun baktığı bölgelerle ne ölçüde örtüşür?

Proje başlangıcında dört hipotez belirlenmiştir:

- **H1:** Diş numaralandırma, tanı koymaktan belirgin şekilde daha başarılı olacak (dişler büyük ve belirgin, çürükler küçük).
- **H2:** Tufts'a geçince duyarlılık düşecek; en çok küçük bulgularda (çürük) düşecek.
- **H3:** Modelin doğru tanı koyduğu dişlerde uzmanın göz oranı, yanlış tanılardakinden yüksek olacak.
- **H4:** Model, uzmanın ortalama bakış haritasından ("dişler hep ortada" bilgisi) daha iyi bir örtüşme gösterecek.

Çalışmanın mühendislik ve değerlendirme katkıları şunlardır:

- Diş numarası atanmış bulgu raporu üreten uçtan uca bir akış.
- Sızıntı kontrolü uygulanmış, modeli ve eşikleri testten önce dondurulmuş, tek çıkarım koşulu bir test protokolü.
- Hata türleri, kâhin deneyi ve etiket şeması karşılaştırmasıyla hata kaynaklarının incelenmesi.
- Periapikal lezyon üzerinde, ayar yapılmadan dış test.
- Model bulgularının uzman göz verisiyle, sonuçlar görülmeden yazılmış bir analiz planına göre karşılaştırılması.

Makalenin geri kalanı şöyle düzenlenmiştir. Bölüm 2 ilgili çalışmaları özetler. Bölüm 3 veri hazırlamayı, model mimarisini, eğitimi, ölçütleri ve test protokolünü anlatır. Bölüm 4 deneysel sonuçları, Bölüm 5 sonuçları, kısıtlamaları ve gelecek çalışmaları verir.

## 2. İlgili Çalışmalar

Bu bölümde konuyla ilgili çalışmalar altı başlıkta özetlenmiş, ardından bu çalışmayla birlikte Tablo 1'de karşılaştırılmıştır.

**Diş tespiti ve numaralandırma.** Panoramik röntgenlerde diş tespiti ve numaralandırma çoğunlukla evrişimli sinir ağlarıyla ele alınmıştır. Tuzoff ve ark., 1352 yetişkin röntgeniyle eğittikleri, tespit için Faster R-CNN, numaralandırma için VGG-16 ve dişlerin dizilişine dayalı kurallar kullanan sistemlerinde 222 test görüntüsünde tespit duyarlılığını 0,9941, numaralandırma duyarlılığını 0,9800 olarak bildirmiştir [2]. Bilgir ve ark., Faster R-CNN tabanlı sistemlerinde 249 test görüntüsünde 0,9559 duyarlılık ve 0,9652 kesinlik elde etmiştir [3]. Yüksel ve ark., numaralandırmayı tedavi tespitiyle birleştiren DENTECT sisteminde numaralandırma için %89,4, tedavi tespiti için %59,0 AP bildirmiştir [4]. Bu çalışmalardaki sayılar farklı veri setleri ve ölçütlerle elde edilmiştir.

**Hiyerarşik tanı kıyaslaması.** DENTEX, numaralandırmayı anormal diş tanısıyla birleştirir; MICCAI 2023'te düzenlenen yarışmaya 24 takım sonuç göndermiştir [1]. Temel model olarak kullanılan HierarchicalDet, bu hiyerarşik problemi difüzyon tabanlı bir nesne tespiti modeliyle ele alır [5]. Mei ve ark. diş numaralandırma ile hastalık tespitini tek ağda birleştiren YOLOv8 tabanlı YOLOrtho modelini önermiş; eğitimde DENTEX verisine ek olarak Tufts veri setinden yararlanmış, numaralandırma hatalarını doğrusal atamaya dayalı bir son işlemle düzeltmiş ve difüzyon tabanlı büyük modeli geçtiklerini bildirmiştir [6]. Yarışma makalesinde verilen sonuçlar içinde tanı düzeyinde en yüksek AP50 (0,602) bu temel modele aittir [1].

**Lezyon tespiti.** Ekert ve ark., panoramik röntgenlerden kesilmiş 2001 diş parçasında apikal lezyonu sınıflandıran bir ağ için 0,85 ROC eğrisi altı alan, 0,65 duyarlılık ve 0,87 özgüllük bildirmiştir [7]. Endres ve ark., 2902 panoramik röntgenle eğittikleri periapikal radyolusensi modelini 24 ağız ve çene cerrahıyla karşılaştırmıştır; 102 görüntülük test kümesinde model 0,51 duyarlılık ve 0,67 kesinlik vermiş, F1 ölçütünde cerrahların 14'ünü geçmiştir. Cerrahların ortalama duyarlılığı da 0,51'dir [8].

**Güncel çalışmalar (2024–2025).** Ticari Diagnocat sistemi iki çalışmada farklı sonuç vermiştir. Szabó ve ark., 357 panoramik röntgenden seçilen 616 dişte (yarısı belirgin periapikal lezyonlu) 0,78 duyarlılık ve 1,00 özgüllük bildirmiştir [9]. Kazimierczak ve ark. ise 49 hastanın 1223 dişinde, konik ışınlı BT üzerindeki uzman uzlaşısını referans aldıklarında panoramik görüntüde duyarlılığı %33,33 bulmuştur [10]. Şevik ve Mutlu, pediatrik panoramik röntgenlerde 644 görüntüyle YOLO sürümlerini karşılaştırmış; seçilen YOLOv11x, 150 görüntülük bağımsız dış testte 0,82 mAP50 ve çürükte %79 duyarlılık vermiştir [11].

**Kurumlar arası genellenme.** Zech ve ark., göğüs röntgeninde pnömoni taraması yapan ağların beş doğal karşılaştırmanın üçünde dış veride iç veriye göre daha düşük başarı gösterdiğini bildirmiştir [12]. Diş alanında Krois ve ark., bir Alman merkezinin panoramik röntgenleriyle eğitilen apikal lezyon modelinin F1 değerinin aynı merkezde %54,1 iken Hindistan'daki bir merkezin verisinde %32,7'ye düştüğünü göstermiştir [13].

**Veri setleri, açıklanabilirlik ve göz verisi.** Tufts Dental Database, 1000 panoramik röntgeni uzman etiketleri, göz izleme ve sesli düşünme kayıtlarıyla birlikte sunar [14]. Grad-CAM sınıfa özgü gradyanlardan [15], Eigen-CAM ise gradyan kullanmadan özellik haritalarının temel bileşenlerinden [16] dikkat haritası üretir. Saporta ve ark., göğüs röntgenlerinde Grad-CAM ve Eigen-CAM'in de içinde olduğu yedi yöntemi karşılaştırmış ve yedisinin de uzman kıyas çizgisinin anlamlı biçimde gerisinde kaldığını bildirmiştir [17]. Karargyris ve ark., tek bir radyoloğun 1083 göğüs röntgeni üzerindeki göz verisini yayımlamıştır [18].

**Çalışmaların karşılaştırılması.** Yukarıdaki çalışmalar ile bu çalışma Tablo 1'de özetlenmiştir. Veri, etiket ve ölçütler farklı olduğundan satırlar bir başarı sıralaması olarak okunmamalıdır.

**Tablo 1.** İlgili çalışmaların özeti.

| Çalışma | Veri | Görev ve yöntem | Bildirilen sonuç |
|---|---|---|---|
| Tuzoff ve ark. [2] | 1352 eğitim, 222 test röntgeni | Diş tespiti (Faster R-CNN), numaralandırma (VGG-16 ve kurallar) | Duyarlılık: tespit 0,9941; numara 0,9800 |
| Bilgir ve ark. [3] | 2482 röntgen, 249 test | Diş numaralandırma (Faster R-CNN) | Duyarlılık 0,9559; kesinlik 0,9652 |
| Yüksel ve ark. [4] | 1005 eğitim görüntüsü | Numaralandırma ve tedavi tespiti (DENTECT) | AP: numara %89,4; tedavi %59,0 |
| DENTEX temel modeli [1], [5] | DENTEX yarışma testi (250) | Hiyerarşik tespit (difüzyon tabanlı) | Tanı AP50 0,602 |
| Ekert ve ark. [7] | 2001 diş parçası | Apikal lezyon sınıflandırma | Duyarlılık 0,65; özgüllük 0,87 |
| Endres ve ark. [8] | 2902 eğitim, 102 test röntgeni | Periapikal radyolusensi tespiti | Duyarlılık 0,51; kesinlik 0,67 |
| Mei ve ark. [6] | DENTEX ve Tufts | Numaralandırma ve hastalık, tek ağ (YOLOrtho) | Difüzyon tabanlı modeli geçtiği bildirilmiş |
| Szabó ve ark. [9] | 357 röntgenden 616 diş | Periapikal lezyon (Diagnocat) | Duyarlılık 0,78; özgüllük 1,00 |
| Kazimierczak ve ark. [10] | 49 hasta, 1223 diş | Periapikal lezyon (Diagnocat), BT referanslı | Duyarlılık %33,33 |
| Şevik ve Mutlu [11] | 644 eğitim/seçim, 150 dış test (pediatrik) | Dört bulgu (YOLOv11x) | Dış testte mAP50 0,82; çürük duyarlılığı %79 |
| Krois ve ark. [13] | İki merkez, 650'şer röntgen | Apikal lezyon, merkezler arası test | F1: %54,1'den %32,7'ye |
| Bu çalışma | DENTEX; Tufts (1000) | İki YOLOv8s ile numaralı tanı, dış test, göz analizi | Tanı AP50 0,551 (164 test); Tufts periapikal duyarlılık 0,212 |

## 3. Yöntem

Çalışmanın genel akışı 3.9'da, sistemin adımları ise 3.2'de verilmiştir. Bu bölümde sırasıyla veri ve ön işleme (3.1), model mimarisi (3.2), iki model (3.3 ve 3.4), birleştirme (3.5), ölçütler (3.6), test protokolü (3.7) ve göz analizi (3.8) anlatılmıştır.

### 3.1 Veri Seti ve Ön İşleme

Bu çalışmada iki veri seti kullanılmıştır: eğitim, doğrulama ve iç test için DENTEX [1], dış test ve göz analizi için Tufts Dental Database [14]. Veriler aşağıdaki adımlarla modellere uygun hâle getirilmiştir.

**1) Etiket dönüşümü.** DENTEX eğitim ve doğrulama etiketleri (COCO benzeri JSON; kadran, diş ve tanı alanları) YOLO etiket biçimine dönüştürülmüştür. Kadran q (1–4) ve kadran içi diş sırası d (1–8) Denklem 1 ile FDI numarasına çevrilir; böylece diş bulucu 32 sınıflı bir problemdir. Tanı sınıfları sıra numarasıyla değil adıyla eşlenmiştir.

$$ \mathrm{FDI} = 10\,q + d, \quad q \in \{1,2,3,4\}, \; d \in \{1,\ldots,8\} $$ {1}

**2) Boyutlandırma ve normalizasyon.** Görüntüler Ultralytics [19] veri hattında en-boy oranı korunarak kenar dolgusuyla 1024 × 1024 piksele getirilir ve piksel değerleri [0, 1] aralığına ölçeklenir (Denklem 2). Panoramik röntgenlerin boyutları farklıdır (ör. 1316 piksel yüksekliğinde, 2700 piksel civarı genişlikte); bu nedenle tüm görüntüler aynı işlemden geçirilir.

$$ I_{\mathrm{in}} = \frac{\mathrm{Letterbox}(I,\, 1024)}{255} $$ {2}

**3) Veri bölme.** Diş bulucu için 634 numaralandırma görüntüsü %90 / %10 oranında, görüntü düzeyinde (tohum 42) bölünmüştür (571 eğitim, 63 doğrulama). Tanı bulucu için resmî bölme korunmuştur (705 eğitim, 50 doğrulama). Test için herkese açık 250 görüntülük LabelMe etiketleri kullanılmıştır. Bölmeler Şekil 1'de gösterilmiştir.

**4) Sızıntı kontrolü ve test etiketleri.** Eğitim görüntüleriyle birebir aynı olan test görüntüleri çıkarılmış (aşağıda), test etiketlerinden DENTEX tanı listesinde karşılığı olmayan kutular değerlendirme dışı bırakılmıştır.

**5) Veri artırma.** Eğitimde ±5° döndürme ve mozaik artırması uygulanmıştır. Yatay çevirme kapatılmıştır, çünkü aynalama sağ ve sol diş numaralarını yer değiştirir (ör. 46 numaralı dişin görüntüsü 36 etiketiyle kalırdı).

**6) Ön işleme denemesi.** LAB parlaklık kanalına uygulanan CLAHE [20] (kırpma sınırı 2,0; 8 × 8 karo) doğrulama setinde denenmiş, anlamlı kazanç sağlamadığı için kullanılmamıştır (4.1). Şekil 2'de etiketli bir eğitim görüntüsü ve CLAHE örneği verilmiştir.

![veri|11](sekiller/veri_bolme.png)

**Şekil 1.** Çalışmada kullanılan görüntülerin eğitim, doğrulama, test ve dış test kümelerine dağılımı.

![ornek|13](sekiller/veri_ornekleri.png)

**Şekil 2.** (a) DENTEX eğitim görüntüsünde FDI numaralı diş kutuları (train_358), (b) doğrulama görüntüsünde (val_45) özgün ve CLAHE uygulanmış hâl. Görseller DENTEX'ten türetilmiştir [1] (CC BY-NC-SA 4.0).

**DENTEX [1].** Tanı sınıflarının dağılımı Tablo 2'de verilmiştir ve belirgin biçimde dengesizdir. Test için kullanılan herkese açık LabelMe etiketlerinde derin çürük sınıfı yoktur.

**Tablo 2.** Tanı görüntülerinin ve kutularının dağılımı.

| Bölme | Görüntü | Çürük | Derin çürük | Periapikal lezyon | Gömülü diş |
|---|---|---|---|---|---|
| DENTEX eğitim | 705 | 2189 | 578 | 158 | 604 |
| DENTEX doğrulama | 50 | 101 | 32 | 9 | 40 |
| DENTEX test | 164 | 479 | — | 53 | 168 |
| Tufts (dış test) | 1000 | — | — | 217 | — |

**Sızıntı kontrolü.** 250 test görüntüsü, eğitim görüntüleriyle MD5 özeti üzerinden karşılaştırılmış ve birebir aynı olan 86 görüntü testten çıkarılmıştır. Algısal özetle bulunan iki şüpheli çift incelenmiş ve farklı hastalara ait olduğu değerlendirilmiştir. Ayrıca 50 tanı doğrulama görüntüsünün 18'i diş bulucunun numaralandırma verisinde de bulunmaktadır. Bu görüntüler tanı modeli tarafından görülmediği için korunmuştur; ancak uçtan uca doğrulama sonuçları bu nedenle iyimser olabilir.

**Tufts Dental Database [14].** 1615 × 840 piksellik 1000 röntgen, uzman anormallik maskeleri, numaralı diş etiketleri ve göz haritaları içerir. Veri başvuru ile erişime açılmaktadır. Yalnızca dış test ve göz analizinde kullanılmıştır. Çürük ve derin çürük etiketi bulunmadığından ana dış test ölçütü periapikal lezyondur.

### 3.2 Model Mimarisi

Sistem iki ayrı YOLOv8s [19] modelinden oluşur. YOLOv8s, görüntüden doğrudan sınıflı kutular üreten tek aşamalı bir nesne bulucudur. Her iki model de girdi olarak 1024 × 1024 × 3 boyutunda bir görüntü alır ve kutu, sınıf ve güven değerlerinden oluşan bir küme üretir (Denklem 3). Eğitimde Ultralytics varsayılan kaybı kullanılmıştır: kutu, sınıf ve dağılım odaklı (DFL) kayıp terimlerinin ağırlıklı toplamı (Denklem 4).

$$ f_\theta : \mathbb{R}^{H \times W \times 3} \rightarrow \{(b_k, c_k, s_k)\}_{k=1}^{K} $$ {3}

$$ \mathcal{L} = \lambda_{\mathrm{kutu}}\,\mathcal{L}_{\mathrm{kutu}} + \lambda_{\mathrm{sinif}}\,\mathcal{L}_{\mathrm{sinif}} + \lambda_{\mathrm{DFL}}\,\mathcal{L}_{\mathrm{DFL}} $$ {4}

Burada b_k kutuyu, c_k sınıfı, s_k güveni, λ ise kayıp ağırlıklarını gösterir. İki model aynı mimari ve aynı eğitim ayarlarıyla, yalnızca sınıf kümeleri ve verileri farklı olacak biçimde eğitilmiştir. Sistemin adımları Şekil 3'te gösterilmiştir.

![akis|13](sekiller/akis_semasi.png)

**Şekil 3.** İki aşamalı akış. Tanı kutuları diş numaralarıyla birleştirme adımında eşleştirilir.

### 3.3 Model 1: Diş Bulucu

Diş bulucu 32 FDI sınıfında diş kutuları üretir. Ön eğitimli YOLOv8s ağırlıklarından başlatılmıştır (Ultralytics 8.4.225). Görüntü boyutu 1024, yığın boyutu 8, en çok dönem sayısı 100, erken durma sabrı 20 ve tohum 42'dir; diğer eğitim ayarlarında Ultralytics varsayılanları kullanılmıştır. Eğitim Google Colab'da (T4 GPU) yapılmıştır. Ayarlar Tablo 3'te özetlenmiştir.

**Tablo 3.** Diş bulucunun eğitim ayarları.

| Parametre | Değer |
|---|---|
| Başlangıç ağırlığı | yolov8s.pt (ön eğitimli) |
| Sınıf sayısı | 32 (FDI) |
| Eğitim / doğrulama görüntüsü | 571 / 63 |
| Görüntü boyutu / yığın boyutu | 1024 / 8 |
| En çok dönem / erken durma sabrı | 100 / 20 |
| Durduğu dönem (en iyi dönem) | 31 (11) |
| Yatay çevirme / döndürme / mozaik | 0 / ±5° / 1,0 |
| Tohum | 42 |

Aynı dişe iki numara verilmesini azaltmak için sınıftan bağımsız bastırma (NMS) kullanılır. Ardından kural tabanlı son işlem uygulanır: her numara bir görüntüde en fazla bir kez geçer; numara kadran içinde orta hattan dışa doğru artar; komşu iki kutu merkezi arasındaki mesafe kadranın medyan komşu mesafesinin 1,5 katını aşarsa numara atlamasına izin verilir. Kurallar, değiştirilen kutuların güven toplamını en küçük yapan atamayı seçen dinamik programlamayla çözülür.

### 3.4 Model 2: Tanı Bulucu

Tanı bulucu dört tanı (çürük, derin çürük, periapikal lezyon, gömülü diş) için kutu üretir. Diş bulucuyla aynı ayarlarla, yalnızca sınıf kümesi ve verisi farklı olarak eğitilmiştir. Ayarlar Tablo 4'te verilmiştir.

**Tablo 4.** Tanı bulucunun eğitim ayarları.

| Parametre | Değer |
|---|---|
| Başlangıç ağırlığı | yolov8s.pt (ön eğitimli) |
| Sınıf sayısı | 4 |
| Eğitim / doğrulama görüntüsü | 705 / 50 |
| Görüntü boyutu / yığın boyutu | 1024 / 8 |
| En çok dönem / erken durma sabrı | 100 / 20 |
| Durduğu dönem (en iyi dönem) | 55 (35) |
| Yatay çevirme / döndürme / mozaik | 0 / ±5° / 1,0 |
| Tohum | 42 |

Tanı modeli için iki seçenek doğrulama setinde denenmiştir: LAB parlaklık kanalına uygulanan CLAHE ön işleme [20] (kırpma sınırı 2,0; 8 × 8 karo) ve daha büyük YOLOv8m modeli. Model seçimi AP50'ye göre yapılmıştır.

### 3.5 Birleştirme ve Dental Rapor

Her tanı kutusuna, örtüşmesi (IoU) en yüksek diş kutusunun numarası atanır. IoU 0,30'un altındaysa en yakın merkez kullanılır ve bulgu düşük güvenli olarak işaretlenir. Çıktı, görüntü başına bir dental rapordur. Çıkarımda iki modelde de güven eşiği 0,35 ve görüntü boyutu 1024'tür; diş bulucunun NMS IoU eşiği 0,7'dir.

Kural Denklem 5'te özetlenmiştir (d_j: j. diş kutusu, FDI(·): kutunun diş numarası).

$$ n(b) = \mathrm{FDI}\left(\mathrm{argmax}_{j}\; \mathrm{IoU}(b, d_j)\right), \quad \max_j \mathrm{IoU}(b, d_j) \geq 0{,}30 $$ {5}

### 3.6 Kayıp Fonksiyonu ve Ölçütler

Eğitim kaybı Denklem 4'te verilmiştir. Değerlendirmede örtüşme ölçütü olarak kesişim/birleşim oranı (IoU), kesinlik, duyarlılık, F1 ve ortalama kesinlik (AP) kullanılmıştır. P tahmin kutusunu, G gerçek kutuyu gösterir.

$$ \mathrm{IoU} = \frac{|P \cap G|}{|P \cup G|} $$ {6}

$$ \mathrm{Kesinlik} = \frac{TP}{TP + FP}, \qquad \mathrm{Duyarlılık} = \frac{TP}{TP + FN} $$ {7}

$$ F_1 = \frac{2 \cdot \mathrm{Kesinlik} \cdot \mathrm{Duyarlılık}}{\mathrm{Kesinlik} + \mathrm{Duyarlılık}} $$ {8}

$$ \mathrm{AP} = \int_0^1 p(r)\, dr, \qquad \mathrm{AP50}: \ \mathrm{IoU} \geq 0{,}5 $$ {9}

AP50:95, IoU eşiğinin 0,50'den 0,95'e kadar 0,05 adımla değiştirilmesiyle elde edilen AP değerlerinin ortalamasıdır [21]. DENTEX değerlendirmesinde AP, kadran, numara ve tanı düzeylerinde ayrı hesaplanır; "ortalama" bu üç düzeyin ortalamasıdır. Sınıf başına duyarlılık (rapor eşiğinde), gerçek kutuların kaçının doğru tanıyla bulunduğunu gösterir.

### 3.7 Test Protokolü ve İstatistik

Model ve eşik seçimleri doğrulama setinde yapılmış ve testten önce dondurulmuştur (rapor güven eşiği 0,35; AP hesabı için 0,001). Tanı rapor eşiği 0,10–0,60 aralığında F1 değerine göre seçilmiştir. Diş güven eşiği de aynı aralıkta F1 taramasıyla 0,35 olarak seçilmiştir. Birleştirme IoU eşiği 0,10–0,50 aralığında taranmış, sonuç değişmediği için 0,30 alınmıştır. Rapor eşiği taraması yalnızca tanı kutularını kullanır. Birleştirme taraması, kâhin deneyi ve doğrulama setindeki hata sayımı yapılırken diş bulucunun güven eşiği henüz dondurulmamıştı ve 0,25 kullanılmıştı; DENTEX testi ve Tufts dış testi 0,35 ile çalıştırılmıştır. DENTEX testinde çıkarım bir kez çalıştırılmış, son işlemli ve son işlemsiz sonuçlar aynı tahminlerden üretilmiştir. Ana sonuç son işlemli akıştır.

Değerlendirme DENTEX'in üç düzeyinde (kadran, numara, tanı) COCO ölçütleriyle [21] yapılmıştır. Yarışmanın konteynere bağlı betiği yerine aynı hesap yeniden uygulanmıştır. İki kod yalnızca okunarak karşılaştırılmış, sayısal eşdeğerlik sınanmamıştır. Test etiketlerinde derin çürük bulunmadığından tanı düzeyinde üç sınıf puanlanmıştır. Kadran ve numara düzeyinde derin çürük tahminleri kendi sınıflarında sayılmış ve eşleşecek kutu olmadığı için çoğunlukla yanlış alarm olmuştur. Herkese açık test etiketlerinde DENTEX tanı listesinde karşılığı olmayan 557 kutu (kanal, küretaj, çekim, kırık, sağlam) değerlendirme dışı bırakılmıştır; bu dişlerdeki model tahminleri yanlış alarm sayılır.

**Duyarlılık, hata türleri ve kâhin deneyi.** Sınıf başına duyarlılıkta yalnızca güveni rapor eşiğinde veya üzerinde olan, gerçek kutuyla aynı tanılı model kutuları dikkate alınır. IoU ≥ 0,5 ölçütünde model kutusu ile gerçek kutu birebir eşleştirilir. Hata türlerinde bulgular gerçek kutularla güven sırasına göre, sınıftan bağımsız olarak, IoU ≥ 0,5 koşuluyla birebir eşleştirilmiştir; eşleşen çiftler tanının ve numaranın doğruluğuna göre dört türe, eşleşmeyen gerçek kutular kaçırılan, eşleşmeyen bulgular yanlış alarm olarak ayrılmıştır. Kâhin deneyinde diş bulucunun çıktısı yerine gerçek tanılı diş kutuları verilmiştir.

**Dış test eşleştirmesi.** Model Tufts'ta yeniden eğitilmeden ve eşikleri değiştirilmeden çalıştırılmıştır. DENTEX tanı kutusu dişi, Tufts maskesi ise lezyonu çevrelediğinden ana ölçüt "değiyor" kuralıdır: tanı kutusu lezyon maskesiyle en az bir pikselde kesişiyorsa lezyon yakalanmış sayılır. Lezyonların çoğu birden fazla diş kutusuna değdiği için (217 lezyonun 158'i), bulgunun lezyonla en çok örtüşen dişte olmasını isteyen katı ölçüt de raporlanmıştır. Katı ölçütte lezyon, ancak onu yakalayan bulgunun kutusunun en çok örtüştüğü diş ile lezyon maskesinin en çok örtüştüğü kalıcı diş aynıysa yakalanmış sayılır; diş kimliği piksel örtüşmesiyle belirlendiği için numaralandırma hataları bu ölçüte karışmaz. Hiçbir dişe değmeyen lezyonlarda katı ölçüt ana ölçüte eşittir. Oranların %95 güven aralıkları Wilson yöntemiyle [22], iki oran farkının aralığı Newcombe yöntemiyle [23] hesaplanmıştır. Tufts'ta çürük ve derin çürük etiketi bulunmadığından bu sınıflardaki tahminler yanlış alarm sayılmamıştır. Perikoronal lezyon ile gömülü diş eşlemesi yalnızca keşif analizinde kullanılmıştır. Tufts görüntüleri DENTEX ile aynı ayarlarla (görüntü boyutu 1024, kenar dolgusu) modele verilmiştir. Tufts'taki Universal diş numaraları FDI'ye çevrilmiş, süt dişleri değerlendirme dışı bırakılmıştır. Aynı "değiyor" kuralı DENTEX testine de uygulanmıştır; orada model kutusu lezyon maskesiyle değil, aynı tanının gerçek kutusuyla karşılaştırılır. Komşu diş kutuları üst üste bindiği için kural DENTEX'te cömert olabilir: komşu dişe konan bir bulgu da yakalama sayılabilir.

**Numaralandırma doğruluğu.** Model diş kutuları Tufts kalıcı diş kutularıyla IoU ≥ 0,5 koşuluyla açgözlü biçimde birebir eşleştirilmiştir. Bulunma oranı eşleşen dişlerin tüm dişlere oranı, numara doğruluğu doğru FDI numarası alan dişlerin eşleşen dişlere oranı, kadran doğruluğu ise yalnızca kadran hanesinin doğruluğudur.

### 3.8 Göz Analizi

**Göz oranı**, diş kutusuna düşen uzman göz yoğunluğu payının, kutunun görüntü alanındaki payına bölümüdür; 1 değeri alanla orantılı bakışa karşılık gelir. Aynı oran iki taban haritada da hesaplanmıştır: ilgili röntgen dışarıda bırakılarak alınan uzman haritalarının ortalaması ve merkez ağırlıklı bir Gauss haritası (standart sapma, görüntü genişlik ve yüksekliğinin 0,25 katı).

Dişler dört gruba ayrılmıştır: *doğru* (model bulgusu lezyon maskesine değen; lezyon başına yalnızca en çok örtüşen diş), *yanlış alarm* (bulgu hiçbir maskeye değmeyen), *kaçırılan* (lezyon var, bulgu yok) ve *rastgele sağlıklı* (görüntü başına en çok iki diş). Aynı görüntüde aynı kutuya düşen satırlar bir kez sayılmıştır. Hiçbir dişe değmeyen 10 lezyon ile diş kutusu atanamayan 2 yanlış alarm bulgusu analiz dışında kalmıştır.

Model dikkat haritası, tanı modelinin model.15 katmanından EigenCAM ile çıkarılmıştır [16]. Katman, 10 DENTEX doğrulama görüntüsünde dört aday arasından, etiketli kutulara düşen dikkat payına göre seçilmiştir. Harita 1024 piksellik dolgulu girdiden özgün görüntü boyutuna geri ölçeklenmiş ve toplamı 1 olacak biçimde normalize edilmiştir. Benzerlik CC, SIM ve KL ölçütleriyle [24] ölçülmüştür (KL'de ε = 2,2 × 10⁻¹⁶).

Analiz planı, Tufts üzerindeki model çıktıları ve dikkat haritaları üretilmeden proje deposuna yazılmıştır; harici bir ön kayıt sistemine kaydedilmemiştir. Bazı uygulama ayrıntıları sonradan, ancak göz oranları hesaplanmadan önce eklenmiştir. Beş doğrulayıcı test tanımlanmıştır: doğru ve yanlış alarm dişleri arasında Mann–Whitney U testi [25] (H3); dikkat haritasının ortalama haritaya göre benzerliği için CC, SIM ve KL üzerinde Wilcoxon işaretli sıra testleri [26] (H4); modelin tanı koyduğu dişlerde uzman ve ortalama harita oranları arasındaki farkın görüntü medyanları üzerinde Wilcoxon testi (H4-dis). Testlere Holm düzeltmesi [27] uygulanmıştır. Aynı röntgendeki dişler bağımsız olmadığından güven aralıkları röntgen düzeyinde küme bootstrap ile (1000 tekrar, tohum 42) hesaplanmıştır [28]. Etki büyüklüğü rank-biserial korelasyondur [29].

Göz oranı (Denklem 10) ve harita benzerlik ölçütleri (Denklem 11–13) aşağıdaki gibi tanımlanır. G toplamı 1 olan uzman göz haritası, S ise karşılaştırılan harita (model, ortalama veya merkez haritası), B_k k. diş kutusu, A_k kutunun alanı, A görüntünün alanıdır.

$$ \mathrm{GO}_k = \frac{\sum_{(x,y) \in B_k} G(x,y)}{A_k / A} $$ {10}

$$ \mathrm{CC} = \frac{\mathrm{cov}(G, S)}{\sigma_G \, \sigma_S}, \qquad \mathrm{SIM} = \sum_i \min(G_i, S_i) $$ {11}

$$ \mathrm{KL} = \sum_i G_i \log\left(\varepsilon + \frac{G_i}{\varepsilon + S_i}\right) $$ {12}

CC ve SIM'de yüksek, KL'de düşük değer daha çok benzerlik gösterir; SIM ve KL için haritalar toplamı 1 olacak biçimde normalize edilmiştir.

### 3.9 Çalışmanın Genel Akışı

Veri hazırlama, eğitim, model ve eşiklerin dondurulması ve üç değerlendirme Şekil 4'te özetlenmiştir.

![calisma|12](sekiller/calisma_semasi.png)

**Şekil 4.** Çalışmanın genel akışı: veri hazırlama, eğitim, dondurma ve üç değerlendirme.

## 4. Deneysel Sonuçlar

Bu bölümde iki modelin eğitimi ve doğrulaması (4.1), DENTEX test sonuçları (4.2), hata analizi (4.3), Tufts dış testi (4.4) ve uzman göz analizi (4.5) sunulmaktadır. Test kümelerinde hiçbir ayar yapılmamış, model ve eşikler doğrulama setinde seçilip dondurulmuştur.

### 4.1 Eğitim ve doğrulama

Diş bulucu 31. dönemde durmuştur (en iyi dönem 11), tanı bulucu 55. dönemde (en iyi dönem 35). Ultralytics en iyi dönemi 0,1·AP50 + 0,9·AP50:95 ölçütüyle seçtiğinden, en iyi dönem doğrulama AP50'nin en yüksek olduğu dönemle aynı olmak zorunda değildir (diş bulucuda AP50 en yüksek 18. dönemde, 0,945). CLAHE ön işleme AP50'yi 0,563'ten 0,571'e çıkarmıştır; tek koşuda anlamlı bir fark görülmediği için ham görüntüler kullanılmıştır. YOLOv8m, AP50'de YOLOv8s'nin gerisinde (0,550 ve 0,563), AP50:95'te az önünde (0,367 ve 0,359) kalmıştır. Bu değerler eğitim kayıtlarından alınmıştır; Tablo 6 ise dondurulan ağırlıkla ayrıca yapılan doğrulamadan gelir (ortalama AP50 tabloda 0,569, eğitim kaydında 0,563). Diş bulucunun ve tanı bulucunun eğitim eğrileri sırasıyla Şekil 5 ve Şekil 6'dadır; iki modelin seçilmiş eğrileri Şekil 7'de karşılaştırılmıştır.

![disegri](../results/dis_bulucu/egitim_egrisi.png)

**Şekil 5.** Diş bulucunun eğitim ve doğrulama eğrileri (31 dönem; noktalı çizgi düzleştirilmiş eğridir).

![egri](../results/tani_bulucu/egitim_egrisi.png)

**Şekil 6.** Tanı bulucunun eğitim ve doğrulama eğrileri (55 dönem).

![karsilastir|13](sekiller/egri_karsilastirma.png)

**Şekil 7.** İki modelin eğitim kutu kaybı, doğrulama sınıf kaybı, AP50 ve AP50:95 eğrileri.

Diş bulucuda eğitim kutu kaybı 2,07'den 1,17'ye düşmüş, doğrulama AP50 ilk beş dönemde 0,29'dan 0,91'e çıkmış ve sonra 0,93–0,95 aralığında dengelenmiştir. Tanı bulucuda eğitim kutu kaybı 1,52'den 0,72'ye düşerken doğrulama sınıf kaybı en düşük değerine 17. dönemde (1,52) ulaşmış, sonra artmış ve 55. dönemde 2,28'e çıkmıştır; doğrulama AP50 ise dönemler arasında belirgin dalgalanmıştır. Eğitim kaybının azalıp doğrulama sınıf kaybının artması, küçük eğitim kümesinde (705 görüntü) aşırı uyum olasılığına işaret edebilir; bu ayrıca sınanmamıştır. Tanı bulucunun AP50 eğrisinin diş bulucunun çok altında seyretmesi, 4.2'deki ve 5.2'deki bulgularla aynı yöndedir.

Diş bulucu 63 doğrulama görüntüsünde AP50 0,940 ve AP50:95 0,558 vermiştir (eğitim kaydı). Rapor eşiğinde son işlem tekrar eden numaraları 14'ten 0'a indirmiş, ancak F1'i 0,913'ten 0,906'ya düşürmüştür (8 numara düzelmiş, 24 doğru numara bozulmuştur). COCO ölçütüyle AP50 ham çıktıda 0,931, sınıftan bağımsız NMS ile 0,909 iken son işlem eklenince 0,642'ye düşmüştür. Bu ikinci karşılaştırma güven eşiği 0,001'de yapılmıştır; son işlem bu kadar çok düşük güvenli kutu için tasarlanmamıştır. Tekrar eden numara raporda kabul edilemeyeceği için adım yine de akışta bırakılmıştır. Sonuçlar Tablo 5'te birlikte verilmiştir. Rapor güven eşiğinin doğru numara F1'ine etkisi Şekil 8'de, diş başına doğrulama AP50 Şekil 9'dadır.

**Tablo 5.** Diş bulucu, DENTEX doğrulama (63 görüntü).

| Akış | Güven eşiği | AP50 | AP50:95 | F1 | Tekrar eden numara |
|---|---|---|---|---|---|
| Ham çıktı | 0,001 | 0,931 | 0,555 | — | — |
| Sınıftan bağımsız NMS | 0,001 | 0,909 | 0,542 | — | — |
| Sınıftan bağımsız NMS + son işlem | 0,001 | 0,642 | 0,366 | — | — |
| Sınıftan bağımsız NMS | 0,35 | — | — | 0,913 | 14 |
| Sınıftan bağımsız NMS + son işlem | 0,35 | — | — | 0,906 | 0 |

![disesik|12](../results/dis_bulucu/esik_taramasi.png)

**Şekil 8.** Diş bulucunun rapor güven eşiği taraması (DENTEX doğrulama, 63 görüntü): doğru numara F1'i, son işlemsiz ve son işlemli.

![disap|14](sekiller/dis_ap50_harita.png)

**Şekil 9.** Diş başına AP50 (DENTEX doğrulama, 63 görüntü, 1821 diş kutusu). En düşük değerler üst çenede, hastanın sağındaki küçük azı ve azı dişlerindedir (15: 0,85; 14 ve 16: 0,87).

Tanı bulucunun sınıf başına sonuçları Tablo 6'dadır. En yüksek AP50 gömülü dişte, en düşük çürüktedir. Örnek bir sistem çıktısı Şekil 12'de verilmiştir.

**Tablo 6.** Tanı bulucu, DENTEX doğrulama (50 görüntü). Kesinlik ve duyarlılık, sınıfların ortalama F1 değerini en yüksek yapan eşikte verilmiştir (rapor eşiği değildir).

| Sınıf | Kesinlik | Duyarlılık | AP50 | AP50:95 |
|---|---|---|---|---|
| Çürük | 0,515 | 0,396 | 0,394 | 0,270 |
| Derin çürük | 0,788 | 0,438 | 0,580 | 0,381 |
| Periapikal lezyon | 1,000 | 0,437 | 0,458 | 0,272 |
| Gömülü diş | 0,737 | 0,900 | 0,841 | 0,532 |
| Ortalama | — | — | 0,569 | 0,364 |

Rapor eşiğinde her sınıfın gerçek kutularının ne kadarının bulunduğu Şekil 11'de, rapor eşiğinin kesinlik, duyarlılık ve F1'e etkisi Şekil 10'da verilmiştir.

![esiktani|11](sekiller/esik_tani.png)

**Şekil 10.** Tanı bulucunun rapor güven eşiği taraması (DENTEX doğrulama, 182 gerçek kutu).


![bulunma](sekiller/sinif_bulunma.png)

**Şekil 11.** Tanı bulucu, DENTEX doğrulama (rapor eşiği 0,35): gerçek kutuların doğru tanıyla bulunan, başka tanıyla bulunan ve kaçırılan payı. Çubuk içindeki sayılar kutu sayısıdır.

![ornek](../results/tani_bulucu/ornek_rapor_val_0.jpg)

**Şekil 12.** DENTEX doğrulama görüntüsünde örnek dental rapor (val_0). Görsel DENTEX'ten türetilmiştir [1] (CC BY-NC-SA 4.0).

Kâhin deneyinde diş bulucunun çıktısı yerine gerçek tanılı diş kutuları verildiğinde numara düzeyi AP50 0,456'dan 0,566'ya, ortalama AP 0,347'den 0,369'a çıkmıştır. Gerçek kutular yalnızca hastalıklı dişler için bulunduğundan bu değer bir üst sınır olarak okunmalıdır. Kâhin deneyi ayrı bir koşu olduğu için doğrulama değerleri 4.3'tekilerden son basamakta farklıdır (numara AP50 0,456 ve 0,451). Doğru tanılanan bulguların %94,9'u doğru diş numarasını almıştır. Bu uçtan uca değerler 3.1'de belirtilen 18 görüntüyü içerir.

### 4.2 DENTEX testi

Üç düzeydeki sonuçlar Tablo 7'de, doğrulama ile karşılaştırması Şekil 13'tedir. En düşük değerler numara düzeyindedir. Son işlem olmadan numara AP50 0,335, ortalama AP50 0,494'tür; son işlem testte de katkı sağlamamıştır.

**Tablo 7.** DENTEX testi (164 görüntü), son işlemli akış.

| Düzey | AP | AP50 | AP75 | AR |
|---|---|---|---|---|
| Kadran | 0,397 | 0,595 | 0,470 | 0,722 |
| Numara | 0,227 | 0,328 | 0,275 | 0,583 |
| Tanı | 0,374 | 0,551 | 0,456 | 0,632 |
| Ortalama | 0,333 | 0,491 | 0,401 | 0,646 |

![ap](sekiller/dentex_ap50.png)

**Şekil 13.** DENTEX doğrulama ve test kümelerinde AP50 (son işlemli akış).

Sınıf başına duyarlılık Tablo 8'de ve Şekil 14'tedir. Çürükte IoU ≥ 0,5 ile "değiyor" kuralı arasındaki fark büyüktür; bu, bazı tahminlerin gerçek kutuyla yeterli IoU'ya ulaşmadan kesiştiğini gösterir. Nedeni incelenmemiştir.

**Tablo 8.** DENTEX testinde sınıf başına duyarlılık (rapor eşiği 0,35).

| Tanı | Gerçek kutu | IoU ≥ 0,5 | Değiyor |
|---|---|---|---|
| Çürük | 479 | 0,317 | 0,551 |
| Periapikal lezyon | 53 | 0,189 | 0,226 |
| Gömülü diş | 168 | 0,893 | 0,899 |

![sinif](sekiller/sinif_duyarlilik.png)

**Şekil 14.** Sınıf başına duyarlılık, doğrulama ve test (rapor eşiği 0,35, IoU ≥ 0,5). Testte derin çürük etiketi yoktur.

Sonuçlar yarışmada bildirilen değerlerle Tablo 9'da yan yana verilmiştir [1]. Yarışma skorları 250 gizli görüntüde hesaplanmış, bu çalışmada ise 164 açık görüntü kullanılmış ve derin çürük puanlanamamıştır; sınıf listesi ve değerlendirme kodu da farklıdır. Bu nedenle tablo yaklaşık bir karşılaştırmadır ve sıralama olarak okunmamalıdır.

**Tablo 9.** DENTEX yarışma sonuçlarıyla yaklaşık karşılaştırma (AP50).

| Sonuç | Kadran | Numara | Tanı |
|---|---|---|---|
| Altı takımda en yüksek [1] | 0,684 | 0,511 | 0,573 |
| Altı takımda en düşük [1] | 0,284 | 0,172 | 0,260 |
| HierarchicalDet, temel model [1] | 0,651 | 0,476 | 0,602 |
| Bu çalışma | 0,595 | 0,328 | 0,551 |

### 4.3 Hata analizi

Rapor eşiğindeki hata türleri Tablo 10'dadır. İki kümede de başlıca hatalar kaçırılan bulgular ve yanlış alarmlardır. Testte eşleşen 336 bulgunun yalnızca 15'inde numara yanlıştır; kaçırılan 364 bulgunun 320'si çürüktür. Doğrulama setindeki karışıklık matrisi (Şekil 15) aynı örüntüyü gösterir: 101 çürüğün 56'sı hiç bulunmamıştır.

**Tablo 10.** Rapor eşiğinde hata türleri.

| Tür | Doğrulama (182 gerçek kutu) | Test (700 gerçek kutu) |
|---|---|---|
| Doğru | 94 | 295 |
| Doğru diş, yanlış tanı | 11 | 26 |
| Doğru tanı, yanlış numara | 3 | 12 |
| İkisi de yanlış | 2 | 3 |
| Kaçırılan | 72 | 364 |
| Yanlış alarm | 64 | 218 |

![karisik](../results/tani_bulucu/karisiklik_matrisi.png)

**Şekil 15.** Tanı bulucunun DENTEX doğrulama setindeki sütun bazında normalize karışıklık matrisi (yatay eksen gerçek, dikey eksen tahmin; "background" kaçırılan ve yanlış bulguları gösterir).

Hata türlerinden her biri için DENTEX testinden birer örnek Şekil 16'da gösterilmiştir. Örnekler, güveni en yüksek hatalar (kaçırılanlarda en büyük gerçek kutular) arasından seçilmiştir; bu nedenle hata türlerinin tipik değil, belirgin örnekleridir.

![hata|13](sekiller/hata_ornekleri.png)

**Şekil 16.** DENTEX test görüntülerinden hata örnekleri. Görseller DENTEX'ten türetilmiştir [1] (CC BY-NC-SA 4.0).

Ortalama AP50 doğrulamadan teste 0,539'dan 0,491'e, numara düzeyinde 0,451'den 0,328'e inmiştir. Eşleşen bulgularda numara hatası az olduğundan bu düşüş esas olarak yanlış FDI atamasıyla açıklanmamaktadır. Test sonucu görüldükten sonra, hiçbir ayar değiştirilmeden yapılan analizde iki etken öne çıkmıştır. Birincisi etiket şemasıdır: derin çürük her iki kümede de dışarıda bırakıldığında ortalama AP50 doğrulamada 0,514, testte 0,504'tür. İkincisi, aynı koşulda numara düzeyinde kalan farktır (0,416 ve 0,348); bazı diş numaralarının doğrulama skorları çok az sayıda kutuya dayanmaktadır.

Tanı bulucunun rapor eşiği doğrulama setinde 0,10 ile 0,60 arasında taranmıştır (182 gerçek kutu). Eşik 0,35'ten 0,10'a indirildiğinde duyarlılık 0,544'ten 0,648'e çıkmış, buna karşılık kesinlik 0,569'dan 0,375'e düşmüş ve görüntü başına yanlış alarm 1,50'den 3,94'e yükselmiştir.

### 4.4 Tufts dış testi

Periapikal lezyon sonuçları Tablo 11'de ve Şekil 17'dedir. DENTEX testi ile Tufts arasındaki duyarlılık farkı 0,014'tür (%95 güven aralığı −0,095 – 0,152).

**Tablo 11.** Periapikal lezyon duyarlılığı (DENTEX testi 164, Tufts 1000 görüntü).

| Veri seti ve ölçüt | Yakalanan / lezyon | Duyarlılık | %95 güven aralığı |
|---|---|---|---|
| DENTEX test, değiyor | 12 / 53 | 0,226 | 0,135 – 0,355 |
| Tufts, değiyor | 46 / 217 | 0,212 | 0,163 – 0,271 |
| Tufts, katı ölçüt | 30 / 217 | 0,138 | 0,099 – 0,190 |

![lezyon](sekiller/lezyon_duyarlilik.png)

**Şekil 17.** Periapikal lezyon duyarlılığı ve %95 güven aralıkları.

Yakalanan 46 lezyonun 16'sında bulgu lezyona değmekle birlikte en çok örtüşen dişe atanmamıştır. Modelin Tufts'taki 123 periapikal bulgusunun 56'sı bir lezyona değmiş, 67'si hiçbirine değmemiştir. Tufts uzmanı her lezyonu işaretlememiş olabileceğinden yanlış alarm sayısı temkinle yorumlanmalıdır. Keşif amaçlı bir analizde, perikoronal lezyon etiketli 48 bölgenin 40'ına modelin "gömülü diş" bulgusu değmiştir (0,833; %95 güven aralığı 0,704 – 0,913). İki etiket eşdeğer olmadığından bu değer gömülü diş duyarlılığı olarak okunmamalıdır.

**Numaralandırma.** Numaralı kalıcı diş bulunan 968 röntgendeki 25.254 dişin 22.408'i bulunmuş (%88,7), bunların 20.495'ine doğru numara verilmiştir (%91,5); kadran doğruluğu %99,7'dir. Yanlış numaraların %94,9'u aynı kadranda komşu dişe kaymadır. Son işlemin numarasını değiştirdiği 728 dişte doğruluk %31,0, değiştirmediği 21.680 dişte %93,5'tir. İki grup rastgele atanmadığı için bu fark tek başına son işlemin etkisinin büyüklüğü değildir; yine de doğrulama ve test sonuçlarıyla aynı yöndedir. Etiketli diş sayısı 28'den az olan 392 görüntüde numara doğruluğu %87,1, en az 28 olan 576 görüntüde %93,3'tür. Hata türleri ve gruplar Şekil 18'de gösterilmiştir.

![numara](sekiller/numara_hatalari.png)

**Şekil 18.** Tufts numaralandırma (968 görüntü): (a) yanlış numara türleri, (b) gruplara göre doğru numara oranı.

### 4.5 Uzman göz analizi

Dört grubun göz oranları Tablo 12 ve Şekil 19'da, doğrulayıcı testler Tablo 13'te verilmiştir.

**Tablo 12.** Medyan göz oranı [%95 güven aralığı] (Tufts; 968 görüntü, 2189 diş).

| Grup | Diş | Uzman haritası | Ortalama harita | Merkez haritası |
|---|---|---|---|---|
| Doğru | 30 | 6,94 [6,01; 8,22] | 1,64 | 1,66 |
| Yanlış alarm | 64 | 2,06 [1,14; 3,55] | 1,56 | 1,88 |
| Kaçırılan | 161 | 10,10 [9,03; 11,11] | 1,81 | 1,93 |
| Rastgele sağlıklı | 1934 | 1,14 [1,08; 1,22] | 1,65 | 2,14 |

![goz](../results/analiz/goz_orani_gruplar.png)

**Şekil 19.** Dört diş grubunda göz oranının dağılımı (Tufts). 1 değeri alanla orantılı bakışa karşılık gelir.

**Tablo 13.** Tufts üzerinde doğrulayıcı testler (Holm düzeltmeli).

| Hipotez | Test | n | İstatistik | p (Holm) | r |
|---|---|---|---|---|---|
| H3 | Mann–Whitney U | 30 ve 64 diş | U = 1727 | 1,0 × 10⁻⁹ | +0,80 |
| H4-CC | Wilcoxon, eşleşmiş | 1000 görüntü | W = 231 | 2,0 × 10⁻¹⁶⁴ | −0,999 |
| H4-SIM | Wilcoxon, eşleşmiş | 1000 görüntü | W = 14 | 1,7 × 10⁻¹⁶⁴ | −1,000 |
| H4-KL | Wilcoxon, eşleşmiş | 1000 görüntü | W = 0 | 1,7 × 10⁻¹⁶⁴ | +1,000 |
| H4-dis | Wilcoxon, tek örneklem | 87 görüntü | W = 551 | 8,0 × 10⁻⁹ | +0,71 |

Grup medyanları güven aralıklarıyla Şekil 20'de karşılaştırılmıştır.

![gozga](sekiller/goz_orani_ga.png)

**Şekil 20.** Medyan göz oranı ve röntgen düzeyinde küme bootstrap %95 güven aralığı (Tufts, 968 görüntü, 2189 diş). Kesikli çizgi alanla orantılı bakışı gösterir.

Uzman, modelin doğru bulgularının olduğu dişlere yanlış alarm dişlerinden daha fazla bakmıştır (medyan fark 4,87; %95 güven aralığı 3,07 – 6,78). En yüksek medyan, modelin kaçırdığı lezyonlu dişlerdedir (betimsel). Modelin tanı koyduğu dişlerde uzman oranı, ortalama haritanınkinden yüksektir (görüntü medyanlarının medyanı +2,28).

Dört aday katmanın EigenCAM haritaları Şekil 21'de bir doğrulama görüntüsü üzerinde gösterilmiştir. Haritaların dağılımı katmanlar arasında belirgin biçimde farklıdır; tek görüntüye dayandığı için bu şekil katman seçimini kanıtlamaz, yalnızca farkı gösterir.

![katman|14](../results/dikkat/katman_karsilastirma.png)

**Şekil 21.** Aday katmanların (model.9, 15, 18, 21) EigenCAM haritaları (DENTEX doğrulama, val_15; yeşil kutular etiketli tanı kutuları). Seçilen katman model.15'tir. Görsel DENTEX'ten türetilmiştir [1] (CC BY-NC-SA 4.0).

10 doğrulama görüntüsüyle yapılan katman seçiminde, seçilen model.15 katmanında etiketli kutulara düşen dikkat payı ortalama %7,0'dir (alana göre beklenenin 1,31 katı); diğer üç adayda %2,5 ile %5,0 arasındadır.

EigenCAM haritası uzman haritasına ortalama haritadan üç ölçütte de daha az benzemiştir (Tablo 14, Şekil 22). Merkez haritasıyla keşif karşılaştırmaları da aynı yöndedir.

**Tablo 14.** Uzman göz haritasına benzerlik (Tufts; medyan, 1000 görüntü).

| Ölçüt | Model dikkat haritası | Ortalama harita | Merkez haritası |
|---|---|---|---|
| CC (yüksek daha iyi) | −0,030 | 0,462 | 0,311 |
| SIM (yüksek daha iyi) | 0,252 | 0,508 | 0,445 |
| KL (düşük daha iyi) | 7,11 | 0,80 | 1,00 |

![benz](sekiller/benzerlik.png)

**Şekil 22.** Model, ortalama ve merkez haritalarının uzman göz haritasına benzerliği (medyan, 1000 görüntü).

## 5. Sonuç ve Değerlendirme

### 5.1 Genel Değerlendirme

Bu çalışmada diş numarası atanmış bulgu raporu üreten iki aşamalı bir sistem geliştirilmiş ve iç test, dış test ve uzman göz verisiyle değerlendirilmiştir. Dış veride bulunan dişlerin %91,5'ine doğru numara verilmiş, tanı tarafında ise çürük ve periapikal lezyon bulgularının çoğu kaçırılmıştır (IoU ≥ 0,5 ölçütüyle duyarlılık çürükte 0,317, periapikal lezyonda 0,189; "değiyor" kuralıyla sırasıyla 0,551 ve 0,226). Uzman dikkati modelin doğru bulgularının olduğu dişlerde yoğunlaşmış, ancak EigenCAM haritası uzman bakışını yansıtmamıştır.

### 5.2 Tartışma

**Sınırlayıcı bileşen tanı modelidir.** Hata türleri, karışıklık matrisi ve kâhin deneyi aynı yönü göstermektedir: kayıp çoğunlukla bulgunun üretilmemesinden kaynaklanır. Gömülü dişte test duyarlılığı 0,893 iken çürükte 0,317, periapikal lezyonda 0,189'dur. Periapikal lezyondaki zayıflığın olası nedenlerinden biri eğitim örneğinin azlığıdır (158 kutu); bu ayrıca sınanmamıştır. Çürük eğitimde en sık sınıf olduğu için bu sınıftaki zayıflık yalnızca örnek sayısıyla açıklanamaz.

**Kaçırılan bulgular yalnızca eşik seçiminden kaynaklanmamaktadır.** Doğrulama setinde eşik 0,10'a indirildiğinde bile 182 bulgunun 64'ü bulunamamakta, yanlış alarmlar ise iki katından fazlasına çıkmaktadır. Olası nedenler arasında, geniş panoramik görüntülerin 1024 piksele küçültülmesiyle küçük lezyon ayrıntılarının kaybolması, çürüğün düşük kontrastlı görünümü ve etiket tutarlılığı sayılabilir; bu çalışmada bunların hiçbirinin etkisi ayrı olarak ölçülmemiştir. Denenen iki değişiklik, CLAHE ile kontrast iyileştirme ve daha büyük YOLOv8m modeli, belirgin bir kazanç sağlamamıştır.

**Genellenme dar bir soru üzerinde değerlendirilebilmiştir.** Dış test yalnızca periapikal lezyon için mümkündür ve duyarlılık iki veri setinde de düşüktür. Benzer duyarlılık, sistemin iyi genellendiği anlamına gelmez.

H2'de beklenen düşüş periapikal lezyonda desteklenmemiştir; DENTEX testinde yalnızca 53 lezyon bulunduğundan düşüş olmadığı da söylenemez. H2'nin çürüğe ilişkin kısmı, Tufts'ta çürük etiketi bulunmadığı için sınanamamıştır.

**Diş düzeyi ve piksel düzeyi sonuçlar farklıdır.** Modelin doğru bulgularının olduğu dişlerde uzman dikkati yoğunlaşmış, buna karşılık EigenCAM haritası uzman haritasına benzememiştir. İki analiz farklı nesneleri ölçer: ilki model kutularına, ikincisi sınıfa özgü olmayan bir dikkat haritasına dayanır. Haritalarda görüntü kenarları boyunca gözlenen parlak şeridin ve biçim farkının etkisi ölçülmemiştir. Sonuç, "model tanı koyarken uzmanın baktığı yere bakmıyor" biçiminde yorumlanmamalıdır. Saporta ve ark. da göğüs röntgenlerinde dikkat haritası yöntemlerinin uzman kıyasının gerisinde kaldığını bildirmiştir [17]; ancak onların ölçütü ve görevi bu çalışmadakinden farklıdır. Göz oranı sonucunun da bir yorum sınırı vardır: doğru gruptaki dişlerde tanım gereği lezyon bulunduğundan göz oranı farkı modelin uzmanla aynı gerekçeyle karar verdiğini göstermez. Taban haritalarda doğru ve yanlış alarm grupları birbirine yakın olduğundan farkın yalnızca diş konumuyla açıklanması ise olası görünmemektedir.

### 5.3 Literatürle karşılaştırma

Aşağıdaki karşılaştırmalar farklı veri, etiket ve ölçütlere dayandığı için yöntemlerin üstünlük sıralaması olarak okunmamalıdır.

**DENTEX yarışması.** Tablo 9'da bu çalışmanın tanı ve kadran AP50 değerleri, yarışma makalesinde verilen en düşük ve en yüksek değerlerin arasında; numara AP50 değeri ise aralığın alt kısmındadır [1]. Test görüntüleri, sınıflar ve değerlendirme kodu farklı olduğundan bundan bir üstünlük veya sıra sonucu çıkarılamaz.

**Numaralandırma.** Yalnızca diş tespiti ve numaralandırmaya odaklanan çalışmalar, kendi test kümelerinde 0,95'in üzerinde duyarlılık bildirmiştir [2], [3]. Bu çalışmada Tufts'ta dişlerin %88,7'si bulunmuş, bulunanların %91,5'ine doğru numara verilmiştir; yani tüm dişlerin %81,2'si hem bulunmuş hem doğru numaralanmıştır. Bu değerler başka bir kurumun verisinde ve yeniden eğitim yapılmadan ölçülmüştür; ayrıca diş bulucu 571 görüntüyle eğitilmiştir. Bu etkenlerin farka katkısı ayrı ayrı ölçülmemiştir.

**Periapikal lezyon.** Duyarlılığımız (DENTEX 0,226; Tufts 0,212), Endres ve ark.'nın bildirdiği 0,51'in [8] ve Ekert ve ark.'nın diş parçası sınıflandırmasında bildirdiği 0,65'in [7] belirgin biçimde altındadır. Tufts'ta periapikal bulgularımızın 123'te 56'sı (0,455) bir lezyona değmiştir; bu oran Endres ve ark.'nın 0,67'lik kesinliğiyle aynı tanıma dayanmaz. Güncel çalışmalarda panoramik görüntüde bildirilen duyarlılık geniş bir aralıktadır: seçilmiş dişlerde 0,78 [9], konik ışınlı BT referans alındığında 0,333 [10]. Referans standardı ve örneklem seçimi sonucu belirgin biçimde etkileyebildiği için bu değerler bizimkilerle doğrudan karşılaştırılamaz. Eğitim verisinin küçüklüğü (158 lezyon kutusu) olası bir nedendir, ancak sınanmamıştır.

**Dış test.** Krois ve ark. merkez değişince belirgin bir düşüş bildirmiştir [13]; bu çalışmada periapikal duyarlılıkta anlamlı bir düşüş gösterilememiştir. İki sonuç doğrudan çelişmez: iç test duyarlılığımız zaten düşüktür, test kümesindeki lezyon sayısı azdır ve kullanılan ölçütler farklıdır.

### 5.4 Hipotezlerin değerlendirilmesi

**H1** için sonuç ölçüme bağlıdır ve istatistiksel olarak sınanmamıştır. Doğrulama setlerinde diş bulucunun AP50 değeri (0,940, eğitim kaydı) tanı bulucunun sınıf ortalamasından (0,569) yüksektir; bu, hipotezle uyumludur, ancak iki değer farklı görüntü kümeleri ve görevler üzerinde ölçülmüştür. DENTEX testinin hiyerarşik değerlendirmesinde ise numara düzeyi AP50 (0,328) tanı düzeyinden (0,551) düşüktür. **H2** periapikal lezyonda desteklenmemiş, çürükte sınanamamıştır. **H3** desteklenmiştir; yorum sınırı 5.2'de belirtilmiştir. **H4** desteklenmemiştir: model dikkat haritası ortalama haritadan daha az örtüşmüştür.

### 5.5 Kısıtlamalar

- Her model tek tohumla eğitilmiş, tohumlar arası değişkenlik ölçülmemiş ve AP değerleri için güven aralığı hesaplanmamıştır.
- Test kümesi 164 görüntüdür; etiketler yarışmanın etiketleri değildir ve derin çürük değerlendirilememiştir.
- Karşılığı olmayan test etiketleri (ör. küretaj, kanal) değerlendirilmemiş, bu dişlerdeki tahminler yanlış alarm sayılmıştır.
- Duyarlılık güven aralıkları lezyonları bağımsız sayar; görüntü içi kümelenme hesaba katılmamıştır.
- Değerlendirme kodu yarışma betiğiyle sayısal olarak karşılaştırılmamıştır.
- 50 doğrulama görüntüsünün 18'i diş bulucunun verisinde de bulunmaktadır.
- Katman seçimi 10 görüntüye dayanır ve istatistiksel olarak sınanmamıştır.
- Tufts'ta ana ölçüt yalnızca periapikal lezyondur; "değiyor" kuralı gevşektir; çözünürlük ve kurum etkileri ayrıştırılmamıştır.
- Göz analizi tek uzmana ve zaman bilgisi içermeyen haritalara dayanır. Radyologların inceleme alışkanlıkları farklı olabileceğinden sonuçlar uzmanların genel davranışına genellenemez.
- Tanı modeliyle karşılaştırılacak, aynı koşullarda eğitilmiş bağımsız bir temel model yoktur.
- Sistem klinik kullanım için sınanmamıştır.
- Doğrulama setindeki birleştirme eşiği taraması, kâhin deneyi ve hata sayımında diş bulucu güven eşiği testtekinden farklıdır (0,25 ve 0,35).

### 5.6 Gelecek çalışmalar

Gelecek çalışmalar için öncelikler şunlardır: tanı bulucunun duyarlılığını daha yüksek giriş çözünürlüğü, parçalı (karo) çıkarım ve küçük nesnelere yönelik çok ölçekli özellik çıkarımıyla artırmayı denemek; Faster R-CNN ve RT-DETR gibi farklı model ailelerini aynı eğitim ve test koşullarında temel model olarak karşılaştırmak; en az üç tohumla eğitip ortalama ve standart sapma vermek, AP ve duyarlılık güven aralıklarını görüntü düzeyinde yeniden örneklemeyle hesaplamak; uçtan uca değerlendirmeyi diş bulucunun görmediği görüntülerde yinelemek; son işlemi yalnızca tekrar eden numaraları çözecek biçimde sadeleştirmek; Grad-CAM gibi sınıfa özgü açıklama yöntemlerini daha geniş bir katman seçimi örneklemiyle sınamak ve kenar dikkat yoğunluğunun etkisini ölçmek; göz analizini birden fazla uzmanla genişletmek ve değerlendirme kodunu resmî yarışma betiğiyle karşılaştırmak.

## Etik, Veri ve Kod Erişimi

Bu çalışma yalnızca anonimleştirilmiş DENTEX (herkese açık) ve Tufts Dental Database (başvuru ile erişilebilen) veri setleri üzerinde yürütülmüştür; yeni hasta verisi toplanmamıştır. DENTEX CC BY-NC-SA 4.0 lisanslıdır. Tufts veri setine erişim, veri sahiplerinin başvuru formu üzerinden Büşra Yaşar tarafından istenmiş ve indirme bağlantısı 6 Ekim 2026'da iletilmiştir. Veri, kullanım koşulları kapsamında akademik araştırma amacıyla kullanılmıştır. Tufts görüntüleri paylaşılmamaktadır; bu makalede Tufts'tan yalnızca sayısal sonuçlar verilmiştir.

Projenin kaynak kodu ve deney akışı herkese açık GitHub deposunda paylaşılmıştır: https://github.com/yasarbusra/dentex-proje

## Yazar Katkıları

- **Büşra Yaşar:** koordinasyon, GitHub depo yönetimi ve ortak altyapı, DENTEX değerlendirme kodu, uçtan uca akış, nihai DENTEX test koşusu, sunum ve makale yazımı.
- **İkbal Kuga:** veri hazırlama ve dönüştürme, sızıntı kontrolü, CLAHE deneyi, EigenCAM sarmalayıcısı ve katman seçimi, Tufts hata analizi, temiz kurulum testi.
- **Mehmet Emre Erdoğan:** eğitim altyapısı, diş bulucu modeli, numaralandırma son işlemi, Tufts dikkat haritalarının üretimi.
- **Alaattin Emre Erkuş:** tanı bulucu modeli, birleştirme ve dental rapor, hata analizi ve kâhin deneyi, demo, proje raporunun birleştirilmesi.
- **Kübra Tüten:** Tufts veri yapısı ve yükleyicisi, kategori eşleme, eşleştirme kuralı, dış test ve numaralandırma doğruluğu, makale yazımı.
- **Furkan Kızıltoprak:** göz oranı ve taban haritalar, harita benzerlik ölçütleri, analiz planı, istatistiksel testler ve göz analizi.

## Kaynaklar

[1] I. E. Hamamci ve ark., "DENTEX: Dental enumeration and tooth pathosis detection benchmark for panoramic X-rays," arXiv:2305.19112, 2023 (v2: 2025).

[2] D. V. Tuzoff ve ark., "Tooth detection and numbering in panoramic radiographs using convolutional neural networks," *Dentomaxillofac. Radiol.*, c. 48, sy. 4, 20180051, 2019, doi: 10.1259/dmfr.20180051.

[3] E. Bilgir ve ark., "An artificial intelligence approach to automatic tooth detection and numbering in panoramic radiographs," *BMC Med. Imaging*, c. 21, sy. 1, 124, 2021, doi: 10.1186/s12880-021-00656-7.

[4] A. E. Yüksel ve ark., "Dental enumeration and multiple treatment detection on panoramic X-rays using deep learning," *Sci. Rep.*, c. 11, 12342, 2021, doi: 10.1038/s41598-021-90386-1.

[5] I. E. Hamamci ve ark., "Diffusion-based hierarchical multi-label object detection to analyze panoramic dental X-rays," *MICCAI 2023*, LNCS 14225, ss. 389–399, doi: 10.1007/978-3-031-43987-2_38.

[6] S. Mei, C. Ma, F. Shen ve H. Wu, "YOLOrtho: A unified framework for teeth enumeration and dental disease detection," arXiv:2308.05967, 2023.

[7] T. Ekert ve ark., "Deep learning for the radiographic detection of apical lesions," *J. Endod.*, c. 45, sy. 7, ss. 917–922, 2019, doi: 10.1016/j.joen.2019.03.016.

[8] M. G. Endres ve ark., "Development of a deep learning algorithm for periapical disease detection in dental radiographs," *Diagnostics*, c. 10, sy. 6, 430, 2020, doi: 10.3390/diagnostics10060430.

[9] V. Szabó ve ark., "Deep learning-based periapical lesion detection on panoramic radiographs," *Diagnostics*, c. 15, sy. 4, 510, 2025, doi: 10.3390/diagnostics15040510.

[10] W. Kazimierczak ve ark., "Periapical lesions in panoramic radiography and CBCT imaging: Assessment of AI's diagnostic accuracy," *J. Clin. Med.*, c. 13, sy. 9, 2709, 2024, doi: 10.3390/jcm13092709.

[11] U. Şevik ve O. Mutlu, "Detection of dental anomalies in digital panoramic images using YOLO: A next generation approach based on single stage detection models," *Diagnostics*, c. 15, sy. 15, 1961, 2025, doi: 10.3390/diagnostics15151961.

[12] J. R. Zech ve ark., "Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs: A cross-sectional study," *PLoS Med.*, c. 15, sy. 11, e1002683, 2018, doi: 10.1371/journal.pmed.1002683.

[13] J. Krois ve ark., "Generalizability of deep learning models for dental image analysis," *Sci. Rep.*, c. 11, 6102, 2021, doi: 10.1038/s41598-021-85454-5.

[14] K. Panetta, R. Rajendran, A. Ramesh, S. P. Rao ve S. Agaian, "Tufts Dental Database: A multimodal panoramic X-ray dataset for benchmarking diagnostic systems," *IEEE J. Biomed. Health Inform.*, c. 26, sy. 4, ss. 1650–1659, 2022, doi: 10.1109/JBHI.2021.3117575.

[15] R. R. Selvaraju, M. Cogswell, A. Das, R. Vedantam, D. Parikh ve D. Batra, "Grad-CAM: Visual explanations from deep networks via gradient-based localization," *ICCV 2017*, ss. 618–626, doi: 10.1109/ICCV.2017.74.

[16] M. Bany Muhammad ve M. Yeasin, "Eigen-CAM: Class activation map using principal components," *IJCNN 2020*, doi: 10.1109/IJCNN48605.2020.9206626.

[17] A. Saporta ve ark., "Benchmarking saliency methods for chest X-ray interpretation," *Nat. Mach. Intell.*, c. 4, sy. 10, ss. 867–878, 2022, doi: 10.1038/s42256-022-00536-x.

[18] A. Karargyris ve ark., "Creation and validation of a chest X-ray dataset with eye-tracking and report dictation for AI development," *Sci. Data*, c. 8, 92, 2021, doi: 10.1038/s41597-021-00863-5.

[19] G. Jocher, A. Chaurasia ve J. Qiu, "YOLO by Ultralytics," 2023. Kullanılan sürüm: 8.4.225. https://github.com/ultralytics/ultralytics

[20] K. Zuiderveld, "Contrast limited adaptive histogram equalization," *Graphics Gems IV*, Academic Press, 1994, ss. 474–485.

[21] T.-Y. Lin ve ark., "Microsoft COCO: Common objects in context," *ECCV 2014*, LNCS 8693, ss. 740–755, doi: 10.1007/978-3-319-10602-1_48.

[22] E. B. Wilson, "Probable inference, the law of succession, and statistical inference," *J. Am. Stat. Assoc.*, c. 22, sy. 158, ss. 209–212, 1927, doi: 10.1080/01621459.1927.10502953.

[23] R. G. Newcombe, "Interval estimation for the difference between independent proportions: Comparison of eleven methods," *Stat. Med.*, c. 17, sy. 8, ss. 873–890, 1998, doi: 10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I.

[24] Z. Bylinskii, T. Judd, A. Oliva, A. Torralba ve F. Durand, "What do different evaluation metrics tell us about saliency models?," *IEEE Trans. Pattern Anal. Mach. Intell.*, c. 41, sy. 3, ss. 740–757, 2019, doi: 10.1109/TPAMI.2018.2815601.

[25] H. B. Mann ve D. R. Whitney, "On a test of whether one of two random variables is stochastically larger than the other," *Ann. Math. Stat.*, c. 18, sy. 1, ss. 50–60, 1947, doi: 10.1214/aoms/1177730491.

[26] F. Wilcoxon, "Individual comparisons by ranking methods," *Biometrics Bull.*, c. 1, sy. 6, ss. 80–83, 1945, doi: 10.2307/3001968.

[27] S. Holm, "A simple sequentially rejective multiple test procedure," *Scand. J. Stat.*, c. 6, sy. 2, ss. 65–70, 1979.

[28] B. Efron ve R. J. Tibshirani, *An Introduction to the Bootstrap*. Chapman & Hall, 1993.

[29] D. S. Kerby, "The simple difference formula: An approach to teaching nonparametric correlation," *Compr. Psychol.*, c. 3, 11.IT.3.1, 2014, doi: 10.2466/11.IT.3.1.
