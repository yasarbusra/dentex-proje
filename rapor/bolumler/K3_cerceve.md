# Ana rapor çerçevesi

> Sahibi: K3 · Ana rapor birleştirme (K3-I2) · Sürüm: 2026-12-20.
> Bu dosya ana raporun K3'ün yazdığı parçalarını taşır: başlık, özet, giriş, sonuç, terim sözlüğü, kaynaklar.
> `rapor/ana_rapor.md` bu dosyadan ve bölüm dosyalarından `python -m src.report.ana_rapor` ile üretilir; elle düzenlenmez.

## Başlık

Panoramik Diş Röntgenlerinde Diş Numaralandırma ve Tanı: DENTEX Üzerinde Eğitim, Tufts Üzerinde Dış Test ve Uzman Göz Analizi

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

## Terim sözlüğü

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
