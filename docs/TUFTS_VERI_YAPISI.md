# Tufts Dental Database — Veri Yapısı (K4-A)

> Sahibi: K4 · İnceleme tarihi: 2026-12-01 · Durum: ilk sürüm, ekip incelemesi bekliyor
> Bu belge **yalnızca yapı bilgisi ve sayılar** içerir. Tufts görüntüsü, maskesi, göz haritası ya da açıklama metni bu depoya girmez (lisans, Kural 8).

**İnceleme yöntemi:** Veri, depo dışındaki indirilmiş zip dosyasından (`raw-…-1-001.zip`, 298 MB) **diske çıkarılmadan**, bellekte açılarak okundu. Ölçümler terminalde çalıştırılan tek seferlik Python betikleriyle (`zipfile`, `json`, `numpy`, `Pillow`) yapıldı. Betikler depoya kaydedilmedi. Aşağıdaki her sayı bu ölçümlerin çıktısıdır.

Belgede `<TUFTS>` kısaltması, zip açıldığında oluşan `raw/Tufts/` klasörü anlamına gelir.

> **Kutu mu, maske mi? (netleştirme)** Veride sınırlayıcı kutu **yalnızca dişler için** var: `Segmentation/teeth_bbox.json` ve `Segmentation/teeth_polygon.json` dosyalarında, her dişin `"bounding box"` alanında. Bu kutular **bir dişi** çevreler, numarası `"title"` alanındadır. Koordinat sırası `[y1, x1, y2, x2]`'dir (§5, §10).
> **Anormallikler için kutu yoktur.** Anormallikler yalnızca poligon (`Expert/expert.json` ve `Student/student.json` → `Label.objects[].polygons`, `[x, y]` sırasında) ve bu poligonlardan üretilmiş ikili maske görüntüsü (`Expert/mask/`, `Student/mask/`) olarak verilmiştir. Bir anormallik için kutu gerekiyorsa poligondan ya da maskeden hesaplanmalıdır.

---

## 1. Klasör ağacı ve dosya sayıları

Dış zip'in içinde dört ayrı zip var. Her biri açıldığında aşağıdaki yapı oluşur.

```
<TUFTS>/
├── Radiographs.zip    (119 MB)
│   └── Radiographs/                              1000 × .JPG   (röntgenler)
├── Expert.zip         (49 MB)
│   └── Expert/
│       ├── expert.json                           1 dosya, 13,5 MB (uzman etiketleri + açıklamaları)
│       ├── mask/                                 1000 × .JPG   (uzmanın anormallik maskeleri)
│       └── gaze_map/
│           ├── gray/                             1000 × .JPG   (uzmanın gri tonlu göz haritası)
│           └── quantized/                        1001 × .JPG   (renkli, kademelendirilmiş göz haritası; 1 fazla dosya, bkz. §2)
├── Student.zip        (43 MB)
│   └── Student/
│       ├── student.json                          1 dosya, 5,3 MB (öğrenci etiketleri + açıklamaları)
│       ├── mask/                                 1000 × .JPG   (öğrencinin anormallik maskeleri)
│       └── gaze_map/
│           ├── gray/                             1000 × .JPG
│           └── quantized/                        1000 × .JPG
└── Segmentation.zip   (87 MB)
    └── Segmentation/
        ├── teeth_bbox.json                       1 dosya, 1,5 MB  (numaralı diş kutuları)
        ├── teeth_polygon.json                    1 dosya, 285 MB  (numaralı diş poligonları + kutular)
        ├── teeth_mask/                           1000 × .jpg   (bütün dişler tek ikili maskede)
        └── maxillomandibular/                    1000 × .jpg   (çene bölgesi maskesi)
```

Notlar:
- Uzantı yazımı klasöre göre değişiyor: `Radiographs`, `Expert`, `Student` altında **`.JPG`** (büyük harf), `Segmentation` altında **`.jpg`** (küçük harf). Linux ve Colab büyük/küçük harfe duyarlıdır. Yükleyici yolu klasöre göre kurmalıdır.
- Açılmış veri toplamda yaklaşık 680 MB tutar (Segmentation 359 MB, Radiographs 121 MB, Expert 103 MB, Student 97 MB).

## 2. Dosyalar birbirine nasıl bağlanıyor

Bağ **dosya adındaki sayısal kimlikle** kuruluyor. Bütün klasörlerde aynı 1000 kimlik var: aralık 1–1051, 51 numara hiç kullanılmamış (ör. 3, 10, 18, 32, 41 …). JSON dosyalarında her kayıt `"External ID"` alanıyla aynı kimliğe bağlanıyor (ör. `"53.JPG"`, Segmentation'da `"797.jpg"`).

Ölçülen tutarlılık:
- 9 görüntü klasörünün hepsinde kimlik kümesi röntgen kümesiyle **birebir aynı**: eksik ya da fazla kimlik yok.
- `expert.json`, `student.json` ve `teeth_bbox.json` 1000'er kayıt içeriyor ve kimlikleri tekrar etmiyor.
- **Tek istisna:** `Expert/gaze_map/quantized/` içinde 1001. dosya olarak `510 (<kişi adı>).JPG` var. Adında bir kişi adı geçiyor. Bu dosya `510.JPG` ile **bayt bayt aynı** (MD5 özeti eşit). Yükleyici bunu atlamalı: yalnızca adı tamamen rakamdan oluşan dosyalar alınmalı.

Üç örnek (aynı kimliğe ait dosyalar):

| Kimlik | Röntgen | Uzman göz haritası | Uzman maskesi | Diş maskesi | JSON kaydı |
|---|---|---|---|---|---|
| 1 | `Radiographs/1.JPG` | `Expert/gaze_map/gray/1.JPG` | `Expert/mask/1.JPG` | `Segmentation/teeth_mask/1.jpg` | `expert.json` → `"External ID": "1.JPG"` |
| 100 | `Radiographs/100.JPG` | `Expert/gaze_map/gray/100.JPG` | `Expert/mask/100.JPG` | `Segmentation/teeth_mask/100.jpg` | `"100.JPG"` |
| 797 | `Radiographs/797.JPG` | `Expert/gaze_map/gray/797.JPG` | `Expert/mask/797.JPG` | `Segmentation/teeth_mask/797.jpg` | `teeth_bbox.json` → `"797.jpg"` |

Hizalama kontrolü: Anormallik içeren 339 uzman görüntüsünde, normalize edilmiş göz haritasının maske içine düşen payı, maskenin alan payının **ortanca olarak 9,9 katı**. Yalnızca 3 görüntüde bu oran 1'in altında. Yani göz haritaları ile maskeler aynı koordinat sisteminde ve uzman gerçekten lezyona bakmış.

## 3. Göz izleme verisinin biçimi

**Hazır bir ısı haritası görüntüsü.** Bakış noktası listesi, zaman bilgisi ya da bakış süresi dosyası **yok**. Her röntgen için iki sürüm var:

| Klasör | Biçim | Değerler | Ne işe yarar |
|---|---|---|---|
| `gaze_map/gray/` | JPEG, RGB modunda ama üç kanal birebir aynı (gri) | 0–255. Her görüntüde en yüksek değer genelde 255 (1000 haritanın 998'inde ≥ 250; en düşük tepe değeri 135) | **Analizde kullanılacak sürüm.** Görüntü başına en yüksek noktaya göre ölçeklenmiş görece yoğunluk |
| `gaze_map/quantized/` | JPEG, renkli (mavi zemin üzerinde renk kodlu kademeler) | Kanallar farklı. Kırmızı kanal 0–~140, mavi kanal zeminde yaklaşık 76 | Görselleştirme amaçlı. Değerler renk kodlaması olduğu için **analizde kullanılmamalı** |

Örnek dosya: `Expert/gaze_map/gray/1.JPG`
- Boyut 1615 × 840 piksel, RGB modu, üç kanal arasındaki en büyük fark 0.
- Ortalama değer 10,0. Piksellerin %22,7'si 10'un üzerinde, %1,3'ü 128'in üzerinde.
- Değer dağılımı (piksel sayısı): 0 → 664.047 · 1–4 → 226.301 · 5–9 → 134.971 · 10–24 → 184.578 · 25–49 → 89.391 · 50–99 → 33.002 · 100–149 → 10.512 · 150–199 → 7.389 · 200–255 → 6.409.
- En yoğun nokta (x=534, y=584). Bu görüntüde uzman maskesi aynı bölgede.

Düşük değerlerin (1–4) bir kısmı JPEG sıkıştırma gürültüsü olabilir, ama bu kesin değil (bkz. "Elle kontrol").

## 4. Göz haritasının boyutu röntgenle aynı mı?

**Evet, bütün dosyalarda aynı.** 1000 röntgenin hepsi **1615 × 840** piksel. Göz haritaları (gri ve renkli), uzman ve öğrenci maskeleri, diş maskesi ve çene maskesi de 1000'in 1000'inde röntgenle aynı boyutta. Farklı boyutta tek bir dosya bile yok.

Beş örnek:

| Kimlik | Röntgen | Uzman gri göz haritası | Öğrenci gri göz haritası | Uzman maskesi | Diş maskesi |
|---|---|---|---|---|---|
| 1 | 1615 × 840 | 1615 × 840 | 1615 × 840 | 1615 × 840 | 1615 × 840 |
| 100 | 1615 × 840 | 1615 × 840 | 1615 × 840 | 1615 × 840 | 1615 × 840 |
| 500 | 1615 × 840 | 1615 × 840 | 1615 × 840 | 1615 × 840 | 1615 × 840 |
| 797 | 1615 × 840 | 1615 × 840 | 1615 × 840 | 1615 × 840 | 1615 × 840 |
| 1051 | 1615 × 840 | 1615 × 840 | 1615 × 840 | 1615 × 840 | 1615 × 840 |

Ölçeklemeye gerek yok. Ancak Tufts röntgenleri DENTEX'tekilerden (genişlik 1976–3139 piksel) belirgin şekilde küçük; bunun etkisi için bkz. "Projeye etkisi".

## 5. Diş numaraları ve numaralandırma sistemi

**Diş numarası var, ama görüntüde değil JSON dosyalarında.** `teeth_mask/` bütün dişleri tek bir ikili maskede (beyaz/siyah) tutuyor. 128 üstündeki 127 farklı değer yalnızca JPEG gürültüsü; dişler numaraya göre farklı tonla kodlanmamış. Numaralar `teeth_bbox.json` ve `teeth_polygon.json` içinde, her diş için `"title"` alanında.

**Kullanılan sistem: Evrensel Numaralandırma Sistemi (1–32), FDI değil.** Dört bağımsız kanıt:

1. **Etiket kümesi.** `"title"` değerleri `1`–`32` ve `A`–`T` (20 harf). Evrensel sistemde kalıcı dişler 1–32, süt dişleri A–T harfleriyle gösterilir. FDI'de 11–48 ve süt dişleri için 51–85 kullanılır; 19, 20, 29, 30 gibi numaralar FDI'de **geçersizdir** ama burada yüzlerce kez geçiyor.
2. **Seyrek numaralar.** En az görülen numaralar **1 (354), 16 (367), 17 (379), 32 (380)**. Ötekilerin hepsi 750 ile 945 arasında. Evrensel sistemde bunlar dört üçüncü büyük azı dişidir (20 yaş dişleri). Bu dişlerin sık eksik olması beklenen bir durum. FDI olsaydı seyrek olanlar 18, 28, 38, 48 olurdu; oysa burada 18 numara 778 kez geçiyor.
3. **Konum** (numara başına ortalama kutu merkezi, görüntü 1615 × 840):

   | Numara | x | y | Konum |
   |---|---|---|---|
   | 1 | 442 | 344 | görüntünün sol üstü |
   | 8 | 786 | 407 | üst, orta hattın hemen solu |
   | 9 | 839 | 408 | üst, orta hattın hemen sağı |
   | 16 | 1176 | 350 | sağ üst |
   | 17 | 1205 | 518 | sağ alt |
   | 24 / 25 | 829 / 795 | 567 / 566 | alt, orta hattın iki yanı |
   | 32 | 417 | 514 | sol alt |

   Numaralar hastanın sağ üst arka dişinden (1) başlayıp üst çenede soldan sağa, alt çenede sağdan sola dönüyor. Bu Evrensel sistemin tanımıdır. Görüntünün solu hastanın sağı (DENTEX ile aynı yönelim).
4. **Açıklama metinleri.** Uzman ve öğrenci açıklamalarında geçen bütün diş numaraları 1–32 arasında; 33 ve üzeri hiç geçmiyor. Bir açıklama "sağ alt çene" ile 30 numarayı birlikte anıyor; Evrensel sistemde 30, sağ alt birinci büyük azı dişidir.

Ek bilgiler:
- Süt dişleri (A–T) toplam 746 etikette var (ilk sürümde yanlışlıkla 857 yazılmıştı; yükleyici raporuyla düzeltildi). Yani karışık dişlenme (çocuk) röntgenleri de veride. DENTEX süt dişi içermiyor ve projede kapsam dışı.
- 32 görüntünün diş kutusu listesi **boş**. Görüntü başına diş sayısı 0 ile 48 arasında; en sık 28 ve 32.
- **Koordinat sırası (önemli, görsel olarak doğrulandı):** `teeth_bbox.json` içindeki diş kutusu `"bounding box"` değeri **`[y1, x1, y2, x2]`** sırasında, `[x1, y1, x2, y2]` değil. Sayısal kanıt: ilk sütunun en büyük değeri 699, üçüncüsünün 795 (görüntü yüksekliği 840); ikinci ve dördüncü sütunlar 1615'e kadar çıkıyor (görüntü genişliği). `[y1, x1, y2, x2]` yorumunda diş maskesi kutuların %73–78'ini dolduruyor; öteki yorumda kutular maskenin dışında kalıyor. Görsel kanıt için bkz. §10.1. Poligonlar ise **`[x, y]`** sırasında.
- **Bozuk kutular:** 26.005 diş kutusunun 117'si (99 görüntüde) neredeyse nokta büyüklüğünde: yükseklik 30 pikselden ya da genişlik 15 pikselden az, bir kısmı 1 × 1 piksel. Normal bir diş kutusu ortanca 149 × 56 piksel. Örnek: 797 numaralı görüntüde 4, 10, 15, 21, 22 ve 23 numaralı dişlerin kutuları 1–4 piksel; dişler diş maskesinde görünüyor. Yükleyici bu kutuları atmalı ya da diş poligonundan yeniden hesaplamalı. Aynı görüntüde aynı numara iki kez geçmiyor.

## 6. Anormallik kategorileri ve sayıları

Etiketler hem **maske** (`Expert/mask/*.JPG`, ikili, JPEG) hem **poligon** (`expert.json` → `Label.objects[].polygons`) olarak var. **Anormallikler için kutu yok** (§5'teki kutular dişlere aittir). 30 örnekte poligonlardan çizilen alan ile maske arasındaki kesişim/birleşim oranı ortanca 1,0; yani maske poligonlardan üretilmiş. Bir nesne birden fazla poligondan oluşabiliyor (1 ile 10'dan fazla arasında).

**Kategoriler hastalık türüne göre değil, lezyonun konumuna göre tanımlanmış.** Uzman etiketleri (`expert.json`):

| Kategori (`title`) | Nesne sayısı | En az bir tane içeren görüntü |
|---|---|---|
| None (normal) | 660 | 660 |
| Periapical (kök ucu çevresi) | 217 | 210 |
| Non-Odontogenic (dişten kaynaklanmayan) | 105 | 100 |
| Pericoronal (diş tacı çevresi) | 48 | 46 |
| Inter-Radicular (kökler arası) | 4 | 4 |

Anormallik içeren uzman görüntüsü: **340**. Görüntü başına nesne sayısı: 971 görüntüde 1, 25'inde 2, 3'ünde 3, 1'inde 4. Normal ("None") kayıtlarda `polygons` ve `classifications` alanları liste değil, `"none"` metni.

Veri setinin resmi sayfası (tdd.ece.tufts.edu) sınıflandırmanın **beş düzeyde** yapıldığını söylüyor: anatomik konum, çevre (sınır) özellikleri, radyoyoğunluk, çevre yapılara etkisi ve anormallik kategorisi. Birinci düzey (anatomik konum) yukarıdaki `title` alanıdır. Kalan dört düzey her nesnenin `classifications` alanında "Level one"…"Level four" adlarıyla duruyor. Aşağıdaki eşleştirme değerlerden çıkarıldı ve resmi sayfadaki sırayla tutarlı (uzman, nesne sayısı):

| Veri alanı | Resmi düzey adı | Değerler |
|---|---|---|
| `title` | Anatomik konum | yukarıdaki tablo |
| Level one | Çevre (sınır) özellikleri | Well Defined (iyi sınırlı) 231 · Ill Defined (kötü sınırlı) 143 |
| Level two | Radyoyoğunluk | Radiolucent (radyolüsent) 128 · Radiopaque (radyoopak) 125 · Mixed-Septae/Calcification (karışık) 109 · None 11 |
| Level three | Çevre yapılara etkisi | None 341 · Root Resporation (kök erimesi; veride bu yazımla) 29 · Thinning (incelme) 18 · Degeneration 9 · Osseous Expansion 4 · Expansion into soft tissue 1 |
| Level four | Anormallik kategorisi (birden fazla seçilebilir) | Inflammation (iltihap) 226 · Developmental (gelişimsel) 121 · Benign Cyst Neoplasia (iyi huylu kist/tümör) 39 · Metabolic/Systemic 12 · None 10 · Trauma 9 · Dysplasia 8 · Malignant Neoplasia 2 |

**Çürük, derin çürük ve gömülü diş için ayrı bir kategori yok.**

Tutarsızlık: 449 numaralı görüntü uzman JSON'unda "Non-Odontogenic" (2 poligon) olarak etiketli, ama `Expert/mask/449.JPG` tamamen siyah (en yüksek değer 0). İnceleme sonucu için bkz. §10.5. Maskeyle etiket arasında başka uyumsuzluk yok: 339 görüntüde ikisi uyumlu anormal, 660 görüntüde ikisi uyumlu normal.

## 7. Öğrenci verisi

**Var**, ve uzmanla aynı yapıda: `Student/student.json`, `Student/mask/` (1000), `Student/gaze_map/gray/` (1000), `Student/gaze_map/quantized/` (1000). Bütün kimlikler uzmanla aynı.

| Kategori | Öğrenci nesne | Öğrenci görüntü |
|---|---|---|
| None | 802 | 799 |
| Periapical | 129 | 124 |
| Non-Odontogenic | 50 | 50 |
| Pericoronal | 29 | 29 |
| Inter-Radicular | 9 | 9 |

- Öğrenci etiketlerinde 6 nesnenin `polygons` alanı yok.
- Görüntü başına kategori kümesi uzmanla **743 / 1000** görüntüde aynı. 620 görüntüyü ikisi de normal saymış.
- Makalenin ResearchGate sayfasında görünen alıntıya göre görüntüleri **bir uzman ve bir öğrenci** etiketlemiş (§10.4). Dosya yapısı da görüntü başına tek öğrenci kaydı gösteriyor.

Sonuç: **K5-G (öğrenci–uzman tavan kıyası) yapılabilir.**

## 8. Sesli düşünme metinleri ve uzman açıklamaları

Ayrı bir ses ya da metin dosyası **yok**. Açıklamalar JSON kayıtlarının içinde:
- `Expert/expert.json` → her kaydın `"Description"` alanı (düz metin, İngilizce)
- `Student/student.json` → aynı alan

Yapı (değerler kısaltıldı):

```json
[
  {
    "External ID": "<kimlik>.JPG",
    "Description": "<serbest metin>",
    "Label": {
      "objects": [
        {"title": "Periapical", "value": "periapical",
         "classifications": [{"title": "Level one", "answer": {"title": "Well Defined"}}, "..."],
         "polygons": [[[x, y], [x, y], "..."], "..."]}
      ],
      "classifications": []
    }
  }
]
```

- 1000 kaydın hepsinde açıklama dolu. Uzman açıklamalarının 663'ü "within normal limits" ile başlıyor. Uzunluk 4 ile 437 karakter arasında (ortalama 59).
- Uzman metinleri kısa radyoloji raporu üslubunda: lezyonun yeri, sınırı, yoğunluğu, olası tanısı ve diş numarası.
- Öğrenci metinleri konuşmadan yazıya geçirilmiş gibi duruyor ("görüntü numarası … şurada … var" kalıbı). Bunların gerçekten sesli düşünme kaydının yazıya dökümü olup olmadığı veride belirtilmiyor.
- Açıklamalarda diş numarası Evrensel sistemle geçiyor (bkz. §5). Bazı açıklamalar maskede kategorisi olmayan bulgulardan da söz ediyor; örneğin bir öğrenci açıklaması "geniş çürük" diyor.

## 9. README, lisans, kullanım şartı

**Veri paketinin içinde README, lisans ya da kullanım şartı dosyası yok.** Dört iç zip'te yalnızca görüntüler ve dört JSON dosyası var.

- Dış zip'in adı (`raw-20261201T184301Z-1-001.zip`) Google Drive'ın klasör indirme biçimine uyuyor. Drive büyük klasörleri birden fazla parçaya bölebilir (`-1-001`, `-1-002` …). Bu parçadaki dört alt kümenin hepsi 1000 görüntüyle tam görünüyor, ama Drive'daki kaynak klasörde başka dosya (ör. lisans belgesi) olup olmadığı buradan bilinemiyor.
- Kullanım koşulları için geçerli kaynak, veriye erişim başvurusu sırasında kabul edilen şartlar ve şu makaledir: Panetta K. ve arkadaşları, "Tufts Dental Database", IEEE Journal of Biomedical and Health Informatics 26(4), 2022, sayfa 1650–1659. Proje kuralı (Kural 8, karar D-17) bu belgeden bağımsız olarak geçerli: Tufts verisi depoya, rapor eklerine ve açık klasörlere konmaz.

---

## Projeye etkisi

### Göz analizi için hazır harita mı var, yoksa noktalardan harita mı üretilmeli?
**Hazır harita var, noktalardan üretmeye gerek yok.** `Expert/gaze_map/gray/*.JPG` doğrudan kullanılabilir.
- Yükleyici (`goz_haritasi_yukle`, S8) şunları yapmalı: tek kanalı alıp `float64`'e çevirmek, toplamı 1 olacak şekilde normalize etmek. Harita zaten röntgen boyutunda, ölçeklemeye gerek yok.
- `fiksasyon_noktalari()` her zaman `None` döndürür. Bu yüzden K5-E3'teki bakış noktasına dayalı iki ölçüt (normalize edilmiş tarama yolu skoru ve Judd'un eğri altındaki alan ölçütü) **yapılamaz**; adım ⏭️ olarak işaretlenmeli.
- Göz haritasında zaman bilgisi yok. Projedeki "uzman önce şuraya baktı denemez" uyarısı aynen geçerli.
- `quantized/` klasörü analizde kullanılmamalı.

### FDI çevirisi gerekiyor mu?
**Evet.** Tufts Evrensel sistemi (1–32, süt dişleri A–T) kullanıyor. Kalıcı dişler için çeviri:

| Evrensel | FDI |
|---|---|
| 1 → 8 | 18 → 11 (sağ üst; 1 = 18, 8 = 11) |
| 9 → 16 | 21 → 28 (sol üst; 9 = 21, 16 = 28) |
| 17 → 24 | 38 → 31 (sol alt; 17 = 38, 24 = 31) |
| 25 → 32 | 41 → 48 (sağ alt; 25 = 41, 32 = 48) |

- Süt dişleri (A–T) DENTEX'te yok; Tufts'ta diş bazlı değerlendirmeden **çıkarılmalı** ya da `fdi = None` olarak işaretlenmeli.
- Çeviri tablosu ortak modüle (`src/common/fdi.py`, sahibi K6) mi eklenmeli, yoksa yalnızca `src/tufts/` içinde mi kalmalı, bu K6 ile kararlaştırılmalı. Hangisi seçilirse seçilsin, 32 değerin hepsi için birim testi yazılmalı.
- K4-F (Tufts'ta numaralandırma doğruluğu) **yapılabilir**, çünkü diş başına numara ve poligon var.

### Kategori eşlemesi için kritik bulgu (K4-C, K3, K5, K6 için)
Tufts'ta **çürük ve derin çürük kategorisi yok**. Gömülü diş de doğrudan etiketlenmemiş. DENTEX'in dört tanısının Tufts'taki olası karşılıkları:

| DENTEX tanısı | Tufts karşılığı | Değerlendirme |
|---|---|---|
| Periapikal lezyon | Periapical (217 nesne, 210 görüntü) | Doğrudan eşleşme. Dış testin ana kategorisi |
| Gömülü diş | Pericoronal (48 nesne)? | Kısmen ilişkili, eşdeğer değil (kanıt §10.3). Ekip ve danışmanla kararlaştırılmalı |
| Çürük, derin çürük | **Yok** | Tufts'ta duyarlılık ölçülemez. Açıklama metinlerinden çıkarmak güvenilir değil |
| — | Non-Odontogenic, Inter-Radicular | DENTEX karşılığı yok, `null` |

Bunun sonuçları:
- Karar D-09'daki "kategori başına duyarlılık", fiilen **yalnızca periapikal lezyon** (ve kararlaştırılırsa perikoronal/gömülü diş) için hesaplanabilir.
- K5'in "doğru tespit" grubu da yalnızca bu kategorilerden gelir. Örnek sayısı en fazla 210 görüntü düzeyinde kalır.
- Modelin Tufts'ta koyduğu çürük ve derin çürük tanıları, karşılaştırılacak maske olmadığı için "yanlış alarm" sayılmamalı. Değerlendirmeden ayrı tutulmalı.

Bu durum `PROJECT_STATUS.md` §8'e açık soru olarak yazılmalı ve K3, K5 ve K6'ya bildirilmeli.

### Yükleyiciyi (K4-B) doğrudan etkileyen teknik ayrıntılar
- Kutu koordinatı `[y1, x1, y2, x2]`; poligon `[x, y]` (§5).
- Uzantı yazımı klasöre göre değişiyor (`.JPG` / `.jpg`).
- Maskeler JPEG olduğu için kenarlarında ara tonlar var: `> 128` eşiğiyle ikiliye çevrilmeli.
- `510 (<kişi adı>).JPG` kopyası atlanmalı (yalnızca adı tamamen rakam olan dosyalar alınmalı).
- Tufts röntgeni 1615 × 840, DENTEX röntgenlerinin yaklaşık yarısı genişlikte. Model `imgsz=1024` ile çalıştığından görüntü yine yeniden boyutlanır, ama dişler DENTEX'tekinden daha az pikselle temsil edilir. Bu dış test düşüşünün olası nedenlerinden biri olarak raporlanmalı. **Eşik ya da ayar değiştirme gerekçesi değildir.**
- Veride karışık dişlenmeli (çocuk) röntgenler de var (746 süt dişi etiketi). İsteğe bağlı olarak bunlar ayrı raporlanabilir.

### Elle kontrol durumu
İlk sürümdeki 8 maddelik kontrol listesi §10'da tek tek ele alındı. Kısa özet:

| # | Madde | Sonuç |
|---|---|---|
| 1 | Kutu koordinat sırası | ✅ Görsel olarak doğrulandı: `[y1, x1, y2, x2]` |
| 2 | Göz haritasının üretimi | 🟨 Tam metne erişilemedi; özet ve şekil açıklamalarında yöntem yok. Ham harita birikimli bakış yoğunluğu **varsayımıyla** kullanılıyor |
| 3 | Perikoronal ↔ gömülü diş | 🟨 Veriyle ilişki gösterildi; eşleme ekip ve danışman kararı (§11.2) |
| 4 | Öğrenci sayısı, sesli düşünme | ✅ Bir uzman, bir öğrenci (makalenin ResearchGate sayfasındaki alıntı) |
| 5 | Görüntü 449 | ✅ İncelendi: JSON poligonu geçerli, maske dosyası hatalı |
| 6 | Drive kaynak klasörü | ❓ Buradan erişilemez |
| 7 | Erişim şartları | ❓ Resmi sayfada yok |
| 8 | Düzey başlıklarının anlamı | ✅ Resmi sayfadaki beş düzeyle doğrulandı |

**İnsan kontrolü gerekenler** §10.9'da listelendi. Açık kalan yalnızca 6 ve 7 numaralı maddeler.

---

## 10. Elle kontrol sonuçları (2026-12-01)

Bütün çizimler ve görsel kontroller **depo dışında**, K4'ün bilgisayarındaki geçici bir çalışma klasöründe yapıldı. Hiçbir görsel depoya ya da Drive'ın açık klasörlerine konmadı. Kontrolü tekrarlamak isteyen, aşağıdaki tarifi Tufts verisinin bulunduğu yerde, depo dışında uygulamalıdır.

### 10.1 Kutu koordinat sırası — ✅ doğrulandı
**Yöntem:** 5 görüntü seçildi: 1 (periapikal), 74 (perikoronal), 100 (odontojenik olmayan), 181 (kökler arası) ve 797 (normal). Her görüntüde `teeth_bbox.json` kutuları iki şekilde çizildi: `[y1, x1, y2, x2]` yorumu yeşil (diş numarasıyla), `[x1, y1, x2, y2]` yorumu kırmızı. Üzerine diş maskesi yarı saydam mavi, uzman anormallik maskesi yarı saydam sarı, uzman poligonu sarı çizgi olarak eklendi. Görseller açılıp tek tek incelendi.

**Bulgular:**
- **Yeşil kutular (`[y1, x1, y2, x2]`) beş görüntünün beşinde dişlere oturuyor.** Her kutu tek bir dişi, kökleriyle birlikte, mavi diş maskesiyle uyumlu biçimde çevreliyor.
- **Kırmızı kutular (`[x1, y1, x2, y2]`) hiçbir görüntüde dişe oturmuyor.** Sistematik olarak görüntünün sol yarısında, çene kemiğinin altına ve görüntünün alt kenarına ya da dışına dizilmiş durumdalar.
- Numaralar Evrensel sisteme uygun yerde: 1 sol üstte, 8 ile 9 orta hattın iki yanında, 16 sağ üstte, 17 sağ altta, 32 sol altta. Görüntülerin sağ alt köşesindeki "L" (sol) işareti, görüntünün sağının hastanın solu olduğunu doğruluyor.
- **Uzman maskesi ile poligon** beş görüntüde birebir örtüşüyor. Maskeler anlamlı yerlerde:
  - 1: 30 numaralı dişin kökleri çevresinde. Uzman açıklaması da 30 numaralı dişi anıyor.
  - 74: 32 numaralı dişin (sağ alt üçüncü büyük azı) tacının arka yüzünde.
  - 100: sağ alt çenede dişsiz bölgede.
  - 181: 30 ve 31 numaralı dişlerin kökleri arasında.
- **Kusur:** 797'de 4, 10, 15, 21, 22 ve 23 numaralı dişlerin kutuları 1–4 piksel büyüklüğünde. Dişler diş maskesinde görünüyor ama kutuları bozuk. Veri genelinde 117 kutu, 99 görüntü (§5).

### 10.2 Göz haritasının üretimi — 🟨 varsayımla ilerleniyor
**Makalenin tam metnine erişilemedi; özet ve şekil açıklamalarında üretim yöntemi verilmiyor.** Gauss genişliği, bakış süresi ağırlığı ve "gray" ile "quantized" sürümlerin tanımı ne veride, ne resmi sayfada, ne de erişilebilen özet ve şekil açıklamalarında var.

**Varsayım:** Ham gri harita (`gaze_map/gray/`), uzmanın o röntgen üzerindeki **birikimli bakış yoğunluğu** olarak kabul edilir. Bu doğrulanmış bir bilgi değil, bir varsayımdır. Tam metne erişilirse kontrol edilmelidir. Toplamı 1 yapılarak olasılık dağılımı gibi kullanılır. Haritada zaman bilgisi olmadığı için bakış sırası hakkında yorum yapılmaz. Bu varsayım raporun yöntem ve sınırlılık bölümlerinde açıkça yazılmalı.

**Ölçülenler** (her 20. görüntüden biri, 50 uzman gri haritası):
- 1–4 değerli piksellerin ortanca **%61'i**, 20 ve üstü değerli bölgelerden 40 pikselden daha uzakta. Yani bu düşük değerlerin çoğu bakış lekelerinin kuyruğu değil, büyük olasılıkla JPEG gürültüsü ya da zemin.
- Bu düşük değerler, toplamı 1 yapılmış haritada **ortanca %1,25, en fazla %6,1** ağırlık taşıyor. Göz oranı sonucunu ancak küçük ölçüde etkilerler.
- En yoğun noktadan geçen yatay çizgide yarı yükseklik genişliği ortanca **147 piksel** (aralık 123–372). Tek bir Gauss varsayımıyla bu yaklaşık 60 piksellik bir standart sapmaya karşılık gelir. Komşu lekeler birleştiği için bu yalnızca kaba bir tahmindir.

**Öneri:** Ana analiz ham haritayla yapılsın. 5'in altındaki değerleri sıfırlamanın sonucu değiştirmediği ölçüldü (sıra korelasyonu 0,9998; bkz. §11.4), bu yüzden ayrı bir kırpma kararı gerekmiyor. Merkez haritasındaki Gauss genişliği gibi ayarlar bu ölçüme göre seçilmemeli, önceden sabitlenmeli.

### 10.3 Perikoronal ↔ gömülü diş — 🟨 veri kanıtı var, karar insanda
Uzman etiketlerinde perikoronal lezyon içeren 46 görüntü üzerinde:
- **Açıklamalar:** 46 açıklamanın 23'ünde (%50) "impacted", "unerupted", "erupt", "third molar" ya da "wisdom" kelimelerinden biri geçiyor. Perikoronal lezyon içermeyen 954 görüntüde bu oran 13/954 (%1,4).
- **Konum:** Perikoronal maskenin en çok örtüştüğü diş kutusu 46 görüntünün 24'ünde bir üçüncü büyük azı dişi (Evrensel 1, 16, 17, 32; yani FDI 18, 28, 38, 48). 10'unda ise ikinci büyük azı dişi (2, 15).
- **Anormallik kategorisi** (perikoronal nesneler): Developmental (gelişimsel) 29 · Benign Cyst Neoplasia (iyi huylu kist/tümör) 24 · Inflammation (iltihap) 7 · None 1.

**Yorum:** Tufts'taki perikoronal etiket, çoğunlukla gömülü ya da sürmemiş üçüncü büyük azı dişlerinin tacı çevresindeki lezyonları (gelişimsel ve kistik) işaretliyor. Ancak:
- (a) Tufts'ta **lezyonsuz gömülü dişler hiç etiketlenmemiş**. Bu yüzden "gömülü diş" için duyarlılık Tufts'ta ölçülemez.
- (b) Etiketlenen şey lezyondur, diş değil. "Değiyor" kuralıyla, modelin gömülü diş kutusu perikoronal maskeye değerse doğru sayılabilir. Ama bu, "gömülü diş" değil, "**lezyonlu** gömülü diş" duyarlılığı olur.

### 10.4 Öğrenci sayısı ve sesli düşünme — ✅ öğrenci sayısı netleşti
- **Makalenin ResearchGate sayfasında görünen alıntıya göre görüntüleri bir uzman ve bir öğrenci etiketlemiş.** Öğrenci sayısı **bir**. Bu, verideki yapıyla da uyumlu: görüntü başına tek uzman ve tek öğrenci kaydı var. Resmi sayfa bu sayıyı vermiyor. Kaynak: https://www.researchgate.net/publication/355050877 (tam metin okunmadı).
- Sonuç: K5-G'deki öğrenci–uzman kıyası **tek bir öğrenciye** dayanır. Bu, öğrenci grubunu temsil eden bir "tavan" değil, tek bir gözlemcinin uzmanla uyumudur; raporda sınırlılık olarak yazılmalı.
- Sesli düşünme: Öğrenci açıklamaları konuşmadan yazıya geçirilmiş gibi duruyor (tekrarlanan kelimeler, "görüntü numarası …" kalıbı). Uzman açıklamaları kısa rapor üslubunda. Açıklamalar `Description` alanında düz metin olarak kullanılabilir (§8). Projede yalnızca K1'in hata panellerinde nitel bilgi olarak kullanılıyor, bu yüzden açık bir soru oluşturmuyor.

### 10.5 Görüntü 449 — ✅ incelendi
- JSON'daki 2 uzman poligonu 80 ve 79 noktalı, düzgün kapalı şekiller. Biri x 215–280, y 175–260; öteki x 1328–1396, y 184–270 aralığında.
- Röntgen üzerine çizildiğinde iki poligon **iki tarafta simetrik olarak çene eklemi bölgesine** (eklem başı ve eklem çıkıntısı çevresi), dişlerin çok dışına düşüyor. Odontojenik olmayan kategorisiyle tutarlı.
- `Expert/mask/449.JPG` tamamen siyah. Öğrenci bu görüntüyü normal ("None") saymış, öğrenci maskesi de boş.

**Sonuç:** Hatalı olan maske dosyası, JSON poligonu değil. Yükleyici anormallik maskesini görüntü dosyasından değil **JSON poligonlarından** üretmeli; ya da en azından maske boşken poligon varsa poligonu kullanmalı. Bulgu DENTEX'te karşılığı olmayan bir kategoride olduğu için dış test sonucunu etkilemez. Göz analizinde ise kullanılabilir.

### 10.6 Drive kaynak klasörü — ❓ buradan kontrol edilemez
İncelenen zip'te README ya da lisans yok. Drive'daki asıl klasörde ek dosya ya da ikinci bir parça (`-1-002` …) olup olmadığı yalnızca Drive arayüzünden görülebilir.

### 10.7 Erişim şartları — ❓ kaynakta yok
Resmi sayfa (tdd.ece.tufts.edu) lisans, yeniden dağıtım ya da yayında görsel kullanımı hakkında bir şey yazmıyor. Geçerli olan, erişim başvurusunda kabul edilen sözleşmedir.

### 10.8 Düzey başlıkları — ✅ doğrulandı
Resmi sayfadaki beş düzey (anatomik konum, çevre özellikleri, radyoyoğunluk, çevre yapılara etkisi, anormallik kategorisi), verideki `title` + Level one…four alanlarıyla birebir örtüşüyor (§6).

### 10.9 İnsan kontrolü gerekiyor
Makalenin (Panetta ve arkadaşları, IEEE Journal of Biomedical and Health Informatics 26(4), 2022) tam metnine erişilemedi. Öğrenci sayısı ResearchGate sayfasındaki alıntıdan alındı; göz haritası için bir varsayımla ilerleniyor. **İnsan kontrolü gereken açık iki madde** var:

1. **Drive kaynak klasörü** (§10.6): Veriyi paylaşan kişi, Drive'daki asıl klasörde bu zip'e girmemiş ek dosya (lisans, README) ya da ikinci bir parça (`-1-002` …) olup olmadığına bakmalı.
2. **Erişim sözleşmesi** (§10.7): Sunumda ve raporda Tufts görseli (röntgen, maske, göz haritası) gösterilip gösterilemeyeceği, sözleşme metninden ya da veri sahiplerinden teyit edilmeli (`PROJECT_STATUS.md` §8 madde 8). Teyit gelene kadar karar D-17 geçerli: Tufts görseli yalnızca Drive'da, kısıtlı paylaşımda kalır.

İlk listedeki öteki maddelerin durumu:

| Madde | Durum |
|---|---|
| Göz haritasının üretim yöntemi | 🟨 Varsayımla ilerleniyor. Tam metne erişilemedi; özet ve şekil açıklamalarında yöntem verilmiyor. Ham gri harita **birikimli bakış yoğunluğu** olarak varsayıldı (§10.2). Analiz bu varsayımla yürür; tam metne erişilirse kontrol edilir |
| Öğrenci sayısı | ✅ Kapandı. Makalenin ResearchGate sayfasındaki alıntıya göre görüntüleri **bir uzman ve bir öğrenci** etiketlemiş (§10.4) |
| Perikoronal ↔ gömülü diş | Veri kontrolü bitti. Kalan iş bir **ekip ve danışman kararı**, insan kontrolü değil (§11.2) |
| Bozuk diş kutuları | Yöntem belirlendi: poligondan yeniden hesaplanacak, poligon da bozuksa diş atılıp sayısı raporlanacak (§11.8) |

Kaynak: The Tufts Dental Database, resmi sayfa — https://tdd.ece.tufts.edu/ (2026-12-01'de okundu).

---

## 11. Önerilen yöntemler (2026-12-01)

Bu bölümdeki her öneri Tufts verisi üzerinde ölçülerek sınandı. Ölçümler depo dışında, zip açılmadan yapıldı; betikler depoya kaydedilmedi. Her maddenin başında, maddenin kimi ilgilendirdiği ve kararın kimde olduğu yazıyor. Bunlar **öneridir**: karar, belirtilen kişinin ya da ekibin.

Ortak tanımlar:
- **Göz oranı:** `src/analysis/goz_orani.py` ile aynı tanım. Kutu içindeki göz yoğunluğu, kutunun alan payına bölünür.
- **Sağlam diş kutuları:** Yalnızca kalıcı dişler ve bozuk olmayan kutular kullanıldı (yükseklik ≥ 30, genişlik ≥ 15 piksel; bkz. §5).

### 11.1 [K6, herkes · karar: K6 ve ekip] Çürük etiketi olmadan dış test
**Sorun:** Tufts'ta çürük ve derin çürük etiketi yok (§6).

**Denenen ve işe yaramayan yol: açıklama metinlerinden etiket çıkarmak.**

| Aranan ifade | Uzman açıklaması (1000'de) | Öğrenci açıklaması (1000'de) |
|---|---|---|
| Çürük ("caries", "carious", "decay") | 6 | 9 |
| Derin çürük ("deep/extensive caries", "pulp exposure") | 2 | 7 |
| Gömülü ("impacted") | 25 | 18 |
| Sürmemiş ("unerupted") | 10 | 0 |

Normal etiketli 660 uzman görüntüsünün **hiçbirinde** çürük ya da gömülü diş geçmiyor. Yani açıklamalar yalnızca işaretlenen lezyonu anlatıyor, bütün dişleri taramıyor. Bu metinlerden diş bazında güvenilir bir etiket üretilemez.

**Öneri:**
- Dış testin **ana ölçütü periapikal lezyon duyarlılığı** olsun: 210 görüntüde 217 periapikal nesne; bunlardan 200 görüntüde lezyon en az bir diş kutusuna değiyor.
- Modelin Tufts'ta koyduğu çürük ve derin çürük tanıları **yanlış alarm sayılmasın**. Yalnızca sayıları "karşılaştırılacak etiket yok" notuyla ayrı bir satırda raporlansın.
- Raporda sınırlılık olarak şu yazılsın: "Başka hastanede çalışıyor mu?" sorusu Tufts'ta yalnızca periapikal lezyon için cevaplanabildi.
- K6'dan istenen: bu kapsam daralmasının `PROJECT_STATUS.md` §8'e açık soru olarak yazılması.

### 11.2 [K6, K3, K5 · karar: ekip ve danışman] Perikoronal lezyon ↔ gömülü diş
**Kanıt (§10.3):**
- Perikoronal görüntülerin %50'sinin açıklamasında gömülü ya da sürmemiş diş geçiyor; öteki görüntülerde bu oran %1,4.
- Lezyonların 24/46'sı bir üçüncü büyük azı dişinde.
- Ama lezyonsuz gömülü dişler etiketlenmemiş, perikoronal örnek sayısı da yalnızca 46 görüntü.

**Öneri:**
- Ana dış teste **alınmasın**.
- İstenirse "lezyonlu gömülü diş" adıyla, ana hipotezden ayrı bir **keşif analizi** olarak raporlansın.
- Danışmana sorulacak tek soru: "Perikoronal lezyon etiketini gömülü diş tespitinin kanıtı olarak kullanabilir miyiz?"

### 11.3 [K6 bilgi için, K4 uygular · karar gerekmiyor] Evrensel numaradan FDI'ye çeviri
**Öneri:** Çeviri `src/tufts/` altında, K4'ün dosyasında yapılsın. Ortak modüldeki `kadran_dis_to_fdi()` fonksiyonu çağrılsın, numara mantığı yeniden yazılmasın.
- Ortak sözleşme (S0) değişmez. Tüketiciler FDI numarasını zaten S8'deki `dis_maskeleri()` çıktısının `fdi` alanından alır.

Kural (u = Evrensel numara):

| Evrensel | Kadran | Diş | Örnek |
|---|---|---|---|
| 1–8 | 1 | 9 − u | 1 → 18, 8 → 11 |
| 9–16 | 2 | u − 8 | 9 → 21, 16 → 28 |
| 17–24 | 3 | 25 − u | 17 → 38, 24 → 31 |
| 25–32 | 4 | u − 24 | 25 → 41, 32 → 48 |

- Süt dişleri (A–T) için `fdi = None`.
- 32 değerin hepsi için birim testi yazılacak; görüntüdeki konumla uyumu §10.1'de gösterildi.

### 11.4 [K5 · karar: K5] Göz haritasındaki düşük değerler
**Ölçüm:** 200 periapikal görüntüde, lezyona değen 603 diş ve rastgele seçilen 415 sağlam diş için göz oranı iki şekilde hesaplandı: ham haritayla ve 5'in altındaki değerler sıfırlanmış haritayla.

| | Ham harita | Sıfırlanmış harita |
|---|---|---|
| Lezyona değen diş, ortanca oran | 7,84 | 7,99 |
| Sağlam diş, ortanca oran | 1,31 | 1,34 |

İki yöntemin sıra korelasyonu **0,9998**.

**Öneri:** Ham harita kullanılsın, kırpma yapılmasın. Raporda "düşük değerleri sıfırlamak sonucu değiştirmedi (sıra korelasyonu 0,9998)" cümlesi yeterli.

### 11.5 [K5 · karar: K5] Bakış noktası olmadan harita ölçütleri
**Öneri:**
- K5-E3'teki iki bakış noktası ölçütü (normalize edilmiş tarama yolu skoru ve Judd'un eğri altındaki alan ölçütü) **⏭️** olarak işaretlensin. Veride bakış noktası yok (§3). Haritadan sahte nokta üretmek yöntem olarak savunulamaz.
- Plandaki korelasyon, benzerlik ve Kullback–Leibler ayrışması sürekli yoğunluk haritaları için uygun ölçütlerdir; yeterlidir.
- Hız için haritalar ortak bir küçük boyutta karşılaştırılabilir (ör. 4'te 1: yaklaşık 404 × 210). Seçilen boyut raporda yazılmalı.

### 11.6 [K5 · karar: K5] Grup provası ve istatistik yöntemi
K5-C2'deki provanın (anormal diş ile sağlam diş karşılaştırması) Tufts maskeleriyle yapılmış bir ön denemesi:
- **Gruplar:** Her periapikal görüntüde lezyonun en çok örtüştüğü diş, ve aynı görüntüden seed 42 ile seçilen en fazla 2 sağlam diş (ortancası alındı).
- **Görüntü düzeyinde fark** (lezyonlu diş eksi sağlam diş): ortanca **7,98**, n = 200 görüntü.
  - Görüntülerin %94'ünde fark pozitif.
  - Wilcoxon işaretli sıra testi (tek yönlü) p = 3,3 × 10⁻³³.
  - Görüntüleri yeniden örnekleyen bootstrap ile (1000 tekrar, seed 42) %95 güven aralığı **[7,15; 8,77]**.
- **Yorum:** Hizalama ve göz oranı tanımı doğru çalışıyor; prova beklenen yönde ve güçlü sonuç veriyor.

**Öneri:**
- Ana test **görüntü düzeyinde** yapılsın: görüntü başına fark, Wilcoxon testi ve görüntüleri yeniden örnekleyen bootstrap güven aralığı (karar D-14).
- Dişleri bağımsız sayan Mann–Whitney testi yalnızca ek bilgi olarak verilsin; aynı röntgendeki dişler bağımsız olmadığı için p değerini yapay olarak küçültür.

### 11.7 [K5 ve K4 · karar: K4 kuralı, K5 analiz] "Değiyor" kuralının gevşekliği
**Ölçüm** (2026-12-18, tam veri: periapikal lezyonlu 210 görüntüde 217 lezyon, yükleyicinin poligondan hesapladığı kalıcı diş kutularıyla; değme testi `eslestir.degiyor`):

| Lezyon maskesinin değdiği kalıcı diş kutusu sayısı | Lezyon |
|---|---|
| 1 | 52 |
| 2 | 57 |
| 3 | 34 |
| 4 veya daha fazla | 67 |
| 0 (dişsiz bölge) | 7 |

Lezyonun diş kutularıyla örtüşen alanı içinde en çok örtüştüğü kutunun payı ortanca %63. Lezyonların %29'unda bu pay yarının altında.

_Düzeltme notu:_ İlk sürümdeki sayılar (1: 53, 2: 58, 3: 29, 4+: 60, 0: 8; pay %66, yarının altı %26) 200 görüntülük bir örnekten alınmıştı ve tablo başlığı "görüntü" diyordu; toplamları da 208 ediyordu. Tablo tam veriyle ve lezyon başına yeniden hesaplandı. Sonuç değişmedi: lezyonların çoğu (158/217) birden fazla diş kutusuna değiyor.

**Sonuç:** "Değiyor" kuralıyla, model lezyonun **komşu dişine** tanı koysa da doğru sayılabilir. Panoramikte diş kutuları birbirine bindiği için bu kaçınılmaz.

**Öneri:**
- **Duyarlılık (ana ölçüt):** Karar D-09'daki "değiyor" kuralı aynen kalsın. Duyarlılık lezyonun yakalanıp yakalanmadığını ölçer; buna herhangi bir kutu yeter.
- **İkincil ölçüt (K4):** "Lezyonun en çok örtüştüğü dişe tanı konduysa doğru" kuralıyla ikinci bir duyarlılık raporlansın.
- **Diş bazlı göz analizi (K5):** "Doğru" grubuna yalnızca lezyonun en çok örtüştüğü diş alınsın. Yoksa aynı lezyon 2–4 dişte sayılır ve gruplar şişer.
- **Sözleşme önerisi (K4 → K5):** S9 `eslesme.csv` dosyasına isteğe bağlı bir `en_cok_ortusen` (doğru/yanlış) sütunu eklenebilir. Bu bir arayüz değişikliği olduğu için K5'in ve K6'nın onayı olmadan yapılmayacak.

### 11.8 [K1, K5 · K4 uygular] Anormallik maskelerinin kaynağı
**Öneri:** S8'deki `anormallik_maskeleri()` maskeyi maske görüntüsünden değil, **JSON poligonlarından** üretsin.
- Görüntü 449'da maske dosyası boş, poligon ise geçerli (§10.5). Poligonla maskenin örtüştüğü öteki görüntülerde kesişim/birleşim oranı ortanca 1,0 (§6); yani poligona geçmekle bir şey kaybedilmiyor.
- Diş başına maske de aynı şekilde `teeth_polygon.json` dosyasından üretilecek. Nokta büyüklüğündeki 117 diş kutusu poligondan yeniden hesaplanacak; poligon da bozuksa diş atılacak ve sayısı raporlanacak.
- K1'in hata panelleri ve K5'in analizi düzeltilmiş maskeyi S8 üzerinden otomatik alır. Tufts görselleri depoya girmez, Drive'da kısıtlı paylaşımda kalır.

### 11.9 [K5 · bilgi] Öğrenci verisi
Öğrenci maskesi, gri göz haritası ve açıklaması 1000 görüntünün hepsinde var (§7). **K5-G (öğrenci–uzman tavan kıyası) yapılabilir.** Makalenin ResearchGate sayfasındaki alıntıya göre öğrenci sayısı **bir** (§10.4). Kıyas tek bir öğrencinin uzmanla uyumunu ölçer, öğrenci grubunu temsil etmez; bu durum raporda sınırlılık olarak yazılmalı.
