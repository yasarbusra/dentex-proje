# Tufts Dental Database'de dış test

> Sahibi: K4 · Rapor bölümü (K4-G1) · Sürüm: 2026-12-18, bütün sonuçlar girildi; §5'teki lezyon başına diş sayıları tam veriyle yeniden ölçüldü. §8.2'nin karşılaştırma ölçütü DENTEX test sonucundan önce belirlendi (2026-12-13).
> Bu bölümde Tufts röntgeni, maskesi ya da göz haritası içeren görsel yoktur (karar D-17). Tablolar yalnızca sayı içerir.

## 1. Amaç

DENTEX üzerinde eğitilen model, eğitimde hiç görmediği ve başka bir kurumdan gelen panoramik röntgenlerde de çalışıyor mu? Bu soruyu Tufts Dental Database (Panetta ve ark., 2022) ile sınadık. Model Tufts'ta **yeniden eğitilmedi ve hiçbir ayarı değiştirilmedi**. Eşikler ve ağırlıklar DENTEX doğrulama setinde seçilip donduruldu. Tufts sonuçlarına bakılarak hiçbir şey değiştirilmedi.

## 2. Veri

Tufts Dental Database 1000 panoramik röntgen içerir. Bütün röntgenler 1615 × 840 pikseldir; DENTEX röntgenlerinin genişliği ise 1976–3139 piksel arasındadır. Her röntgen için şu veriler vardır:

**Tablo X.** Tufts Dental Database'deki veriler ve bu çalışmadaki kullanımları (Tufts, 1000 görüntü).

| Veri | Biçim | Bu çalışmada kullanımı |
|---|---|---|
| Uzman anormallik etiketi | Poligon (JSON) ve ikili maske | Dış testin gerçek etiketi |
| Öğrenci anormallik etiketi | Aynı yapıda | Göz analizinde uzman–öğrenci kıyası (K5) |
| Numaralı diş poligonları | JSON, Evrensel numaralandırma sistemi | Diş kimliği, sağlıklı diş grubu, numaralandırma doğruluğu |
| Uzman ve öğrenci göz haritası | Gri tonlu ısı haritası (JPEG) | Göz analizi (K5) |
| Açıklama metni | Serbest metin | Yalnız kategori eşlemesinin gerekçesinde |

Kaynak: `docs/TUFTS_VERI_YAPISI.md` §3, §5–§8.

Uzman anormallikleri **lezyonun konumuna** göre dört kategoride etiketlemiştir:

**Tablo X.** Uzman etiketlerinin kategorilere dağılımı (Tufts, 1000 görüntü).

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

## 3. Verinin okunması ve doğrulanması

Bütün ekip Tufts'u tek bir okuma modülünden (`src/tufts/yukle.py`) okur. Böylece aynı düzeltmeler her analizde aynı şekilde uygulanır. Verideki üç sorun şöyle çözüldü:

- **Diş kutuları bozuk.** 26.005 diş kutusunun 117'si nokta büyüklüğündedir. Kutular bu yüzden kutu alanından değil, diş poligonlarından yeniden hesaplandı. Poligonu da çok küçük olan 6 diş atıldı; kalan diş sayısı 25.999.
- **Kutu koordinatlarının sırası farklı.** Tufts kutuları `[y1, x1, y2, x2]` sırasındadır. Bu sıra 5 röntgen üzerinde çizilerek doğrulandı.
- **Bir maske dosyası boş.** Görüntü 449'un maske dosyası boştur, poligonu ise geçerlidir. Bu yüzden anormallik maskeleri maske görüntülerinden değil, poligonlardan üretildi. Poligonla maskenin ikisinin de bulunduğu görüntülerde örtüşme (kesişim / birleşim) ortanca 1,0'dır.

Göz haritaları röntgenle aynı boyuttadır. Haritaların negatif değerleri sıfırlandı ve her harita toplamı 1 olacak şekilde ölçeklendi. Hizalama kontrolü: Anormallik içeren 339 görüntüde göz yoğunluğunun lezyona düşen payı, lezyonun alan payının ortanca 9,9 katıdır.

## 4. Kategori eşlemesi

Model DENTEX'in dört tanısını öğrendi; Tufts ise konuma göre etiketlenmiş. Her Tufts kategorisinin hangi tanıyla karşılaştırılacağı sonuçlar görülmeden önce sabitlendi (`configs/kategori_esleme.yaml`).

**Tablo X.** Tufts kategorilerinin DENTEX tanılarıyla eşlemesi (Tufts, 1000 görüntü).

| Tufts kategorisi | DENTEX tanısı | Analizdeki yeri | Gerekçe |
|---|---|---|---|
| Periapikal | periapikal lezyon | **ana** | İki tanım aynı lezyonu anlatıyor. |
| Perikoronal | gömülü diş | **keşif** | İki etiket ilişkili ama eşdeğer değil. Perikoronal görüntülerin %50'sinin açıklamasında gömülü ya da sürmemiş diş geçiyor; öteki görüntülerde bu oran %1,4. Ancak Tufts lezyonsuz gömülü dişleri hiç etiketlememiş. |
| Dişten kaynaklanmayan | — | dışarıda | DENTEX'te karşılığı yok. |
| Kökler arası | — | dışarıda | DENTEX'te ayrı bir tanı değil; yalnızca 4 örnek var. |

Kaynak: `configs/kategori_esleme.yaml`, `docs/KATEGORI_ESLEME.md`.

**Tablo X.** DENTEX tanılarının Tufts'ta değerlendirilme biçimi (Tufts, 1000 görüntü).

| DENTEX tanısı | Tufts'ta ne olur |
|---|---|
| periapikal lezyon | Duyarlılık hesaplanır (ana ölçüt). |
| gömülü diş | Yalnızca "lezyonlu gömülü diş" keşif analizi olarak, ayrı raporlanır. |
| çürük, derin çürük | **Değerlendirilemez.** Modelin bu tanıları yanlış alarm sayılmaz; yalnızca kaç tane olduğu raporlanır. |

Kaynak: `configs/kategori_esleme.yaml`, `docs/KATEGORI_ESLEME.md`.

## 5. Eşleştirme kuralı: "değiyor"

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

## 6. Yöntemin kendi kendini sınaması

Model sonuçlarından önce, eşleştirme ve ölçüm kodunun doğru çalıştığı Tufts'un kendi gerçek etiketleriyle sınandı. Gerçek etiketler model çıktısı gibi kodun içinden geçirildi.

**Tablo X.** Eşleştirme ve numaralandırma kodunun gerçek etiketlerle sınanması (Tufts; lezyon sınamaları periapikal ya da perikoronal lezyonlu 250 görüntü, diş numarası sınamaları 1000 görüntü).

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

## 7. Modelin Tufts'ta çalıştırılması

- **Akış:** Her röntgen ekibin uçtan uca akışından (diş bulucu, numaralandırma son işlemi, tanı bulucu, birleştirme, rapor) geçirildi. Röntgenler akışa orijinal dosya baytlarıyla verildi; yeniden kodlama yapılmadı.
- **Parçalı çalıştırma:** İş 100 görüntülük parçalar halinde yürütüldü. Bir parçanın bitmiş sayılması için her rapor şu üç denetimden geçmeli: rapor şemasına uymalı, boyutu röntgenle aynı olmalı ve kendi görüntüsünü göstermeli. Yarıda kalan bir çalıştırma, yalnızca eksik parçalardan devam eder.
- **Ayarların değişmediğinin kanıtı:** Kullanılan ağırlık ve eşik dosyalarının MD5 özetleri çalıştırma kaydına yazıldı ve dondurulmuş dosyalarınkiyle karşılaştırıldı. Farklı ayarlarla devam etmeye çalışmak hata verir.
- **Numaralandırma doğruluğu:** Her Tufts kalıcı dişi, sınırlayıcı kutusu en yüksek kesişim oranını veren model diş kutusuyla birebir eşlendi (eşik 0,5, önceden sabit). Eşlenen dişte model numarasının Tufts numarasıyla aynı olup olmadığına bakıldı.
  - Maske yerine maskenin sınırlayıcı kutusu kullanıldı. Bunun nedeni, diş maskesinin kutusunu yalnızca yaklaşık %73–78 oranında doldurmasıdır; maske ile kutu arasındaki kesişim oranı, kutu kusursuz olsa bile bu kadarla sınırlı kalır.
  - Ayrıca sağ–sol karışması (ör. 36 yerine 26) ayrı sayıldı.

## 8. Sonuçlar

Model, 13 Aralık 2026'da dondurulmuş ağırlık ve eşik dosyalarıyla 1000 Tufts röntgeninin tamamında çalıştırıldı. 1000 raporun hepsi denetimlerden geçti. Çalıştırma kaydındaki MD5 özetleri dondurulmuş dosyalarınkiyle aynı. Bu bölümdeki bütün sayılar `results/tufts/` altındaki CSV dosyalarından alındı. Güven aralıkları %95 Wilson aralığıdır.

### 8.1 Periapikal lezyon duyarlılığı

**Tablo X.** Periapikal lezyon duyarlılığı (Tufts, 1000 görüntü; 210 görüntüde 217 lezyon).

| Ölçüt | Yakalanan / lezyon | Duyarlılık | %95 güven aralığı |
|---|---|---|---|
| "Değiyor" kuralı (ana ölçüt) | 46 / 217 | **0,212** | 0,163 – 0,271 |
| Katı ölçüt (doğru diş) | 30 / 217 | 0,138 | 0,099 – 0,190 |

Kaynak: `results/tufts/duyarlilik.csv`, `results/tufts/duyarlilik_kati.csv`; güven aralıkları bu sayılardan hesaplandı.

- **Lezyonların beşte biri yakalandı.** 217 periapikal lezyonun 171'ine hiçbir model bulgusu değmedi.
- **Görüntü düzeyinde de sonuç aynı.** Periapikal lezyonlu 210 röntgenin 46'sında en az bir lezyon yakalandı; 164'ünde hiçbiri yakalanmadı. Röntgen başına lezyon sayısı neredeyse 1 olduğundan (217 / 210), aynı röntgendeki lezyonların birbirine bağımlı olması aralığı belirgin biçimde değiştirmez.
- **Yakalananların üçte biri komşu dişe atfedildi.** Katı ölçüt "değiyor" kuralından 16 lezyon daha az sayıyor. Bu 16 lezyonda model bulgusu lezyona değiyor, ama bulgunun dişi lezyonun en çok örtüştüğü diş değil.
- **Kaçırılan 10 lezyon hiçbir kalıcı dişe değmiyor.** Bunların satırlarında diş numarası boş (§6).
- **Kaçırılan lezyonlara gözle bakış (keşif).** 171 kaçırılan lezyondan seed 42 ile rastgele seçilen 5'i, uzman açıklamalarıyla birlikte incelendi. Bu inceleme uzman olmayan bir göz tarafından yapıldı; görseller depo dışında. Beşinin hiçbiri sağlam bir dişin kök ucunda tipik, sınırları belirgin bir radyolüsensi değildi:
  - İkisi diş eksik bölgede kök artıkları çevresindeydi; biri sinüs tabanıyla üst üste biniyordu.
  - Biri yaygın sklerozan osteit, biri yalnızca kök ucundaki periodontal aralığın genişlemesiydi.
  - Biri de uzman açıklamasına göre gömülü bir kesici dişe ait gelişimsel bir radyoopasiteydi.

  Örnek küçük olduğu için bu gözlem bütün kaçırılanlara genellenemez.

Modelin periapikal lezyon bulguları da şöyle:

**Tablo X.** Modelin periapikal lezyon bulguları (Tufts, 1000 görüntü).

| Model bulgusu | Sayı | Röntgen | Ortanca güven |
|---|---|---|---|
| Bir Tufts lezyonuna değen (doğru) | 56 | 46 | 0,651 |
| Hiçbir Tufts lezyonuna değmeyen (yanlış alarm) | 67 | 62 | 0,486 |

Kaynak: `results/tufts/eslesme.csv` (`grup` = dogru ve yanlis_alarm; `goruntu`, `guven` sütunları).

Model 1000 röntgenin yalnızca 104'ünde periapikal lezyon bildirdi. Yanlış alarm veren 62 röntgenin 11'inde periapikal lezyon var, 51'inde yok. Yanlış alarm ana ölçüt değildir, çünkü Tufts uzmanı her lezyonu işaretlemiş olmayabilir (Sınırlılıklar madde 3). Güven farkı yalnızca betimleyicidir. Eşik, Tufts sonucuna bakılarak değiştirilmedi ve değiştirilmeyecek.

### 8.2 DENTEX testi ile karşılaştırma

Karşılaştırma ölçütü, DENTEX test sonucu görülmeden, 13 Aralık 2026'da belirlendi (`docs/BULGULAR.md`, K4 → K6) ve sonuçtan sonra değiştirilmedi. DENTEX testi 15 Aralık 2026'da bir kez koşuldu (K6).

**Tablo X.** Periapikal lezyon duyarlılığı, iki veri setinde de "değiyor" kuralıyla (DENTEX test, 164 görüntü; Tufts, 1000 görüntü).

| Veri seti | Yakalanan / lezyon | Duyarlılık | %95 güven aralığı |
|---|---|---|---|
| DENTEX test | 12 / 53 | 0,226 | 0,135 – 0,355 |
| Tufts | 46 / 217 | 0,212 | 0,163 – 0,271 |
| Fark (DENTEX − Tufts) | — | **0,014** | −0,095 – 0,152 |

Kaynak: `results/tufts/dusus.csv` (`karsilastirma` = ana); girdileri `results/dentex_test/sonuclar.csv` (`DuyarlilikDegiyor`) ve `results/tufts/duyarlilik.csv`. Oranların aralığı Wilson, farkın aralığı Newcombe yöntemiyle hesaplandı (`src/tufts/dusus.py`).

- **Tufts'ta belirgin bir düşüş gösterilemedi.** İki duyarlılık birbirine yakın ve farkın güven aralığı sıfırı içeriyor. Beklenen düşüş (H2) bu veriyle desteklenmedi.
- **Bu, düşüş olmadığının kanıtı değildir.** DENTEX testinde yalnızca 53 periapikal lezyon var. Güven aralığı, duyarlılıkta 0,152'ye varan bir düşüşle de 0,095'e varan bir artışla da uyumlu.
- **Düşük duyarlılık Tufts'a özgü değil.** Model, kendi veri setinin testinde de periapikal lezyonların yalnızca yaklaşık beşte birini yakaladı.

**Tablo X.** İkincil ölçütlerle periapikal lezyon duyarlılığı (DENTEX test, 164 görüntü; Tufts, 1000 görüntü).

| Veri seti | Ölçüt | Yakalanan / lezyon | Duyarlılık | %95 güven aralığı |
|---|---|---|---|---|
| DENTEX test | Kesişim oranı ≥ 0,5, bire bir | 10 / 53 | 0,189 | 0,106 – 0,314 |
| Tufts | Katı ölçüt (doğru diş) | 30 / 217 | 0,138 | 0,099 – 0,190 |

Kaynak: `results/tufts/dusus.csv` (`karsilastirma` = ikincil).

Bu iki satır farklı kurallarla hesaplandı; bu yüzden aralarındaki fark verilmedi ve yorumlanmadı. Yalnızca her veri setinde sonucun ölçüt seçimine ne kadar bağlı olduğunu gösterirler.

**Ölçütle ilgili notlar:**
- **"Değiyor" kuralı DENTEX'te şöyle uygulandı:** Bir periapikal lezyon kutusu, aynı tanıyı taşıyan ve güveni rapor eşiğinde (0,35) ya da üstünde olan bir model bulgusuyla en az bir pikselde kesişiyorsa yakalanmış sayılır. Sayım kaydedilmiş test raporlarından yapıldı; model yeniden çalıştırılmadı.
- **Neden kesişim oranı değil:** Tufts maskesi yalnızca lezyonu, model kutusu ise dişi çevreler (§5). Bu yüzden kesişim oranı Tufts'ta doğru tespitleri de kaçırılmış sayar. İki veri setine aynı kural ancak "değiyor" ile uygulanabilir.
- **Bilinen sınır:** DENTEX'te de "değiyor" kuralı cömert olabilir, çünkü komşu diş kutuları birbirine bindiği için komşu dişe konan bir periapikal bulgu da gerçek kutuya değip yakalanmış sayılabilir.

### 8.3 Keşif analizi: lezyonlu gömülü diş

**Tablo X.** Keşif analizi: lezyonlu gömülü diş duyarlılığı (Tufts, 1000 görüntü; 46 görüntüde 48 lezyon).

| Ölçüt | Yakalanan / lezyon | Duyarlılık | %95 güven aralığı |
|---|---|---|---|
| Perikoronal lezyona değen "gömülü diş" bulgusu | 40 / 48 | 0,833 | 0,704 – 0,913 |

Kaynak: `results/tufts/kesif_duyarlilik.csv`; güven aralığı bu sayılardan hesaplandı.

Bu sonuç dikkatle okunmalıdır:
- Ölçülen şey gömülü diş tespiti değil; perikoronal lezyonun yanında bir "gömülü diş" bulgusu olup olmadığıdır (§4).
- Model 1000 röntgende toplam 1124 gömülü diş bulgusu verdi (`results/tufts/ozet.csv`). Bu kadar çok bulgu varken bir perikoronal lezyona değen bir bulgu çıkması kolaylaşır.
- Tufts lezyonsuz gömülü dişleri etiketlemediği için bu bulguların ne kadarının gerçekten gömülü diş olduğu ölçülemiyor.
- Örnek sayısı küçük (46 röntgende 48 lezyon). Bu sonuç ana sonuç değildir ve hipotez testine girmez.

### 8.4 Değerlendirilemeyen tanılar (çürük, derin çürük)

Model 1000 Tufts röntgeninde 1583 çürük ve 416 derin çürük bulgusu verdi (`results/tufts/ozet.csv`). Tufts'ta çürük etiketi olmadığı için bu bulguların doğru mu yanlış mı olduğu söylenemez. Bunlar yanlış alarm sayılmadı ve duyarlılık satırları boş bırakıldı (`duyarlilik.csv`'de `gercek_bulgu = 0`).

### 8.5 Numaralandırma doğruluğu

Tufts'ta numaralı kalıcı diş bulunan 968 röntgende 25.254 kalıcı diş değerlendirildi.

**Tablo X.** Diş bulma ve numaralandırma doğruluğu (Tufts, 968 görüntü, 25.254 kalıcı diş).

| Ölçüt | Sayı | Oran |
|---|---|---|
| Model diş kutusuyla eşlenen Tufts dişi (kesişim oranı ≥ 0,5) | 22.408 / 25.254 | %88,7 |
| Eşlenen dişte numara doğru | 20.495 / 22.408 | **%91,5** |
| Eşlenen dişte kadran doğru | 22.351 / 22.408 | %99,7 |
| Sağ–sol karışması (ayna hatası) | 54 / 22.408 | %0,2 |

Kaynak: `results/tufts/numara_dogrulugu.csv`.

Eşlenen dişlerde ortanca kesişim oranı 0,733.

**Tablo X.** Diş türüne göre bulma ve numaralandırma doğruluğu (Tufts, 968 görüntü, 25.254 kalıcı diş).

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

## 9. Yorum

**Model periapikal lezyonların iki veri setinde de yalnızca yaklaşık beşte birini yakaladı; Tufts'ta belirgin bir düşüş görülmedi.** Duyarlılık DENTEX testinde 0,226, Tufts'ta 0,212 (§8.2). Model Tufts'ta periapikal lezyonu 1000 röntgenin yalnızca 104'ünde bildirdi; yani sorun çok sayıda yanlış bulgu değil, bulgunun çoğu lezyonda hiç üretilmemesi.

Bu sonuç iki noktaya işaret ediyor:
- Zayıflık modelin kendi veri setinde de var. Bu yüzden Tufts'taki düşük duyarlılık yalnızca kurum, cihaz ya da çözünürlük farkıyla açıklanamaz. Olası bir neden eğitimdeki örnek azlığı: DENTEX eğitim setinde periapikal lezyon 158 kutuyla en küçük sınıf (`results/veri/sinif_dagilimi.csv`). Bu çalışmada bu neden ayrıca sınanmadı.
- Benzer duyarlılık, modelin Tufts'a sorunsuz genellendiği anlamına gelmez. Karşılaştırma tek bir tanıyla, az sayıda DENTEX lezyonuyla ve farklı etiketleme kurallarıyla yapıldı (Sınırlılıklar madde 5 ve 9).

**Numaralandırma Tufts'ta yüksek doğrulukta.** Model Tufts dişlerinin %88,7'sini buldu ve bulduklarının %91,5'ine doğru numara verdi. DENTEX'te aynı ölçütle hesaplanmış bir sayı olmadığı için bu doğruluğun ne kadar korunduğu söylenemez.

Bu bulgular bir araştırma prototipine aittir; klinik kullanım hakkında bir sonuç çıkarılmamalıdır.

### Sınırlılıklar

1. "Başka hastanede çalışıyor mu?" sorusu Tufts'ta **yalnızca periapikal lezyon** için cevaplanabiliyor. Çürük ve derin çürük için karşılaştırılacak etiket yok.
2. Gömülü diş için ölçülen şey, gömülü diş tespiti değil, "lezyonlu gömülü diş" duyarlılığıdır. Örnek sayısı da azdır (46 görüntü).
3. Tufts uzmanı her lezyonu işaretlemiş olmayabilir. Bu yüzden yanlış alarm sayısı ana ölçüt olarak kullanılmadı.
4. "Değiyor" kuralı gevşektir: Lezyonu komşu dişe atfeden bir bulgu da doğru sayılabilir. Bu etki katı ölçütle ayrıca raporlandı. DENTEX tarafındaki karşılığı §8.2'dedir.
5. Tufts röntgenleri DENTEX'tekilerden küçüktür (1615 × 840). Kurum ve çözünürlük farkının duyarlılığa etkisi bu çalışmada birbirinden ayrılamıyor; zıt yönde etkiler birbirini gizlemiş de olabilir.
6. Süt dişleri değerlendirme dışında tutuldu. Karışık dişlenmeli (çocuk) röntgenlerde numaralandırma doğruluğu yalnızca kalıcı dişlerle ölçüldü.
7. Uzman etiketleri tek bir uzmana, öğrenci etiketleri tek bir öğrenciye aittir.
8. Tufts'taki hata analizi yalnızca periapikal lezyonu kapsar. Buna K1'in hata panelleri (18 örnek, seed 42; `results/hata_analizi/secilen_ornekler.csv`) ve §8.1'deki gözle inceleme dahildir. Tufts'ta başka tanı etiketi olmadığı için bu gözlemler çürük ve derin çürüğe genellenemez.
9. DENTEX testi ile karşılaştırma yalnızca 53 DENTEX lezyonuna dayanır ve iki veri setinin etiketleri farklı kurallarla yapılmıştır: DENTEX kutusu dişi ya da bir bölümünü, Tufts maskesi yalnızca lezyonu işaretler. Güven aralıkları lezyonları birbirinden bağımsız sayar.

## Kaynaklar (ana rapor listesinde olmayanlar)

Yok. Bu bölümde atıf yapılan Panetta ve ark. (2022) ana rapor kaynak listesindedir.
