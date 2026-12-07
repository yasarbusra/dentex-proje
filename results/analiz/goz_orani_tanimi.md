# Diş bazında göz oranı: tanım

> Sahibi: K5 · Kod: `src/analysis/goz_orani.py` (`goz_orani(harita, kutu) -> float`) · Testler: `tests/test_analiz_goz_orani.py`
> Kaynak: proje belgesi s.8 (Aşama 2 ana ölçütü, karar D-10)

## 1. Formül

$$
\text{oran} = \frac{\sum_{(i,j)\,\in\,\text{kutu}} G_{ij}}{\;\text{kutu alanı} \,/\, \text{görüntü alanı}\;}
\qquad \text{koşul: } \sum_{i,j} G_{ij} = 1
$$

- `G`: uzmanın göz haritası; röntgenle aynı boyutta (H × W) ve toplamı 1 (S8, `goz_haritasi_yukle`). Normalizasyonu K4'ün yükleyicisi yapar; `goz_orani` yalnızca `|ΣG − 1| < 1e-6` koşulunu kontrol eder ve sağlanmazsa hata verir.
- **Pay:** Uzmanın toplam dikkatinden bu dişin kutusuna düşen pay (0–1 arası).
- **Payda:** Kutunun görüntüde kapladığı alan payı (0–1 arası).

## 2. Payda neden alan oranı?

Pay tek başına kullanılsaydı büyük dişler (azı dişleri) kendiliğinden daha yüksek değer alırdı, çünkü geniş bir kutuya rastgele bakış bile daha çok düşer. Payda bunu düzeltir:

- Uzman görüntünün her yerine **eşit** baksaydı (düzgün harita), kutuya düşen pay tam olarak kutunun alan payı kadar olurdu, oran da **1** çıkardı. Test 1 bunu doğrular.
- Böylece oran, kutu büyüklüğünden bağımsız olarak **"rastgele bakışa göre kaç kat"** anlamına gelir. Farklı boyuttaki dişler ve farklı röntgenler aynı ölçekte karşılaştırılabilir.
- Yoğunluğun bütünü kutunun içindeyse oran = görüntü alanı / kutu alanı olur ve bu, o kutu için alınabilecek en büyük değerdir (Test 2). Yoğunluğun hepsi dışarıdaysa oran = 0 olur (Test 3).

## 3. Yorum

| Oran | Anlamı |
|---|---|
| > 1 | Uzman bu dişe alanının gerektirdiğinden **fazla** bakmış |
| ≈ 1 | Rastgele (düzgün) bakıştan farksız |
| < 1 | Uzman bu dişe alanına göre **az** bakmış |
| 0 | Uzmanın bakışı bu kutuya hiç düşmemiş |

Ana kullanım (K5-F): Model bir dişe tanı koyduğunda o dişin oranını dört grupta karşılaştırırız: doğru, yanlış alarm, kaçırılan ve rastgele sağlıklı. Uzmanın gözü kendi ayırt ettiği dişte yoğunlaşıyorsa, "doğru" grubunda oranın yanlış alarm ve sağlıklı gruplardan yüksek çıkması beklenir. Ham oran, aynı formülle iki taban haritada da hesaplanır (bir-dışarıda ortalama harita ve merkez haritası, K5-B). Uzman oranının bu tabanlardan yüksek olması, yüksekliğin yalnızca "dişlerin genelde bakılan yerde durmasından" kaynaklanmadığını gösterir.

## 4. Uygulama ayrıntıları

- **Koordinat:** Kutu orijinal röntgen pikselinde, `[x1, y1, x2, y2]` biçimindedir. Tufts'ta haritalar röntgenle aynı boyutta olduğu için (1615 × 840, `docs/TUFTS_VERI_YAPISI.md` §4) ölçekleme yapılmaz.
- **Yuvarlama:** `x1, y1` aşağı (floor), `x2, y2` yukarı (ceil) yuvarlanır. Böylece kutunun kısmen değdiği her piksel kutuya dahil edilir. Payda, yuvarlanmış (kırpılmış) kutunun alanıyla hesaplanır; pay ile payda aynı piksel kümesine dayanır.
- **Görüntü sınırı:** Kutu görüntü sınırına kırpılır; taşan kutu hata vermez (Test 4).
- **Tamamen dışarıdaki kutu:** Sonuç `nan` olur. Bu satırlar analizden çıkarılır ve sayıları raporlanır.
- **Diş kutusu olmayan bulgular:** `kaynak=model` olup `dis_fdi` alanı boş olan satırlar (D-20) diş bazlı orana alınmaz; sayıları raporlanır (K5-F1).

## 5. Sınırlılıklar

- **Zaman bilgisi yok:** Harita, bakışın toplam yoğunluğudur. "Uzman önce şuraya baktı" gibi bir sıra yorumu yapılamaz.
- **Komşu dişler:** Diş kutuları birbiriyle örtüşebilir; aynı göz yoğunluğu birden fazla dişin payına girebilir. Oranlar diş başına ayrı ayrı yorumlanır, toplanmaz.
- **Bağımsızlık:** Aynı röntgendeki dişlerin oranları aynı okumadan gelir ve birbirinden bağımsız değildir (D-14). İstatistik testleri bu yüzden görüntü düzeyinde küme bootstrap ile birlikte raporlanır (K5-D3).
- **Tek uzman:** Tufts'ta her röntgen için tek bir uzman haritası vardır; uzmanlar arası değişkenlik ölçülemez.
- **Haritanın üretimi belgelenmemiş:** Tufts göz haritalarının nasıl üretildiği (çekirdek genişliği vb.) belgelenmemiştir (`docs/TUFTS_VERI_YAPISI.md` §3). Geniş bir bulanıklaştırma, kutu dışına taşan yoğunluk yüzünden küçük dişlerde oranı düşürebilir.
