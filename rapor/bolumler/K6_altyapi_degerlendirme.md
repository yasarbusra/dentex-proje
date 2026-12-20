# Altyapı, uçtan uca akış ve DENTEX değerlendirmesi

> Sahibi: K6 · Rapor bölümü (K6-K1) · Sürüm: son hâl (2026-12-20); sayılar `results/dentex_test/sonuclar.csv` ile kontrol edildi.
> Bu bölümde Tufts röntgeni, maskesi ya da göz haritası içeren görsel yoktur (karar D-17).

## 1. Amaç

Bu bölüm üç şeyi anlatır: iki modelin (diş bulucu ve tanı bulucu) tek akışta nasıl çalıştırıldığını, DENTEX sonuçlarının hangi ölçütle hesaplandığını ve test setinin nasıl, kaç kez kullanıldığını. Modellerin eğitimi ve eşik seçimi ilgili bölümlerdedir (bölüm 3 ve 4). Dış test ve göz analizi bölüm 6 ve 8'dedir.

## 2. Uçtan uca akış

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

## 3. DENTEX değerlendirmesi

### 3.1 Ölçütler

DENTEX değerlendirmesi üç düzeyde yapılır (Hamamci ve ark., 2023): **kadran**, **numara** (kadran içindeki diş) ve **tanı**. Her düzey için COCO tanımıyla (Lin ve ark., 2014) AP (IoU 0,50:0,95), AP50, AP75 ve AR (görüntü başına en çok 100 tespit) hesaplanır. "Toplu" satırı üç düzeyin ortalamasıdır.

Resmi değerlendirme betiği Docker konteynerine bağlıdır. Bizim `src/eval/dentex_eval.py` aynı hesabı konteynersiz yapar. İki kodun eşdeğerliği **kod okunarak** karşılaştırıldı; resmi betik çalıştırılıp iki çıktı sayısal olarak karşılaştırılmadı. Bu yüzden skorlar aşağıda "yaklaşık" etiketiyle yorumlanır (bölüm 5.3).

### 3.2 Sınıf başına duyarlılık

AP sınıf başına değil düzey başınadır. Sınıf başına sonucu görmek için ayrıca duyarlılık hesaplandı, rapor eşiği (`conf_rapor = 0,35`) ve üstündeki bulgularla ve iki kuralla:

- **IoU ≥ 0,5:** gerçek kutuyla bire bir eşleşme.
- **Değiyor:** tahmin kutusu ile gerçek kutu en az bir ortak piksel paylaşır. Tufts'ta ana ölçüt budur (karar D-09), çünkü DENTEX kutusu dişin tamamını çevreler, Tufts maskesi yalnızca lezyonu. DENTEX'ten Tufts'a düşüşü aynı kuralla kıyaslayabilmek için DENTEX testinde de bu ölçüt hesaplandı (düşüş karşılaştırması bölüm 6'dadır).

## 4. Test protokolü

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

## 5. Sonuçlar

Bütün sonuçlar DENTEX test, 164 görüntüdür.

### 5.1 Üç düzeyde AP

**Tablo 1.** DENTEX test (164 görüntü): düzey başına AP ölçütleri.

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

### 5.2 Sınıf başına duyarlılık

**Tablo 2.** DENTEX test (164 görüntü): sınıf başına duyarlılık, `conf_rapor = 0,35` ve üstü bulgularla. Son işlemli ve son işlemsiz koşularda değerler aynıdır.

| Tanı | Gerçek kutu | IoU ≥ 0,5 | Değiyor |
|---|---|---|---|
| Çürük | 479 | 0,317 (152) | 0,551 (264) |
| Derin çürük | 0 | — | — |
| Periapikal lezyon | 53 | 0,189 (10) | 0,226 (12) |
| Gömülü diş | 168 | 0,893 (150) | 0,899 (151) |

Parantez içi yakalanan kutu sayısıdır. Kaynak: `results/dentex_test/sonuclar.csv` (`duzey` = Duyarlilik / DuyarlilikDegiyor).

Gömülü diş büyük farkla en iyi sınıftır. Periapikal lezyon, hangi kuralla bakılırsa bakılsın beşte birine yakın yakalanır; çürükte iki kural arasındaki fark büyüktür (0,317 ve 0,551): bire bir IoU ≥ 0,5 eşleşmesi ile "değiyor" kuralı arasındaki bu fark, çürük tahminlerinin çoğunun gerçek kutuyla kısmen örtüştüğünü ama yeterli IoU'ya ulaşmadığını gösterir; nedeni (kutu boyutu vb.) ayrıca incelenmedi. Derin çürük açık test etiketlerinde bulunmadığı için bu sınıf için DENTEX testinde duyarlılık hesaplanamadı.

### 5.3 Yarışma sonuçlarıyla kıyas (yaklaşık)

Yarışmanın düzenleyicilerinin makalesindeki Tablo II (Hamamci ve ark., 2023, arXiv:2305.19112v2) ile bizim skorlar yan yana verilebilir, ama **doğrudan kıyaslanamaz**:

| | Yarışma | Bizim koşu |
|---|---|---|
| Görüntü | 250 (gizli test) | 164 |
| Tanı sınıfları | dört (derin çürük dahil) | üç (derin çürük yok) |
| Etiket | düzenleyicilerin test etiketi | herkese açık LabelMe etiketi |
| Değerlendirme kodu | resmi konteyner | eşdeğeri, kod okunarak karşılaştırıldı |

**Tablo 3.** AP50: yarışma temel modeli (HierarchicalDet) ve bu çalışma (son işlemli koşu).

| Düzey | HierarchicalDet | Bu çalışma (yaklaşık) |
|---|---|---|
| Kadran | 0,651 | 0,595 |
| Numara | 0,476 | 0,328 |
| Tanı | 0,602 | 0,551 |

Kaynak: bu çalışma için `results/dentex_test/sonuclar.csv`; yarışma için `results/dentex_test/yarisma_kiyasi.md` (makale Tablo II'den aktarıldı, 2026-12-15'te makale sayfasıyla karşılaştırıldı).

Sayılar yan yana okunabilir: bu çalışmada numara düzeyi temel modelin belirgin altında, tanı düzeyi ise yakındır (AP 0,374 ve 0,376). Ancak test kümeleri, etiketler ve sınıf listeleri farklı olduğundan "yarışmada şu sıraya girerdik" biçiminde bir sonuç çıkarılmaz. Makale Tablo II'de yalnızca altı katılımcı takımı gösterir; diğer takımların skorları bilinmiyor.

## 6. Yorum

- **Numara düzeyi en düşük skoru veriyor.** Numara düzeyinde AP50 (0,328) kadran düzeyinin (0,595) belirgin altındadır. Bu fark esas olarak yanlış FDI atamasından gelmiyor: rapor eşiğinde eşleşen 336 bulgunun 15'inde numara yanlış. Düşüşün bir kısmı testte etiketi olmayan derin çürük tahminlerinden kaynaklanıyor (bunlar dışarıda bırakılınca numara AP50 0,348); ayrıca az kutulu numaraların AP'si ortalamayı etkiliyor (bölüm 4, hata türleri ve val → test düşüşünün kaynağı; `results/dentex_hata/hata_turleri_test.csv`, `numara_dusus.csv`). Bu analiz test sonucu görüldükten sonra yapıldı; hiçbir ayar değişmedi.
- **Sınıflar arasında büyük fark var.** Gömülü diş neredeyse tamamen bulunurken periapikal lezyonların yalnızca beşte biri yakalandı. Tufts'ta da periapikal lezyon duyarlılığı düşüktü (bölüm 6); iki veri setinde aynı zayıf sınıf çıkması, sorunun yalnızca veri kaymasından gelmediğini düşündürür. Bu bir nedensel iddia değildir; sınıf başına eğitim örneği sayısı ve kutu boyutuyla ilişkisi ayrıca incelenmedi.
- **Son işlem testte de yarar sağlamadı.** Eklenmesi gerekçeli bir tasarım kararıydı (D-05) ve sonuç iki ayrı sette aynı yönde çıktı.

## 7. Altyapı özeti

| Bileşen | Ne işe yarıyor | Nerede |
|---|---|---|
| Ortak modül | FDI ↔ sınıf dönüşümü, sabitler, Drive yolları, deney kaydı | `src/common/` |
| Uçtan uca akış | Diş bulucu → son işlem → tanı bulucu → birleştirme → dental rapor | `src/pipeline.py` |
| DENTEX değerlendirme | Kadran, numara, tanı AP ve sınıf başına duyarlılık | `src/eval/` |
| Deney kaydı | Kişi başına ayrı CSV, tek dosyada birleştirilmiş | `results/deneyler/`, `results/deneyler.csv` |
| Tekrarlanabilirlik | Sabit sürümler, `seed = 42`, `fliplr = 0` | `requirements.txt`, `README.md` |

Eğitim ve çıkarım Google Colab'da yapıldı. Veri ve ağırlıklar depoda değil Drive'dadır; ağırlıkların MD5'i `results/dis_bulucu/final_agirlik.md` ve `results/tani_bulucu/final_agirlik.md` dosyalarındadır.

### Sınırlılıklar

- **Derin çürük etiketi yok.** Açık test etiketlerinde bu sınıf yok; tanı düzeyinde puanlanmadı, kadran ve numara düzeyinde bu sınıfın tahminleri çoğunlukla yanlış alarm sayıldı. Tanı düzeyi yarışmayla doğrudan kıyaslanamaz.
- **Test seti 164 görüntü.** 86 görüntü eğitimle çakıştığı için çıkarıldı. Nadir sınıflarda (periapikal lezyon: 53 kutu) bir kutunun sonucu değiştirmesi mümkündür; güven aralığı hesaplanmadı.
- **Etiket farkı.** Açık test etiketleri yarışmanınkiyle aynı olmayabilir; kıyas yaklaşık etiketlidir.
- **Değerlendirme kodu doğrudan sınanmadı.** Resmi konteyner çalıştırılıp sayısal karşılaştırma yapılmadı; eşdeğerlik kodun okunmasına dayanır.
- **"Küretaj" gibi sınıflar yanlış alarm sayıldı.** Bu sınıflardaki doğru olabilecek tahminler skoru düşürmüş olabilir.
- **Tek koşu.** Test seti bir kez kullanıldığı için farklı rastgele tohumlarla değişkenlik ölçülmedi.
- **Klinik iddia yoktur.** Sonuçlar bir araştırma prototipinin DENTEX test setindeki ölçümleridir; model hekimin yerine geçmez.

## Bu bölümde kullanılan ve ana kaynak listesinde olan kaynaklar

Hamamci ve ark. (2023) ve Lin ve ark. (2014) ana raporun Kaynaklar listesinde bulunur; bu bölüm için ek künye yoktur.
