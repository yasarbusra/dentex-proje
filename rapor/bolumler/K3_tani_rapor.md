# Tanı bulucu, birleştirme ve dental rapor

> Sahibi: K3 · Rapor bölümü (K3-G1) · Sürüm: 2026-12-20 (DENTEX val + DENTEX test sonuçları).
> Bölüm 2–8.3 ve 9'daki sayılar DENTEX doğrulama setinden (val, 50 görüntü, 182 tanı kutusu); bütün seçimler orada yapıldı.
> Bölüm 8.4–8.5 DENTEX test setindendir (164 görüntü, K6-F nihai koşusu, tek sefer). Test sonucu görüldükten sonra hiçbir ayar değiştirilmedi.

## 1. Amaç

Diş bulucu (bölüm 3) her dişi bulup FDI numarası verir. Bu bölümün işi üç adımdır:

1. **Tanı bulucu:** röntgende dört tanıdan birini taşıyan dişleri bulmak (çürük, derin çürük, periapikal lezyon, gömülü diş).
2. **Birleştirme:** her tanı kutusuna diş bulucunun kutularından bir FDI numarası atamak ("36 numaralı dişte derin çürük").
3. **Dental rapor:** sonucu görüntü başına bir JSON dosyası ve bir görsel olarak yazmak (sözleşme S6).

DENTEX'te tanı kutusu lezyonu değil, **hastalıklı dişin tamamını** çevreler (Hamamci ve ark., 2023). Bu yüzden tanı kutusu
ile diş kutusu arasındaki örtüşme (kesişim / birleşim, IoU) birleştirme için anlamlı bir ölçüttür.

## 2. Veri

Tanı bulucu DENTEX'in tam etiketli bölümüyle (kadran + numara + tanı) eğitildi. Resmî bölme korundu: 705 eğitim ve 50 val
görüntüsü. Test setinin 86 görüntüsü eğitim setiyle birebir aynı olduğu için çıkarıldı (bölüm 2).

| Sınıf | Eğitim kutusu | Val kutusu |
|---|---|---|
| çürük | 2.189 | 101 |
| derin çürük | 578 | 32 |
| periapikal lezyon | 158 | 9 |
| gömülü diş | 604 | 40 |

Tablo X: Tanı sınıflarının kutu sayıları. Kaynak: `results/veri/sinif_dagilimi.csv`

Periapikal lezyonun val'de yalnızca 9 kutusu (7 görüntü) vardır. Bu sınıfta tek bir kutu duyarlılığı yaklaşık 11 puan
oynatır; sonuçları buna göre okunmalıdır.

## 3. Tanı bulucunun eğitimi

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

## 4. Sınıf başına sonuçlar

| Sınıf | AP50 | AP (0,50:0,95) | Kesinlik | Duyarlılık |
|---|---|---|---|---|
| çürük | 0,394 | 0,270 | 0,515 | 0,396 |
| derin çürük | 0,580 | 0,381 | 0,788 | 0,438 |
| periapikal lezyon | 0,458 | 0,272 | 1,000 | 0,437 |
| gömülü diş | 0,841 | 0,532 | 0,737 | 0,900 |
| **ortalama** | **0,569** | **0,364** | | |

Tablo X: Tanı bulucunun DENTEX val (50 görüntü) sonuçları; AP eşiği 0,001. Kesinlik ve duyarlılık, Ultralytics'in
sınıfların ortalama F1'ini en yüksek yapan tek bir güven eşiğinde verdiği değerlerdir (rapor eşiği değil). Kaynak: `results/tani_bulucu/sinif_sonuclari.csv` (`src/report/sinif_analizi.py`)

Gömülü diş açık ara en kolay sınıftır: büyük, şekli belirgin bir nesnedir. Çürük en zor sınıftır: küçük, sınırları belirsiz
bir kararmadır ve dolgu, üst üste binen dişler gibi görüntülerle karışır. Periapikal lezyonun kesinliği 1,0 ama yalnızca 9
kutuya dayanıyor.

Ortalama AP50 (0,569) eğitim kaydındaki değerden (0,563) biraz farklıdır: kayıt eğitimin son doğrulamasından, tablo ise
dondurulan ağırlıkla ayrıca çalıştırılan doğrulamadan gelir. Rapor boyunca tablodaki değer kullanılır.

## 5. Karışıklık: çürük ve derin çürük

| Gerçek \ Tahmin | çürük | derin çürük | periapikal lezyon | gömülü diş | arka plan (kaçırıldı) |
|---|---|---|---|---|---|
| çürük (101) | 43 | 2 | 0 | 0 | 56 |
| derin çürük (32) | 7 | 14 | 0 | 0 | 11 |
| periapikal lezyon (9) | 3 | 0 | 4 | 0 | 2 |
| gömülü diş (40) | 0 | 0 | 0 | 36 | 4 |
| arka plan (yanlış alarm) | 49 | 4 | 2 | 13 | — |

Tablo X: Rapor eşiğinde (0,35) karışıklık matrisi, DENTEX val (50 görüntü). Kaynak: `results/tani_bulucu/karisiklik_matrisi.csv`;
normalize hali Şekil X: `results/tani_bulucu/karisiklik_matrisi.png`

Matris rapor eşiğinde üretildi, çünkü dental rapora giren bulgular bunlardır. AP eşiğinde (0,001) arka plan satırı binlerce
düşük güvenli kutuyla dolar ve okunamaz.

İki gözlem öne çıkıyor:

- **Model derin çürüğü çürüğe indirgiyor.** Gerçek derin çürüğün 7/32'si çürük olarak bulundu; ters yönde yalnızca 2/101.
  İkisi de aynı türden bir kararmadır; ayrım derinliğe (pulpaya yakınlık) dayanır ve bu ince bir farktır.
- **Asıl kayıp karışıklık değil, kaçırmadır.** Çürüğün 56/101'i ve derin çürüğün 11/32'si hiç bulunmadı. 49 yanlış alarm
  da çürük sınıfında. Çürükte zorluk sınıfı ayırmak değil, lezyonu görmektir.

## 6. Çürük ve derin çürük birleşik skor

Çürük ile derin çürük aynı sürecin iki evresidir ve modelin en çok karıştırdığı ikilidir. Ayrımın ne kadar skor
kaybettirdiğini görmek için iki sınıf hem tahminde hem gerçek etikette tek sınıf olarak birleştirilip yeniden değerlendirildi.

| Sınıf | Val kutusu | AP50 |
|---|---|---|
| çürük (ayrı) | 101 | 0,378 |
| derin çürük (ayrı) | 32 | 0,493 |
| **çürük + derin çürük (birleşik)** | **133** | **0,519** |

Tablo X: Birleşik çürük skoru, DENTEX val (50 görüntü). Kaynak: `results/tani_bulucu/birlesik_skor.csv` (`src/report/val_analiz.py`)

Birleşik skor, iki sınıfın ayrı skorlarından yüksektir: iki sınıf arasında karışan kutular birleşince doğru sayılır (rapor
eşiğinde 7 + 2 = 9 kutu). Kaçırılan kutular ise kurtarılmaz; bu yüzden artış sınırlıdır.

Bu tablodaki AP50 değerleri sınıf başına sonuç tablosundakilerden farklı bir hesapla üretildi (`val_analiz`: güven
sırasıyla açgözlü eşleşme, tüm noktalı enterpolasyon; sınıf tablosu: Ultralytics, 101 noktalı COCO enterpolasyonu).
Ayrı ve birleşik satırlar aynı hesapla üretildiği için kendi aralarında karşılaştırılabilir; diğer tablolarla
karşılaştırılmamalıdır.

## 7. Birleştirme ve eşik seçimi

### 7.1 Birleştirme

Her tanı kutusu, IoU'su en yüksek diş kutusunun FDI numarasını alır (`src/postprocess/birlestirme.py`). En yüksek IoU eşiğin
altındaysa merkezi en yakın diş seçilir ve bulgu `dusuk_guven` olarak işaretlenir; diş bulunamazsa numara boş kalır ama
bulgu rapora yine yazılır.

### 7.2 Birleştirme eşiği (IoU)

Eşik 0,10 ile 0,50 arasında tarandı. Ölçüt, rapor eşiğinde doğru tanılanmış bulguların doğru FDI numarasını alma oranıdır.
Diş kutuları diş bulucunun 1. hafta ağırlığından geldi (`dis_bulucu_h1.pt`, güven eşiği 0,25); bu ağırlık daha sonra
değiştirilmeden dondurulan diş ağırlığıdır (`dis_bulucu_final.pt`, `results/dis_bulucu/final_agirlik.md`).

Tarama düz çıktı: her eşikte 99 bulgunun %94,9'u doğru dişe atandı; eşiğin altında kalan bulgu yalnızca %1,0'dı. Eşik val'de
sonucu değiştirmediği için varsayılan değer olan **0,30** seçildi. Kaynak: `results/tani_bulucu/iou_esik_secimi.csv`

Tanı kutusu dişin tamamını çevrelediği için doğru diş kutusuyla IoU'su genellikle yüksektir; eşik yalnızca sınırdaki birkaç
bulguyu etkiler.

### 7.3 Rapor eşiği (`conf_rapor`)

Rapor eşiği 0,10 ile 0,60 arasında tarandı. Ölçüt F1'dir (kesinlik ile duyarlılığın dengesi); eşitlikte yüksek eşik seçilir.

| Rapor eşiği | Kesinlik | Duyarlılık | F1 | Görüntü başına yanlış alarm |
|---|---|---|---|---|
| 0,25 | 0,507 | 0,571 | 0,538 | 2,02 |
| 0,30 | 0,526 | 0,566 | 0,545 | 1,86 |
| **0,35** | **0,569** | **0,544** | **0,556** | **1,50** |
| 0,40 | 0,584 | 0,517 | 0,548 | 1,34 |
| 0,50 | 0,649 | 0,478 | 0,551 | 0,94 |

Tablo X: Rapor eşiği taraması (seçili satırlar), DENTEX val (50 görüntü, 182 kutu). Kaynak: `results/tani_bulucu/conf_rapor_secimi.csv`

Seçilen eşik **0,35**'tir. F1 0,30 ile 0,50 arasında neredeyse düzdür (0,545–0,556); 50 görüntülük val'de bu farklar
belirsizlik içindedir. Eşik yükseldikçe yanlış alarm azalır ama kaçırılan bulgu artar; bu dengeyi kullanım amacı belirler.

Dondurulan eşikler: `configs/esik_tani.yaml` (`conf_ap` 0,001, `conf_rapor` 0,35, `iou_birlestirme` 0,30, görüntü boyutu 1024).

## 8. DENTEX skoru, kâhin deneyi ve hata analizi

### 8.1 Uçtan uca DENTEX skoru

Diş bulucu, tanı bulucu ve birleştirme birlikte çalıştırılıp DENTEX'in üç düzeyli değerlendirmesiyle ölçüldü
(kadran, numara, tanı; Hamamci ve ark., 2023).

| Düzey | AP | AP50 | AP75 | AR |
|---|---|---|---|---|
| Kadran | 0,406 | 0,623 | 0,481 | 0,707 |
| Numara | 0,286 | 0,456 | 0,308 | 0,614 |
| Tanı | 0,348 | 0,543 | 0,421 | 0,546 |
| **Genel (üçünün ortalaması)** | **0,347** | **0,540** | **0,403** | **0,622** |

Tablo X: Uçtan uca DENTEX skoru, DENTEX val (50 görüntü). Kaynak: `results/dentex_hata/kahin_deneyi.csv` (diş bulucu satırları)

### 8.2 Kâhin deneyi

Hatanın ne kadarının diş bulucudan, ne kadarının tanı bulucudan geldiğini ayırmak için diş bulucunun kutuları yerine
DENTEX'in gerçek diş kutuları kullanıldı ("kâhin"), tanı bulucu aynı kaldı.

| Düzey | Diş bulucu ile AP | Kâhin ile AP | Fark |
|---|---|---|---|
| Kadran | 0,406 | 0,413 | +0,007 |
| Numara | 0,286 | 0,347 | +0,061 |
| Tanı | 0,348 | 0,348 | 0,000 |
| **Genel** | **0,347** | **0,369** | **+0,022** |

Tablo X: Kâhin deneyi, DENTEX val (50 görüntü). Kaynak: `results/dentex_hata/kahin_deneyi.csv`

Gerçek diş kutuları genel skoru yalnızca 0,022 artırdı; artışın tamamı numara düzeyinde. Tanı düzeyi değişmiyor, çünkü
tanı kutuları aynı. **Sonuç: sistemin asıl sınırlaması tanı bulucudadır**, diş bulucunun payı küçüktür.

Bu artış bir üst sınırdır: val setinde gerçek diş kutusu yalnızca tanılı dişler için vardır. Kâhin deneyinde aday diş sayısı
az olduğu için eşleşme gerçekte olduğundan kolaydır.

### 8.3 Hata türleri

| Doğru | Doğru diş, yanlış tanı | Doğru tanı, yanlış numara | İkisi de yanlış | Yanlış alarm | Kaçırılan |
|---|---|---|---|---|---|
| 94 | 11 | 3 | 2 | 64 | 72 |

Tablo X: Rapor eşiğinde (0,35) hata türleri, DENTEX val (50 görüntü, 182 kutu). Kaynak: `results/dentex_hata/hata_turleri_val.csv`

Numara hatası yalnızca 5 bulguda (3 + 2) var. Hataların büyük çoğunluğu yanlış alarm (64) ve kaçırılan bulgudur (72); kâhin
deneyiyle aynı sonucu gösterir.

### 8.4 DENTEX test skoru

Dondurulan ağırlıklar ve eşiklerle akış DENTEX test setinde bir kez çalıştırıldı (K6-F, bölüm 5). Test setinin 86 görüntüsü
eğitim setiyle aynı olduğu için çıkarıldı; 164 görüntü kaldı. Açık test etiketlerinde derin çürük yoktur; ekip kararıyla
(karar A) yalnızca karşılığı olan üç tanı (çürük, periapikal lezyon, gömülü diş) değerlendirildi, derin çürük puanlanmadı.

| Düzey | Val AP | Val AP50 | Test AP | Test AP50 |
|---|---|---|---|---|
| Kadran | 0,406 | 0,623 | 0,397 | 0,595 |
| Numara | 0,286 | 0,451 | 0,227 | 0,328 |
| Tanı | 0,348 | 0,543 | 0,374 | 0,551 |
| **Genel (üçünün ortalaması)** | **0,347** | **0,539** | **0,333** | **0,491** |

Tablo X: Uçtan uca DENTEX skoru, val (50 görüntü) ve test (164 görüntü), son işlemli koşu, aynı değerlendirme kodu.
Kaynak: test `results/dentex_test/sonuclar.csv` (`kosu` = son_islemli); val `results/dentex_test/kosu_kaydi.md` (prova, 2026-12-13). Val sütunu K6'nın test koduyla yapılan provadandır; 8.1'deki
kâhin deneyi koşusundan son basamakta farklıdır (numara AP50 0,451 / 0,456, genel 0,539 / 0,540).

| Sınıf (rapor eşiği 0,35, IoU ≥ 0,5) | Val duyarlılık | Test duyarlılık |
|---|---|---|
| çürük | 44/101 (0,436) | 152/479 (0,317) |
| derin çürük | 15/32 (0,469) | etiket yok |
| periapikal lezyon | 4/9 (0,444) | 10/53 (0,189) |
| gömülü diş | 36/40 (0,900) | 150/168 (0,893) |

Tablo X: Sınıf başına duyarlılık, val ve test. Kaynak: test `results/dentex_test/sonuclar.csv` (`duzey` = Duyarlilik);
val `results/dentex_test/kosu_kaydi.md` (prova)

Genel AP50 val'den teste 0,539'dan 0,491'e indi. Düşüş en çok numara düzeyinde (0,451 → 0,328). Tanı düzeyi düşmedi
(0,543 → 0,551), ama iki değer doğrudan karşılaştırılamaz: val'de dört, testte üç tanı değerlendirildi ve en zor
sınıflardan biri (derin çürük) testte yok. İki set aynı koşula getirilince genel fark 0,009'a iner (8.6). Gömülü diş duyarlılığı testte de korundu (0,893). Çürükte duyarlılık 0,436'dan
0,317'ye, periapikal lezyonda 0,444'ten 0,189'a indi. Val'deki periapikal lezyon sayısı 9 kutuya dayandığı için bu sınıfın
tarafsız ölçümü testteki 53 kutudur.

### 8.5 Test setinde hata türleri

| Doğru | Doğru diş, yanlış tanı | Doğru tanı, yanlış numara | İkisi de yanlış | Yanlış alarm | Kaçırılan |
|---|---|---|---|---|---|
| 295 | 26 | 12 | 3 | 218 | 364 |

Tablo X: Rapor eşiğinde (0,35) hata türleri, DENTEX test (164 görüntü, son işlemli raporlar, 700 gerçek kutu). Kaynak:
`results/dentex_hata/hata_turleri_test.csv` (`src/report/hata_dentex.py`; eşleşme kuralı val tablosuyla aynı)

Val'deki tablo testte de aynı resmi veriyor: eşleşen 336 bulgunun yalnızca 15'inde (12 + 3) numara yanlış. Hataların büyük
çoğunluğu kaçırılan (364) ve yanlış alarmdır (218). Sınıflara bölünce:

- **Kaçırılanların 320'si çürük.** Testteki 479 çürük kutusunun 140'ı tanısı ve numarasıyla doğru bulundu. Periapikal
  lezyonda 53 kutunun 30'u, gömülü dişte 168 kutunun 14'ü kaçırıldı.
- **66 derin çürük bulgusu hata sayıldı** (49 yanlış alarm, 14 doğru diş/yanlış tanı, 3 ikisi de yanlış), çünkü testte bu
  sınıfın etiketi yok. 14'ünde aynı dişin gerçek etiketi çürüktür; açık test etiketlerinde derin çürük ayrı bir sınıf
  olmadığı için bu bulguların bir kısmı model hatası değil, etiket şeması farkı olabilir. Bu ayrım bu çalışmada yapılmadı.
- Yanlış alarmların 146'sı çürük, 17'si gömülü diş, 6'sı periapikal lezyon.

Şekil X: Test setinde hata türü başına örnekler (yeşil = gerçek, kırmızı = tahmin; her türden en çok 5, "ikisi de yanlış"
için 3). Kaynak: `results/dentex_hata/ornekler_test/`. Görseller DENTEX'ten türetilmiştir (Hamamci ve ark., 2023;
CC BY-NC-SA 4.0).

### 8.6 Val → test düşüşünün kaynağı

Eşleşen bulgularda numara hatası az olduğu için (8.5) numara düzeyindeki düşüş yanlış FDI atamasından gelmiyor. İki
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

Tablo X: AP50, val (50 görüntü) ve test (164 görüntü), son işlemli. Kaynak: `results/dentex_hata/numara_dusus.csv`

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

Tablo X: Numara başına AP50, derin çürük dışarıda, val ve test. Kaynak: `results/dentex_hata/numara_basi.csv`

Kutusu çok olan 6, 7 ve 8 numaralarda val ve test yakındır. Kalan fark daha çok val'de 2–8 kutuya dayanan 1, 3 ve 4
numaralardan gelir: val'deki 1 numaranın 0,681'i üç kutudan hesaplanmıştır, testte aynı numara 19 kutuyla 0,090'dır. Bu
numaraların val skoru güvenilir değildi; tarafsız değer testteki değerdir. Ön dişlerde numara skorunun düşük olmasının
nedeni (diş bulucu mu, birleştirme mi) bu çalışmada ayrılmadı.

## 9. Dental rapor

Her röntgen için bir JSON dosyası ve bir görsel yazılır (`src/report/rapor.py`). JSON yazılmadan önce şema denetiminden
geçer (`src/report/sema.py`): tanı adı dört sınıftan biri, FDI numarası 11–48 arasında geçerli bir diş, kutu görüntü sınırları
içinde olmalıdır. Hatalı rapor dosyaya hiç yazılmaz.

Akışın bütünü (`src/pipeline.py`, K6) 5 val görüntüsünde çalıştırıldı; 5 raporun hepsi şema denetiminden geçti (K3-D4).

Şekil X: Örnek dental rapor (val_0, 5 bulgu). Kaynak: `results/tani_bulucu/ornek_rapor_val_0.jpg`,
`results/tani_bulucu/ornek_rapor_val_0.json`

Örnekte her kutunun üstünde "FDI numarası · tanı · güven" yazar (ör. "47 · çürük · 0,69"). Raporlar bir araştırma prototipinin
çıktısıdır; klinik tanı yerine kullanılamaz.

### Sınırlılıklar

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
