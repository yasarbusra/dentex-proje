# Tufts Dental Database'de dış test

> Sahibi: K4 · Rapor bölümü (K4-G1) · Sürüm: modelden bağımsız kısımlar (2026-12-02). Model sonucu gerektiren başlıklar K4-E tamamlanınca doldurulacak.
> Bu bölümde Tufts röntgeni, maskesi ya da göz haritası içeren görsel yoktur (karar D-17). Tablolar yalnızca sayı içerir.

## 1. Amaç

DENTEX üzerinde eğitilen model, eğitimde hiç görmediği ve başka bir kurumdan gelen panoramik röntgenlerde de çalışıyor mu? Bu soruyu Tufts Dental Database (Panetta ve ark., 2022) ile sınadık. Model Tufts'ta **yeniden eğitilmedi ve hiçbir ayarı değiştirilmedi**. Eşikler ve ağırlıklar DENTEX doğrulama setinde seçilip donduruldu. Tufts sonuçlarına bakılarak hiçbir şey değiştirilmedi.

## 2. Veri

Tufts Dental Database 1000 panoramik röntgen içerir. Bütün röntgenler 1615 × 840 pikseldir; DENTEX röntgenlerinin genişliği ise 1976–3139 piksel arasındadır. Her röntgen için şu veriler vardır:

| Veri | Biçim | Bu çalışmada kullanımı |
|---|---|---|
| Uzman anormallik etiketi | Poligon (JSON) ve ikili maske | Dış testin gerçek etiketi |
| Öğrenci anormallik etiketi | Aynı yapıda | Göz analizinde uzman–öğrenci kıyası (K5) |
| Numaralı diş poligonları | JSON, Evrensel numaralandırma sistemi | Diş kimliği, sağlıklı diş grubu, numaralandırma doğruluğu |
| Uzman ve öğrenci göz haritası | Gri tonlu ısı haritası (JPEG) | Göz analizi (K5) |
| Açıklama metni | Serbest metin | Yalnız kategori eşlemesinin gerekçesinde |

Uzman anormallikleri **lezyonun konumuna** göre dört kategoride etiketlemiştir:

| Tufts kategorisi | Nesne | Görüntü |
|---|---|---|
| Normal (anormallik yok) | — | 660 |
| Periapikal (kök ucu çevresi) | 217 | 210 |
| Dişten kaynaklanmayan | 105 | 100 |
| Perikoronal (diş tacı çevresi) | 48 | 46 |
| Kökler arası | 4 | 4 |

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

| Tufts kategorisi | DENTEX tanısı | Analizdeki yeri | Gerekçe |
|---|---|---|---|
| Periapikal | periapikal lezyon | **ana** | İki tanım aynı lezyonu anlatıyor. |
| Perikoronal | gömülü diş | **keşif** | İki etiket ilişkili ama eşdeğer değil. Perikoronal görüntülerin %50'sinin açıklamasında gömülü ya da sürmemiş diş geçiyor; öteki görüntülerde bu oran %1,4. Ancak Tufts lezyonsuz gömülü dişleri hiç etiketlememiş. |
| Dişten kaynaklanmayan | — | dışarıda | DENTEX'te karşılığı yok. |
| Kökler arası | — | dışarıda | DENTEX'te ayrı bir tanı değil; yalnızca 4 örnek var. |

| DENTEX tanısı | Tufts'ta ne olur |
|---|---|
| periapikal lezyon | Duyarlılık hesaplanır (ana ölçüt). |
| gömülü diş | Yalnızca "lezyonlu gömülü diş" keşif analizi olarak, ayrı raporlanır. |
| çürük, derin çürük | **Değerlendirilemez.** Modelin bu tanıları yanlış alarm sayılmaz; yalnızca kaç tane olduğu raporlanır. |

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

**Kuralın bilinen gevşekliği ve buna karşı alınan önlem:** Panoramik röntgende diş kutuları birbirine biner. Tufts'ta bir periapikal lezyon ortalama 2–3 diş kutusuna değer: 200 görüntünün 53'ünde 1 dişe, 58'inde 2 dişe, 29'unda 3 dişe, 60'ında 4 ya da daha fazla dişe değiyor. Lezyon alanının en çok örtüştüğü dişe düşen payı ortanca %66'dır. Bu yüzden model lezyonu komşu dişe atfetse bile "değiyor" kuralına göre doğru sayılabilir. Bunu ölçmek için ikinci, daha katı bir duyarlılık da raporlandı:

- **Katı ölçüt:** Lezyon, ancak onu yakalayan bulgunun dişi lezyonun **en çok örtüştüğü Tufts dişiyse** yakalanmış sayılır.
- Diş kimliği numarayla değil piksel örtüşmesiyle belirlenir. Böylece modelin numaralandırma hatası bu ölçüte karışmaz.

**Kutu ve koordinat ayrıntıları:**
- Değme testi tanı kutusuyla yapılır. Çıktı tablosuna (S9) diş kutusu yazılır; diş bulunamadıysa tanı kutusu yazılır ve diş numarası boş kalır.
- Kaçırılan lezyonun kutusu, lezyonun en çok örtüştüğü kalıcı dişin kutusudur. Lezyon hiçbir kalıcı dişe değmiyorsa lezyonun kendi kutusu kullanılır.
- Koordinatlar orijinal röntgen pikselidir. Kutu, göz analizindeki yuvarlamayla aynı şekilde aşağı/yukarı yuvarlanır ve görüntüye kırpılır.

## 6. Yöntemin kendi kendini sınaması

Model sonuçlarından önce, eşleştirme ve ölçüm kodunun doğru çalıştığı Tufts'un kendi gerçek etiketleriyle sınandı. Gerçek etiketler model çıktısı gibi kodun içinden geçirildi.

| Sınama | Beklenen | Sonuç (1000 görüntü) |
|---|---|---|
| Gerçek etiketten üretilen "rapor" → periapikal duyarlılık | %100 | 217/217 (%100) |
| Aynısı, katı ölçütle | %100 | 217/217 (%100) |
| Gerçek etiket → gömülü diş (keşif modu) | %100 | 48/48 (%100) |
| Bütün kutular görüntünün köşesine kaydırıldığında | %0 | 0/217 (%0) |
| Gerçek diş numaraları → numaralandırma doğruluğu | %100 | 25.254/25.254 kalıcı diş (%100) |
| Sağ ve sol karıştırılmış numaralar → numaralandırma doğruluğu | %0 | %0 (ayna hatası %100) |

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

### 8.1 Periapikal lezyon duyarlılığı

### 8.2 DENTEX'ten Tufts'a düşüş

### 8.3 Keşif analizi: lezyonlu gömülü diş

### 8.4 Değerlendirilemeyen tanılar (çürük, derin çürük)

### 8.5 Numaralandırma doğruluğu

## 9. Yorum

## 10. Sınırlılıklar

1. "Başka hastanede çalışıyor mu?" sorusu Tufts'ta **yalnızca periapikal lezyon** için cevaplanabiliyor. Çürük ve derin çürük için karşılaştırılacak etiket yok.
2. Gömülü diş için ölçülen şey, gömülü diş tespiti değil, "lezyonlu gömülü diş" duyarlılığıdır. Örnek sayısı da azdır (46 görüntü).
3. Tufts uzmanı her lezyonu işaretlemiş olmayabilir. Bu yüzden yanlış alarm sayısı ana ölçüt olarak kullanılmadı.
4. "Değiyor" kuralı gevşektir: Lezyonu komşu dişe atfeden bir bulgu da doğru sayılabilir. Bu etki katı ölçütle ayrıca raporlandı.
5. Tufts röntgenleri DENTEX'tekilerden küçüktür (1615 × 840). Görülecek performans düşüşünün bir kısmı kurum farkından değil, çözünürlük farkından kaynaklanıyor olabilir. Bu çalışmada iki etki birbirinden ayrılamıyor.
6. Süt dişleri değerlendirme dışında tutuldu. Karışık dişlenmeli (çocuk) röntgenlerde numaralandırma doğruluğu yalnızca kalıcı dişlerle ölçüldü.
7. Uzman etiketleri tek bir uzmana, öğrenci etiketleri tek bir öğrenciye aittir.

## Kaynak

Panetta K, Rajendran R, Ramesh A, Rao SP, Agaian S. Tufts Dental Database: A Multimodal Panoramic X-Ray Dataset for Benchmarking Diagnostic Systems. *IEEE Journal of Biomedical and Health Informatics*. 2022;26(4):1650-1659.
