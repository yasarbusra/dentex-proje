# Tufts ↔ DENTEX kategori eşlemesi (K4-C2)

> Sahibi: K4 · Tarih: 2026-12-02 · Makine tarafından okunan sürüm: `configs/kategori_esleme.yaml` (sürüm 1), okuyan ve doğrulayan: `src/tufts/esleme.py`.
> Ayrıntılı veri kanıtı: `docs/TUFTS_VERI_YAPISI.md` §6, §10.3, §11.1, §11.2.
> **Bu eşleme Tufts dış test sonuçlarına bakılarak değiştirilmez.** Sonuç görüldükten sonra yapılan değişiklik dış testin anlamını bozar.

## 1. Neden eşleme gerekiyor
Model DENTEX'in dört tanısını öğrendi: çürük, derin çürük, periapikal lezyon, gömülü diş. Tufts uzmanı ise anormallikleri **konuma göre** etiketlemiş (kök ucu çevresi, diş tacı çevresi, kökler arası, dişten kaynaklanmayan). İki etiket sistemi birebir örtüşmüyor. Bu yüzden her Tufts kategorisinin modelin hangi tanısıyla karşılaştırılacağı önceden ve gerekçesiyle sabitlenmeli.

## 2. Tufts kategorisinden DENTEX tanısına

| Tufts kategorisi | Uzman nesne / görüntü | DENTEX tanısı | Analiz | Gerekçe |
|---|---|---|---|---|
| Periapical (kök ucu çevresi) | 217 / 210 | periapikal lezyon | **ana** | Tanımlar aynı: kök ucu çevresindeki lezyon. Dış testin ana ölçütü bu kategoride hesaplanır. |
| Pericoronal (diş tacı çevresi) | 48 / 46 | gömülü diş | **keşif** | Kısmen ilişkili, eşdeğer değil. Perikoronal görüntülerin %50'sinin açıklamasında gömülü ya da sürmemiş diş geçiyor (öteki görüntülerde %1,4). Lezyonların 24/46'sı üçüncü büyük azı dişinde. Ama Tufts lezyonsuz gömülü dişleri **hiç etiketlememiş** ve örnek sayısı küçük. Bu yüzden yalnız "lezyonlu gömülü diş" keşif analizi olarak raporlanır; ana hipoteze girmez. |
| Non-Odontogenic (dişten kaynaklanmayan) | 105 / 100 | — | **dışarıda** | DENTEX'te karşılığı yok (kemik adacığı, çene eklemi bulguları vb.). |
| Inter-Radicular (kökler arası) | 4 / 4 | — | **dışarıda** | DENTEX'te ayrı tanı değil; örnek sayısı da çok küçük. |

Eşlemede olmayan bir Tufts kategorisi gelirse `dentex_tani = None` olur ve yükleyici bunu "eşlemede olmayan kategori" olarak sayar. Gerçek veride bu sayı 0.

## 3. DENTEX tanısından Tufts'a

| DENTEX tanısı | Tufts karşılığı | Durum | Dış testte ne olur |
|---|---|---|---|
| periapikal lezyon | Periapical | **ana** | Duyarlılık hesaplanır; doğru / yanlış alarm / kaçırılan grupları oluşturulur. |
| gömülü diş | Pericoronal | **keşif** | Yalnız `kesif=True` ile, ayrı dosyalarda raporlanır. |
| çürük | yok | **değerlendirilemez** | Tufts'ta çürük etiketi yok; açıklama metinlerinden de çıkarılamıyor (1000 uzman açıklamasının 6'sında geçiyor). Modelin çürük tahminleri **yanlış alarm sayılmaz**, yalnız sayıları raporlanır. |
| derin çürük | yok | **değerlendirilemez** | Çürükle aynı gerekçe. |

## 4. Kodda nasıl uygulanıyor
- **S8 varsayılan çıktısı** (`anormallik_maskeleri(kimlik)`): `dentex_tani` yalnız `ana` kategorilerde dolu. Bu, K5'in ve dış testin ana analizinde keşif bulgularının yanlışlıkla kullanılmasını önler.
- **Keşif modu** (`anormallik_maskeleri(kimlik, kesif=True)`): Pericoronal da "gömülü diş" olur ve her kayda `analiz` alanı (`ana` / `kesif` / `disarida`) eklenir.
- **Eşleştirme** (`src/tufts/eslestir.py`): Varsayılan olarak yalnız ana tanılar değerlendirilir. Değerlendirilemez tanılara sahip model bulguları S9 dosyasına girmez; özette "atlanan model bulgusu" olarak sayılır.
- **Doğrulama:** `src/tufts/esleme.py` dosyayı yüklerken iki bölümün birbiriyle tutarlı olduğunu, dört tanının da yazıldığını ve bilinmeyen tanı olmadığını denetler; aksi halde hata verir.

## 5. Sınırlılıklar (rapor bölümüne taşınacak)
1. "Başka hastanede çalışıyor mu?" sorusu Tufts'ta yalnız periapikal lezyon için cevaplanabiliyor.
2. Gömülü diş için Tufts'ta ölçülen şey "lezyonlu gömülü diş" duyarlılığıdır, gömülü diş tespiti değil.
3. Tufts uzmanı her lezyonu işaretlemiş olmayabilir; bu yüzden yanlış alarm sayısı ana ölçüt değildir (plan K4-E2).

## 6. Onay
Eşleme, birleştirme isteği açıklamasındaki "K3 için" ve "K5 için" notlarıyla K3'e (tanı tanımları) ve K5'e (göz analizi grupları) gösterildi (K4-C3).
