# Uzman göz analizi ve istatistik

> Sahibi: K5 · Rapor bölümü (K5-H1) · Sürüm: 2026-12-20. Yöntem, önceden kayıtlı kararlar, sonuçlar (§4.1–4.8; K5-F1–F5, K5-C2, K5-G1) ve sınırlılıklar yazıldı. §5 Tartışma yazıldı. D-25 keşif analizi (test planı §7) yapılmadı (isteğe bağlıydı, K6 kararıyla bırakıldı).
> Bu bölümde Tufts röntgeni, maskesi ya da göz haritası içeren görsel yoktur (karar D-17). Tablolar ve Şekil X yalnızca sayı içerir.

## 1. Amaç

Üçüncü araştırma sorusu: **model doğru sebeple mi biliyor?** Bu bölümde "model", DENTEX'te eğitilen diş bulucu, tanı bulucu ve birleştirme adımından oluşan akıştır. Model bir dişe tanı koyduğunda radyoloğun dikkatinin ne kadarının o dişe düştüğünü sayısal olarak ölçüyoruz. İki hipotezi sınıyoruz:

- **H3:** Uzman, modelin **doğru** tanı koyduğu dişlere, **yanlış alarm** verdiği dişlerden farklı ölçüde bakar (beklenen yön: doğru grupta daha fazla).
- **H4:** Modelin dikkat haritası uzmanın göz haritasına, uzmanın genel bakış alışkanlığından (bir-dışarıda ortalama harita) daha çok benzer.

Göz haritasının bir zaman boyutu yoktur ve dikkat haritası göz haritasıyla aynı şey değildir. Bu yüzden sonuçlar "model ile uzman aynı bölgelere ağırlık veriyor mu?" sorusunun cevabıdır. Klinik bir iddia değildir.

## 2. Veri

Bütün analizler Tufts Dental Database'de (Panetta ve ark., 2022) yapıldı: 1000 panoramik röntgen, hepsi 1615 × 840 piksel. Model Tufts'ta yeniden eğitilmedi; eşikler DENTEX doğrulama setinde donduruldu (K4 bölümü). Kullanılan girdiler, göz analizi veri kaynakları tablosundadır.

**Tablo X.** Göz analizinin veri kaynakları ve arayüz sözleşmeleri (Tufts, 1000 görüntü).

| Kaynak | İçerik | Sözleşme |
|---|---|---|
| Tufts uzman göz haritaları | Her röntgen için uzmanın gri tonlu göz haritası. Bakış noktası listesi ve zaman bilgisi **yok**. Haritalar röntgenle aynı boyutta (1615 × 840) | S8, `docs/TUFTS_VERI_YAPISI.md` §3, §4 |
| Göz haritası yükleyicisi (K4) | Haritayı röntgen boyutunda ve toplamı 1 olacak biçimde verir; K5 bunu yeniden yapmaz, yalnızca toplamı denetler | S8 `goz_haritasi_yukle` |
| Tufts eşleşme tablosu (K4) | Her satır bir diş ya da bulgu: grup (`dogru`, `yanlis_alarm`, `kacirilan`, `saglikli_rastgele`), FDI numarası, kutu, kaynak | S9 `results/tufts/eslesme.csv` |
| Model dikkat haritaları (K2, K1'in fonksiyonuyla) | EigenCAM (Muhammad ve Yeasin, 2020), tanı bulucunun `model.15` katmanı; orijinal röntgen boyutunda, toplamı 1. Katman DENTEX doğrulama setinde seçildi ve sonuca bakılarak değiştirilmez | S10, `results/dikkat/katman_secimi.md` |

Kaynak: `docs/ARAYUZLER.md` (S8, S9, S10), `docs/TUFTS_VERI_YAPISI.md`.

Tufts'ta çürük ve derin çürük etiketi bulunmadığından dış testin kapsamı ekip kararına bağlıdır (`PROJECT_STATUS.md` §8 madde 10). S9'daki `dogru`, `yanlis_alarm` ve `kacirilan` satırlarının hepsi periapikal lezyondur (§4.1; Sınırlılıklar).

## 3. Yöntem

### 3.1 Diş bazında göz oranı

Ana ölçüt (karar D-10) diş bazında göz oranıdır:

$$
\text{oran} = \frac{\sum_{(i,j)\,\in\,\text{kutu}} G_{ij}}{\text{kutu alanı} \,/\, \text{görüntü alanı}}, \qquad \sum_{i,j} G_{ij} = 1
$$

Burada G uzmanın göz haritasıdır. Uzman görüntünün her yerine eşit baksaydı oran tam 1 olurdu. Oran bu nedenle kutu büyüklüğünden bağımsız olarak "rastgele bakışa göre kaç kat" anlamına gelir: 1'den büyükse uzman bu dişe alanının gerektirdiğinden fazla bakmıştır.

- Kutu orijinal röntgen pikselindedir (`[x1, y1, x2, y2]`). `x1, y1` aşağı, `x2, y2` yukarı yuvarlanır; böylece kutunun değdiği her piksel dahil olur. Kutu görüntü sınırına kırpılır.
- Ayrıntılı tanım ve gerekçe: `results/analiz/goz_orani_tanimi.md`. Kod: `src/analysis/goz_orani.py`.

### 3.2 Dört grup

Her satırın grubu K4'ün eşleşme kuralından gelir (S9; "değiyor" kuralı, karar D-09). Kuralın ayrıntısı K4 bölümündedir; dört grubun tanımları göz analizi grup tablosunda özetlenmiştir.

**Tablo X.** Göz analizinde kullanılan dört grup ve göz oranının hesaplandığı kutu.

| Grup | Anlamı | Kutu |
|---|---|---|
| `dogru` | Modelin tanısı Tufts maskesine değiyor | Diş kutusu |
| `yanlis_alarm` | Modelin tanısı hiçbir maskeye değmiyor | Diş kutusu |
| `kacirilan` | Maske var, model tanı koymamış | Diş kutusu varsa o, yoksa maskenin sınırlayıcı kutusu |
| `saglikli_rastgele` | Bulgusu olmayan dişlerden görüntü başına en çok 2 diş (seed = 42) | Diş kutusu |

Kaynak: `docs/ARAYUZLER.md` S9, `rapor/bolumler/K4_tufts.md` §5.

Grup tanımları ve dışlamalar sonuçlar görülmeden kaydedildi (§3.6, V6 ve V7). Bir periapikal lezyon çoğu zaman 2–3 dişe değdiği için `dogru` grubuna lezyon başına yalnızca **en çok örtüştüğü diş** girer. Her grupta aynı röntgende aynı kutuya düşen satırlar bir kez sayılır (test planı §6.1). Dışlanan satırlar silinmez, nedeniyle işaretlenir ve grup başına sayılır. Kod: `src/analysis/gruplar.py`, `src/analysis/s9_analiz.py`.

### 3.3 Taban haritalar

Uzman oranının yüksek çıkması yalnızca "dişler genelde bakılan yerde duruyor" anlamına da gelebilir. Bunu ayırmak için aynı oran iki taban haritada da hesaplanır:

- **Bir-dışarıda ortalama harita:** O röntgen hariç bütün uzman göz haritalarının ortalaması (toplamı 1). Uzmanın röntgenden bağımsız genel bakış alışkanlığını temsil eder. H4'ün ana taban çizgisidir.
- **Merkez haritası:** Görüntü merkezinde Gauss (standart sapma = genişlik ve yüksekliğin 0,25'i), toplamı 1. En basit kıyas noktasıdır; betimsel olarak raporlanır.

Kod: `src/analysis/taban.py`, `src/analysis/gruplar.py` (`birdisarida_getirici`).

### 3.4 Harita benzerlik ölçütleri

Bylinskii ve ark. (2019) tanımları kullanılır. G uzman göz haritası, M model dikkat haritası ya da taban haritadır. İki harita aynı boyuttadır ve SIM ile KL'de ikisi de toplamı 1'e normalize edilir.

**Tablo X.** Harita benzerlik ölçütlerinin tanımı ve yorumu.

| Ölçüt | Tanım | Aralık ve yorum |
|---|---|---|
| CC | Pearson korelasyonu, ρ(G, M) | [−1, 1]; yüksek = daha benzer |
| SIM | Σ min(G, M) | [0, 1]; yüksek = daha benzer |
| KL | Σ G · log(ε + G / (ε + M)), ε = 2,2 × 10⁻¹⁶ | ≥ 0; **düşük** = daha benzer; simetrik değildir (sıra: uzman, model) |

Kaynak: Bylinskii ve ark. (2019); ε için `results/analiz/test_plani.md` §6.

Tufts'ta bakış noktası olmadığı için nokta tabanlı ölçütler (NSS, AUC-Judd) hesaplanmaz (V1). Kod: `src/analysis/benzerlik.py`.

### 3.5 İstatistik

İki bağımsız grubun karşılaştırmasında Mann–Whitney U testi (Mann ve Whitney, 1947), eşleşmiş karşılaştırmalarda ve tek örneklemde Wilcoxon işaretli sıra testi (Wilcoxon, 1945) kullanıldı. Çoklu test düzeltmesi Holm (1979) yöntemidir. Güven aralıkları yüzdelik bootstrap ile (Efron ve Tibshirani, 1993), dişler değil röntgenler yeniden örneklenerek hesaplandı. Etki büyüklüğü rank-biserial korelasyondur (Kerby, 2014). Kararlar istatistik kararları tablosundadır.

**Tablo X.** Önceden kayıtlı istatistik kararları.

| Konu | Karar |
|---|---|
| Anlamlılık düzeyi | α = 0,05; bütün doğrulayıcı testler çift yönlü, etkinin yönü ayrıca raporlanır |
| Çoklu test | Doğrulayıcı aile 5 testtir (doğrulayıcı aile tablosu); Holm düzeltmesi uygulanır; her test için ham ve düzeltilmiş p verilir |
| Bağımsızlık (D-14) | Aynı röntgendeki dişler aynı okumadan gelir ve bağımsız değildir. Diş düzeyindeki her sonucun yanında **görüntü düzeyinde küme bootstrap** güven aralığı verilir: dişler değil röntgenler yerine koyarak yeniden örneklenir |
| Bootstrap | 1000 tekrar, seed = 42, yüzdelik %95 güven aralığı |
| Etki büyüklüğü | Mann–Whitney: rank-biserial r = 2U / (n₁n₂) − 1 · Wilcoxon: medyan fark ve eşleşmiş rank-biserial r |

Kaynak: `results/analiz/test_plani.md` (7 Aralık, `5c6765f`).

**Tablo X.** Doğrulayıcı aile: önceden kayıtlı beş test.

| Kimlik | Sıfır hipotezi | Birim | Test |
|---|---|---|---|
| H3 | Uzman göz oranı `dogru` ve `yanlis_alarm` gruplarında aynı dağılımdan gelir | Diş | Mann–Whitney U + grup medyan farkı için küme bootstrap %95 GA |
| H4-CC | Model↔uzman CC'si, ortalama harita↔uzman CC'sine eşittir | Görüntü | Eşleşmiş Wilcoxon işaretli sıra |
| H4-SIM | Aynısı, SIM ile | Görüntü | Eşleşmiş Wilcoxon |
| H4-KL | Aynısı, KL ile | Görüntü | Eşleşmiş Wilcoxon |
| H4-dis | Modelin tanı koyduğu dişlerde uzman oranı, ortalama haritanın aynı kutudaki oranına eşittir | Görüntü | Görüntü başına medyan(oran_uzman − oran_ortalama) üzerinde tek örneklem Wilcoxon + diş düzeyi küme bootstrap %95 GA |

Kaynak: `results/analiz/test_plani.md` §3.

H3'te Mann–Whitney ile küme bootstrap güven aralığı çelişirse (p < 0,05 ama aralık 0'ı içeriyor, ya da tersi) bu açıkça yazılır ve yorum güven aralığına dayanır. Model dikkat haritaları gelmezse (S10 gecikmesi) H4-CC/SIM/KL "yapılamadı (ikincil)" olarak raporlanır ve aileden çıkar; ana ölçüt (H3, H4-dis) etkilenmez (D-10).

Kod: `src/analysis/istatistik.py` (`mann_whitney`, `wilcoxon_eslesmis`, `holm`, `kume_bootstrap`).

### 3.6 Önceden kayıtlı plan

Test planı (`results/analiz/test_plani.md`) model çıktıları ve dikkat haritaları üretilmeden, 7 Aralık'ta commit'lendi (`5c6765f`). Veri kararları, önceden kayıtlı veri kararları tablosundadır.

**Tablo X.** Önceden kayıtlı veri kararları (V1–V7).

| # | Konu | Karar |
|---|---|---|
| V1 | Bakış noktası yok | NSS ve AUC-Judd hesaplanmaz; yalnızca CC, SIM, KL |
| V2 | Öğrenci göz verisi tek kişiye ait | Öğrenci↔uzman kıyası keşif analizi; "tek gözlemci" olarak raporlanır |
| V3 | Boş göz haritası | Görüntü o analizden dışlanır, sayısı raporlanır; yerine harita konmaz |
| V4 | Bakışın maskeye hiç düşmediği görüntü | Görüntü numarasına göre dışlama yapılmaz; yalnızca genel kurallar uygulanır |
| V5 | Düşük harita değerleri | Ham harita kullanılır, eşikleme yok (K4'ün ölçümüne göre 5'in altını sıfırlamak sonucu değiştirmiyor: sıra korelasyonu 0,9998) |
| V6 | Bir periapikal lezyon birden çok dişe değiyor | `dogru` grubuna lezyon başına yalnızca en çok örtüşen diş girer |
| V7 | Genel dışlamalar | (a) Diş kutusu olmayan model bulgusu (D-20), (b) görüntü dışında kalan kutu, (c) hiçbir dişe değmeyen periapikal lezyon diş bazlı analize girmez; her birinin sayısı grup başına raporlanır |

Kaynak: `results/analiz/test_plani.md` §2.

**Veri görülmeden yapılan değişiklik (test planı §6, 12 Aralık):** KL'deki ε, ilk kayıttaki 10⁻⁷ değerinden makine epsilonuna (2,2 × 10⁻¹⁶; Bylinskii ve ark.'nın özgün kodundaki değer) çekildi. Tufts haritası 1615 × 840 piksel ve toplamı 1 olduğu için ortalama piksel değeri ≈ 7,4 × 10⁻⁷'dir. ε = 10⁻⁷ bununla aynı büyüklükte olduğundan, sentetik haritalarla yapılan ölçümde bir haritanın kendisiyle KL'si sıfır yerine −0,10 ile −0,13 arasında çıktı. KL değerleri de haritanın ne kadar odaklı olduğuna bağlı olarak sıkıştı. Bu, H4-KL'de model ile ortalama haritayı farklı etkileyebilirdi. Değişiklik S9 ve S10 üretilmeden yapıldı; plan sapması değildir. Kaynak: `results/analiz/test_plani.md` §6.

**Plan sapmaları:** Plandan sapma olmadı. S9 sürüm 2'de `en_cok_ortusen` sütunu geldi (K4, 13 Aralık; D-22); H3 ve H4-dis ana tanımla (V6) koşuldu. Kaynak: `results/analiz/testler.csv` (`plan_sapmasi` sütunu bütün satırlarda boş).

**Sonuç görülmeden yazılan uygulama ayrıntısı (test planı §6.1, 13 Aralık):** Her grupta aynı röntgende aynı kutuya düşen satırlar bir kez sayıldı; en yüksek güvenli satır kaldı. Gerekçe V6'nınkiyle aynı: aynı dişin bir gruba birden çok kez girmesi grubu şişirir. Bu kural doğru grubundan 2, yanlış alarmdan 1 satır çıkardı (§4.1). Kural S9 sürüm 2 görüldükten sonra, ama hiçbir göz oranı hesaplanmadan yazıldı.

**Sonuç görüldükten sonra eklenen keşif analizi (test planı §7, D-25):** H4 sonucu görüldükten sonra K6'nın kararıyla bir kenar maskesi ve yumuşatma analizi plana eklendi ve ayarları sabitlendi. Analiz yapılmadı (isteğe bağlıydı, K6 kararıyla bırakıldı). Önceden kayıtlı değildi; yokluğu H4'ün sonucunu değiştirmez.

### 3.7 Yazılım ve doğrulama

Bütün analiz kodu `src/analysis/` altındadır ve sentetik verilerle birim testlerinden geçer (`tests/test_analiz_goz_orani.py`, `test_analiz_istatistik.py`, `test_analiz_gruplar.py`, `test_analiz_benzerlik.py`, `test_analiz_harita_benzerlik.py`, `test_analiz_s9_analiz.py`). Colab çıktılarındaki bütün grup özetleri ve test değerleri, diş bazındaki tablodan yerelde yeniden hesaplanarak doğrulandı. Bütün rastgelelik seed = 42'ye bağlıdır; aynı girdiyle iki koşu birebir aynı sonucu verir.

## 4. Sonuçlar

> Her sayı `results/analiz/` altındaki bir CSV satırından gelir (S12 ve yan dosyaları); §4.7'nin kaynağı Drive'daki CSV'dir. H4 benzerlik tablolarında ve H3 ile H4-dis tablolarında "p (ham)" düzeltilmemiş p'dir; Holm düzeltmesi bütün doğrulayıcı aileye (H3, H4-CC/SIM/KL, H4-dis) §4.6'da uygulanır. Colab koşusu: `notebooks/05_analiz.ipynb` hücre 1, 2, 7, 8 (2026-12-14); CSV'lerdeki bütün değerler diş bazındaki tablodan (`goz_orani_dis.csv`) yerelde yeniden hesaplandı ve birebir tuttu.

### 4.1 Analize giren ve dışlanan satırlar

S9 sürüm 2'de (`results/tufts/eslesme.csv`, `en_cok_ortusen` sütunuyla) Tufts'un 970 röntgeninden 2228 satır vardır. Bütün `dogru`, `yanlis_alarm` ve `kacirilan` satırları periapikal lezyondur. Dışlamalar önceden kayıtlı kurallarla (V6, V7) ve sonuç görülmeden yazılan uygulama ayrıntısıyla (test planı §6.1) yapıldı; satırlar silinmedi, nedeniyle işaretlendi.

**Tablo X.** Gruplara göre analize giren ve dışlanan satırlar (Tufts, S9: 970 görüntü, 2228 satır; analize giren: 968 görüntü, 2189 satır).

| Grup | S9 satırı | Dışlanan | Neden | Analize giren | Röntgen |
|---|---|---|---|---|---|
| Doğru | 56 | 26 | 24 en çok örtüşen diş değil (V6); 2 aynı kutu tekrarı (test planı §6.1) | 30 | 30 |
| Yanlış alarm | 67 | 3 | 2 diş kutusu yok (D-20, V7a); 1 aynı kutu tekrarı (test planı §6.1) | 64 | 60 |
| Kaçırılan | 171 | 10 | 10 periapikal lezyon hiçbir dişe değmiyor (V7c) | 161 | 157 |
| Rastgele sağlıklı | 1934 | 0 | — | 1934 | 968 |
| **Toplam** | **2228** | **39** | | **2189** | **968** |

Kaynak: `results/analiz/goz_orani_dislanma.csv` (dışlanma nedeni ve sayısı), `results/analiz/goz_orani_dis.csv` (`dahil`, `dislanma_nedeni`; satır ve röntgen sayıları).

- Görüntü dışında kalan kutu (V7b) çıkmadı. Uzman göz haritası boş olan görüntü yok (V3 uygulanmadı; 1000 haritanın hepsi K5-B3'te doğrulandı).
- `dogru` grubundaki 30 satır, katı ölçütte yakalanan 30 periapikal lezyonla aynı sayıdadır (30 / 217). Kaynak: `results/tufts/duyarlilik_kati.csv`.
- Aynı kutu tekrarlarından ikisi görüntü 784'tedir: modelin üç bulgusu aynı 36 numaralı dişte. Görüntü 449 (V4) için numaraya göre dışlama yapılmadı. Bu görüntüdeki lezyonlar periapikal olmadığı için S9'da lezyon satırı yok; görüntü yalnızca 2 rastgele sağlıklı dişle analize girer. Kaynak: `results/analiz/goz_orani_dis.csv`.

### 4.2 Dört grupta göz oranı

Uzman göz haritasıyla diş bazında göz oranı (1 = rastgele bakış). %95 GA medyan içindir: görüntü düzeyinde küme bootstrap, 1000 tekrar, seed = 42. Ortalama, sağa çarpık dağılım yüzünden medyandan büyüktür ve GA'nın dışında kalabilir.

**Tablo X.** Dört grupta uzman göz haritasıyla göz oranı (Tufts, 968 görüntü, 2189 diş).

| Grup | n (diş) | Medyan | Ortalama | Medyan için %95 GA |
|---|---|---|---|---|
| Doğru | 30 | 6,94 | 8,47 | [6,01; 8,22] |
| Yanlış alarm | 64 | 2,06 | 2,74 | [1,14; 3,55] |
| Kaçırılan | 161 | 10,10 | 11,22 | [9,03; 11,11] |
| Rastgele sağlıklı | 1934 | 1,14 | 1,75 | [1,08; 1,22] |

Kaynak: `results/analiz/goz_orani_gruplar.csv` (`harita = uzman` satırları), `results/analiz/goz_orani_gruplar_kunye.csv` (`dogru` tanımı: `en_cok_ortusen (V6)`; 1000 tekrar, seed 42).

**Tablo X.** Aynı kutularda taban haritaların göz oranı, medyan [%95 GA] (Tufts, 968 görüntü, 2189 diş).

| Grup | Bir-dışarıda ortalama harita | Merkez haritası |
|---|---|---|
| Doğru | 1,64 [1,51; 1,73] | 1,66 [1,59; 1,79] |
| Yanlış alarm | 1,56 [1,49; 1,63] | 1,88 [1,77; 2,00] |
| Kaçırılan | 1,81 [1,75; 1,86] | 1,93 [1,87; 1,99] |
| Rastgele sağlıklı | 1,65 [1,64; 1,67] | 2,14 [2,11; 2,16] |

Kaynak: `results/analiz/goz_orani_gruplar.csv` (`harita = ortalama` ve `harita = merkez` satırları).

![Şekil X](results/analiz/goz_orani_gruplar.png)

**Şekil X.** Dört grupta göz oranının dağılımı; uzman, bir-dışarıda ortalama ve merkez haritaları (Tufts, 968 görüntü, 2189 diş; kutu grafiği, yalnızca sayılar, D-17). Kaynak: `results/analiz/goz_orani_dis.csv`; görsel `results/analiz/goz_orani_gruplar.png`.

- Uzman oranı lezyonlu gruplarda (kaçırılan 10,10; doğru 6,94) yüksek, yanlış alarmda (2,06) ve rastgele sağlıklı dişlerde (1,14) düşük.
- Taban haritalarda dört grubun medyanı 1,56 ile 2,14 arasında ve birbirine yakın. Gruplar arasındaki uzman farkı, dişlerin görüntüdeki konumundan ya da uzmanın genel bakış alışkanlığından kaynaklanmıyor.
- Uzmanın en çok baktığı grup, modelin **kaçırdığı** periapikal lezyonlardır. Bu betimseldir; kaçırılan ile doğru arasında test yapılmadı (önceden kayıtlı değil).

### 4.3 H3: doğru ve yanlış alarm

**Sonuç (önceden kayıtlı H3, çift yönlü):** Uzman, modelin **doğru** tanı koyduğu dişlere **yanlış alarm** verdiği dişlerden belirgin biçimde daha fazla bakıyor. Beklenen yön tuttu.

**Tablo X.** H3: doğru ve yanlış alarm dişlerinde uzman göz oranı (Tufts, 87 görüntü, 94 diş).

| | Değer |
|---|---|
| Birim | Diş: doğru n₁ = 30, yanlış alarm n₂ = 64 (87 röntgen) |
| Medyan göz oranı | doğru 6,94 · yanlış alarm 2,06 |
| Mann–Whitney U | U = 1727; p (ham) = 5,1 × 10⁻¹⁰; p (Holm) = 1,0 × 10⁻⁹ |
| Etki büyüklüğü | rank-biserial r = +0,80. Rastgele seçilen bir doğru dişin oranı, rastgele bir yanlış alarm dişininkinden %89,9 olasılıkla büyük (U / (n₁n₂) = 1727 / 1920 = 0,899) |
| Medyan farkı ve küme bootstrap %95 GA | 4,87 [3,07; 6,78] (görüntü düzeyinde, 1000 tekrar, geçersiz tekrar 0) |
| Çelişki | Yok: Holm p < 0,05 ve GA 0'ı içermiyor |

Kaynak: `results/analiz/testler.csv` (H3 satırı: U, p, r, n₁, n₂), `results/analiz/testler_ayrinti.csv` (H3 satırı: medyan fark, GA, görüntü ve diş sayısı, çelişki), `results/analiz/goz_orani_gruplar.csv` (medyanlar).

**Yorum:** Mann–Whitney dişleri bağımsız sayar. Görüntü düzeyindeki küme bootstrap da aynı yönü verdiği için sonuç bu varsayıma bağlı değil. Dikkat edilecek iki nokta:
- **`dogru` dişlerde tanım gereği periapikal lezyon var, yanlış alarm dişlerinde yok.** Uzmanın lezyonlu dişe daha çok baktığı model olmadan da görülüyor (§4.7; kaçırılan lezyonlarda oran daha da yüksek, §4.2). Bu yüzden H3, uzmanın dikkatinin modelin doğru bulgularında yoğunlaştığını gösterir. Modelin bu bulgulara uzmanla aynı gerekçeyle ulaştığını tek başına göstermez.
- Doğru grubu küçüktür (30 diş, 30 röntgen) ve tek uzmana dayanır.

### 4.4 H4: harita benzerliği

**Veri:** Tufts'taki 1000 röntgenin hepsi. S10 arşivinde 1000 model dikkat haritası vardı (EigenCAM, `model.15`); hepsi S10 denetiminden geçti ve dışlanan görüntü olmadı (`PROJECT_STATUS.md` §4 S10). Her röntgen için uzman göz haritasının model dikkat haritasına, bir-dışarıda ortalama haritaya ve merkez haritasına benzerliği CC, SIM ve KL ile hesaplandı.

**Sonuç (önceden kayıtlı H4, çift yönlü):** Model dikkat haritası uzman göz haritasına, bir-dışarıda ortalama haritadan da merkez haritasından da **daha az** benziyor. Bu, H4'ün beklediği yönün tersidir. Üç ölçüt aynı yönü gösteriyor ve fark neredeyse her röntgende tekrarlanıyor.

**Tablo X.** Uzman göz haritasına benzerlik: model dikkat haritası ve taban haritalar (Tufts, 1000 görüntü).

| Ölçüt (daha iyi) | Model↔uzman, medyan | Ortalama↔uzman, medyan | Merkez↔uzman, medyan | Modelin ortalamadan iyi olduğu röntgen |
|---|---|---|---|---|
| CC (yüksek) | −0,030 | 0,462 | 0,311 | 12 / 1000 |
| SIM (yüksek) | 0,252 | 0,508 | 0,445 | 2 / 1000 |
| KL (düşük) | 7,11 | 0,80 | 1,00 | 0 / 1000 |

Kaynak: `results/analiz/harita_benzerlik.csv` (röntgen × ölçüt satırları; medyanlar ve röntgen sayıları bu dosyadan).

Eşleşmiş Wilcoxon işaretli sıra testi, çift yönlü, n = 1000 röntgen, **ham p**. Medyan fark = medyan(model − karşılaştırma). r eşleşmiş rank-biserial; pozitifse modelin değeri büyüktür. KL'de büyük değer daha az benzer demektir.

**Tablo X.** H4 benzerlik testleri: model dikkat haritası ile taban haritaların karşılaştırması (Tufts, 1000 görüntü).

| Hipotez | Aile | Karşılaştırma | W | p (ham) | Medyan fark | r |
|---|---|---|---|---|---|---|
| H4-CC | doğrulayıcı | model − ortalama harita | 231 | 6,7 × 10⁻¹⁶⁵ | −0,488 | −0,999 |
| H4-SIM | doğrulayıcı | model − ortalama harita | 14 | 3,5 × 10⁻¹⁶⁵ | −0,244 | −1,000 |
| H4-KL | doğrulayıcı | model − ortalama harita | 0 | 3,3 × 10⁻¹⁶⁵ | +6,21 | +1,000 |
| H4-CC-merkez | keşif | model − merkez haritası | 2731 | 1,2 × 10⁻¹⁶¹ | −0,341 | −0,989 |
| H4-SIM-merkez | keşif | model − merkez haritası | 99 | 4,5 × 10⁻¹⁶⁵ | −0,185 | −1,000 |
| H4-KL-merkez | keşif | model − merkez haritası | 0 | 3,3 × 10⁻¹⁶⁵ | +6,03 | +1,000 |

Kaynak: `results/analiz/h4_benzerlik_testleri.csv`; kod `src/analysis/harita_benzerlik.py`, Colab `notebooks/05_analiz.ipynb` hücre 5 (2026-12-13).

p değerleri normal yaklaşımla hesaplanır. Bu büyüklükteki değerler yalnızca "son derece küçük" diye okunmalıdır; yorum etki büyüklüğüne ve yöne dayanır. Holm düzeltmesi §4.6'da bütün aileye uygulandı; sonucu değiştirmedi (Holm p ≤ 2,0 × 10⁻¹⁶⁴; kaynak: `results/analiz/testler.csv`).

**Gözle kontrol (nitel, K5, Colab, seed 42 ile seçilen 5 röntgen; görseller Drive'da, D-17):**
- **Hizalama doğru:** Model dikkat haritası anatomiyle hizalı; diş ve çene hatlarını izliyor. Düşük benzerlik bir koordinat ya da boyut hatasından kaynaklanmıyor. Bütün haritalar S10 denetiminden de geçti (boyut = röntgen boyutu, toplam 1).
- **Haritaların biçimi farklı:** EigenCAM haritası görüntüye yayılmış bir kenar ve doku haritası. Uzman göz haritası ise birkaç yumuşak lekeden oluşuyor. CC ve SIM piksel bazında örtüşmeyi ölçtüğü için bu biçim farkı benzerliği düşürebilir; ne kadar düşürdüğü ölçülmedi.
- **Kenar şeridi:** Model dikkat haritalarında görüntü kenarları boyunca parlak bir şerit var. Bu, K2'nin S10 teslim notundaki kenar etkisiyle uyumlu: 5 örneğin 3'ünde haritanın en yüksek değeri kenarda (`PROJECT_STATUS.md` §4 S10; `rapor/bolumler/K2_dis_bulucu.md`). Uzman göz haritasında karşılığı olmayan bu kütle benzerliği düşürebilir; etkisi ölçülmedi.

**Yorum:** Denetimler bir uygulama hatasına işaret etmiyor. Düşük benzerliğin nedeni sınanmadı; olası açıklama kullanılan yöntemdir. EigenCAM, seçilen katmandaki etkinliğin ilk temel bileşenini gösterir (Muhammad ve Yeasin, 2020); **sınıfa ve tanıya özgü değildir**. Yani modelin belirli bir tanı için "neye dayandığını" değil, katmanın genel olarak neye tepki verdiğini özetler. Bu nedenle H4'ün sonucu "model, tanı koyarken uzmanın baktığı yerlere bakmıyor" diye okunmamalıdır. Doğru okuma şudur: "EigenCAM'in gösterdiği genel etkinlik deseni, uzmanın bakış dağılımına taban haritalardan daha az benziyor." Göz analizinin ana ölçütü olan diş bazında göz oranı (H3, H4-dis; D-10) bu haritaya dayanmaz; sonuçları §4.3 ve §4.5'tedir.

**Yapılmayan keşif analizi (D-25):** Kenar şeridini maskeleme ve model dikkat haritasını yumuşatma analizi önceden kayıtlı planda yoktur. K6, sonuçlar görüldükten sonra yalnızca keşif olarak yapılmasına karar verdi (D-25). Ayarlar analizden önce test planı §7'ye yazıldı: kenarlardan %5 maske, model dikkat haritasına σ = genişliğin %2'si Gauss. Analiz yapılmadı (isteğe bağlıydı, K6 kararıyla bırakıldı). Kenar şeridinin ve biçim farkının düşük benzerliğe katkısı bu yüzden bilinmiyor.

### 4.5 H4-dis: tanı konan dişte uzman ve ortalama harita

**Ne sınanıyor:** Modelin tanı koyduğu dişlerde (`kaynak=model`; doğru ve yanlış alarm, 94 diş, 87 röntgen) uzman göz oranı, bir-dışarıda ortalama haritanın aynı kutudaki oranından farklı mı? Her röntgende `oran_uzman − oran_ortalama` farklarının medyanı alınır; bu 87 görüntü medyanı 0'a karşı tek örneklem Wilcoxon ile, çift yönlü sınanır.

**Sonuç (önceden kayıtlı H4-dis):** Uzman, modelin tanı koyduğu dişlere genel bakış alışkanlığının öngördüğünden **daha fazla** bakıyor.

**Tablo X.** H4-dis: modelin tanı koyduğu dişlerde uzman ve bir-dışarıda ortalama harita göz oranı farkı (Tufts, 87 görüntü, 94 diş).

| | Değer |
|---|---|
| Birim | Görüntü: n = 87 (94 diş; sıfır fark yok) |
| Görüntü medyanlarının medyanı (uzman − ortalama) | +2,28; 87 röntgenin 61'inde pozitif |
| Wilcoxon | W = 551; p (ham) = 8,0 × 10⁻⁹; p (Holm) = 8,0 × 10⁻⁹ |
| Etki büyüklüğü | eşleşmiş rank-biserial r = +0,71 |
| Diş düzeyi medyan fark ve küme bootstrap %95 GA | 2,44 [0,76; 2,94] (94 diş, görüntü düzeyinde, 1000 tekrar) |
| Çelişki | Yok: Holm p < 0,05 ve GA 0'ı içermiyor |

Kaynak: `results/analiz/testler.csv` (H4-dis satırı: W, p, r, n), `results/analiz/testler_ayrinti.csv` (H4-dis satırı: medyan fark, GA, sıfır fark, çelişki), `results/analiz/goz_orani_dis.csv` (pozitif görüntü sayısı).

**Yorum:** Bu sonuç §4.4'teki H4 ile birlikte okunmalıdır. Diş düzeyinde uzmanın bakışı modelin işaret ettiği dişlerde yoğunlaşıyor. Piksel düzeyinde ise EigenCAM haritası uzman göz haritasına benzemiyor. İki sonuç çelişmez: H4-dis modelin **kutusuna**, H4 ise modelin tanıya özgü olmayan **dikkat haritasına** dayanır (§4.4; Sınırlılıklar). H3'teki gibi, tanı konan dişlerin bir kısmında periapikal lezyon vardır. Gruplar ayrı sınanmadı; betimsel olarak yanlış alarm dişlerinde de uzman medyanı (2,06) ortalama haritanınkinden (1,56) yüksektir (§4.2).

### 4.6 Doğrulayıcı aile ve Holm düzeltmesi

Holm düzeltmesi yalnızca önceden kayıtlı 5 doğrulayıcı teste uygulandı; keşif testleri (merkez haritası kıyasları, öğrenci kıyası) aileye girmez. Etki büyüklüğü rank-biserial r'dir (Mann–Whitney için bağımsız, Wilcoxon için eşleşmiş); pozitif değer ilk büyüklüğün (doğru; model; uzman) büyük olduğunu gösterir.

**Tablo X.** Doğrulayıcı aile: ham ve Holm düzeltmeli p değerleri (Tufts; H3 ve H4-dis 87 görüntü, H4-CC/SIM/KL 1000 görüntü).

| Hipotez | Test | İstatistik | p (ham) | p (Holm) | Etki büyüklüğü (r) | n₁ | n₂ | Sonuç (α = 0,05) |
|---|---|---|---|---|---|---|---|---|
| H3 | Mann–Whitney U | U = 1727 | 5,1 × 10⁻¹⁰ | 1,0 × 10⁻⁹ | +0,80 | 30 | 64 | H0 reddedildi; beklenen yönde |
| H4-CC | Wilcoxon (eşleşmiş) | W = 231 | 6,7 × 10⁻¹⁶⁵ | 2,0 × 10⁻¹⁶⁴ | −0,999 | 1000 | 1000 | H0 reddedildi; beklenenin **tersi** yönde |
| H4-SIM | Wilcoxon (eşleşmiş) | W = 14 | 3,5 × 10⁻¹⁶⁵ | 1,7 × 10⁻¹⁶⁴ | −1,000 | 1000 | 1000 | H0 reddedildi; beklenenin **tersi** yönde |
| H4-KL | Wilcoxon (eşleşmiş) | W = 0 | 3,3 × 10⁻¹⁶⁵ | 1,7 × 10⁻¹⁶⁴ | +1,000 | 1000 | 1000 | H0 reddedildi; beklenenin **tersi** yönde (KL'de büyük = daha az benzer) |
| H4-dis | Wilcoxon (tek örneklem, görüntü medyanı) | W = 551 | 8,0 × 10⁻⁹ | 8,0 × 10⁻⁹ | +0,71 | 87 | 87 | H0 reddedildi; uzman oranı ortalama haritanınkinden yüksek |

Kaynak: `results/analiz/testler.csv` (S12: ilk 8 sütun + `plan_sapmasi`), `results/analiz/testler_ayrinti.csv` (`h0_reddedildi_holm`, `celiski`); kod `src/analysis/s9_analiz.py`.

- Beş testin hepsinde sıfır hipotezi Holm düzeltmesinden sonra da reddedildi. Düzeltme hiçbir testin sonucunu değiştirmedi.
- H3 ve H4-dis'te küme bootstrap GA'sı ile test arasında çelişki yok (§4.3, §4.5).
- Plan sapması yok: `testler.csv`'nin `plan_sapmasi` sütunu bütün satırlarda boş.

### 4.7 Akıl sağlığı kontrolü (model yok)

Bu analiz **hipotez testi değildir** ve Holm ailesine girmez (test planı §4 madde 4). Model kullanılmadı; amaç, göz oranı yönteminin ve koordinat hizalamasının beklenen yönde çalıştığını göstermektir. Uzman, gerçek bir periapikal lezyonun bulunduğu dişe sağlam dişlerden fazla bakıyorsa, göz oranı bunu yakalamalıdır.

**Yöntem:** Tufts'ta periapikal lezyonu olan 210 görüntüden 204'ü kullanıldı. Dışlanan 6 görüntü: 4'ünde lezyon hiçbir diş kutusuna değmiyor (V7c), 2'sinde diş kutusu yok. Her görüntüde lezyonun en çok örtüştüğü diş (V6), aynı görüntüdeki en fazla 2 sağlam dişle karşılaştırıldı (seed = 42; sağlam dişlerin ortancası alındı). Birim görüntüdür (D-14): her görüntü için bir lezyonlu diş oranı ile bir sağlam diş oranı eşleşir. Test görüntü düzeyinde eşleşmiş Wilcoxon işaretli sıra (çift yönlü); fark için görüntüler yeniden örneklenerek bootstrap %95 güven aralığı (1000 tekrar, seed = 42) hesaplandı.

**Tablo X.** Akıl sağlığı kontrolü: periapikal lezyonlu ve sağlam dişte ortanca göz oranı (Tufts, 204 görüntü).

| Harita | Ortanca göz oranı, lezyonlu diş | Ortanca göz oranı, sağlam diş |
|---|---|---|
| Uzman göz haritası | 9,68 | 1,51 |
| Bir-dışarıda ortalama harita | 1,81 | 1,72 |
| Merkez haritası | 1,88 | 2,25 |

Kaynak: `dentex_proje/outputs/K5/C2_prova.csv` (Drive, depoda değil; Tufts verisi içerdiği için); Colab koşusu, 2026-12-12 (K5-C2). Kod: `notebooks/05_analiz.ipynb` (hücre 4).

- Görüntülerin %96'sında lezyonlu dişin uzman oranı sağlam dişlerinkinden yüksek.
- Eşleşmiş Wilcoxon: W = 181, p = 6,6 × 10⁻³⁴; medyan fark 7,64; eşleşmiş rank-biserial r = 0,98.
- Görüntü bootstrap %95 GA (medyan fark): [6,58; 8,60].

Kaynak: `dentex_proje/outputs/K5/C2_prova.csv` (Drive, depoda değil).

**Yorum:** Beklenen yön tuttu. Uzman göz haritası periapikal lezyonlu dişi sağlam dişlerden belirgin biçimde ayırıyor; iki taban harita ise ayırmıyor (ortalama haritada ortancalar birbirine yakın, merkez haritasında sağlam dişlerin ortancası daha yüksek). Yüksek uzman oranı, dişlerin yalnızca "genelde bakılan yerde durmasından" kaynaklanmıyor. Bu sonuç göz oranının ve hizalamanın çalıştığını gösterir; modelin doğru sebeple bilip bilmediği hakkında bir şey söylemez (o soru H3 ve H4'ündür).

### 4.8 Keşif analizleri

Bu bölümdeki analizler **keşif** analizleridir; Holm ailesine girmez. Merkez haritasıyla H4 karşılaştırmaları H4 benzerlik testleri tablosunda "keşif" satırları olarak verildi.

**Öğrenci kıyası (K5-G1, test planı V2):** Tufts'ta öğrenci göz haritası **tek bir öğrenciye** aittir. Bu yüzden sonuç bir insan grubunu ya da ulaşılabilecek bir üst sınırı temsil etmez; "tek bir gözlemcinin uzmanla uyumu" olarak okunmalıdır. Her röntgende öğrenci↔uzman ve model↔uzman benzerliği hesaplandı. Öğrenci göz haritası tamamen boş olan 2 röntgen (V3) dışlandı, 998 röntgen kaldı.

**Tablo X.** Keşif: öğrenci göz haritası ve model dikkat haritasının uzman göz haritasına benzerliği (Tufts, 998 görüntü).

| Ölçüt (daha iyi) | Öğrenci↔uzman, medyan | Model↔uzman, medyan | Medyan fark (model − öğrenci) | Modelin öğrenciden iyi olduğu röntgen | W | p (ham, keşif) | r |
|---|---|---|---|---|---|---|---|
| CC (yüksek) | 0,088 | −0,030 | −0,119 | 259 / 998 | 80.849 | 2,5 × 10⁻⁷⁶ | −0,676 |
| SIM (yüksek) | 0,274 | 0,252 | −0,011 | 455 / 998 | 201.605 | 1,7 × 10⁻⁷ | −0,191 |
| KL (düşük) | 11,06 | 7,11 | −3,63 | 787 / 998 | 63.871 | 4,4 × 10⁻⁹² | −0,744 |

Kaynak: `results/analiz/ogrenci_benzerlik.csv` (medyanlar ve röntgen sayıları), `results/analiz/g1_ogrenci_testleri.csv` (W, p, r, medyan fark); Colab `notebooks/05_analiz.ipynb` hücre 6 (2026-12-13). Test: eşleşmiş Wilcoxon işaretli sıra, çift yönlü.

**Yorum:**
- **Öğrenci de uzmana az benziyor:** Öğrencinin göz haritası da uzmanın göz haritasına piksel bazında az benziyor (CC medyanı 0,088). Bu tek gözlemcide de uzman göz haritasına yüksek piksel benzerliği görülmedi.
- **CC ve SIM:** Model CC'de öğrencinin altında (medyan fark −0,119; röntgenlerin 259/998'inde model daha iyi). SIM'de ise öğrenciye çok yakın, biraz altında (medyan fark −0,011; 455/998).
- **KL:** Model öğrenciden daha düşük, yani KL'ye göre uzmana daha yakın (787/998). Olası açıklama: KL, karşılaştırılan haritanın sıfıra yakın olduğu yerlerde uzman göz haritasında yoğunluk varsa çok büyük ceza verir. Model dikkat haritası bütün görüntüye yayıldığı için bu cezadan kaçınır, seyrek bir harita ise cezalanır. Öğrenci göz haritasının seyrekliği ölçülmedi; bu açıklama doğrulanmış değildir.
- **Ölçütler çelişiyor:** CC ve SIM bir yönü, KL öbür yönü gösteriyor. Bu yüzden "model öğrenci kadar iyi" ya da "öğrenciden iyi" denemez.

Test planı §4'teki ek grup karşılaştırmaları (ör. `kacirilan` ile `dogru` arasında Mann–Whitney) ve V6 gevşek tanım tekrarı isteğe bağlıdır; yapılmadı. Dört grubun betimsel değerleri §4.2'dedir.

## 5. Tartışma

Bu bölümün sorusu "model doğru sebeple mi biliyor?" idi. Sonuçlar bu soruya tek bir evet ya da hayır vermiyor; cevap, modelin hangi çıktısına baktığımıza bağlı.

**Kutu düzeyinde uyum var.** Modelin tanı koyduğu dişlerde uzmanın bakışı, uzmanın genel bakış alışkanlığının öngördüğünden daha yoğun (H4-dis, §4.5). Bu yoğunlaşma modelin doğru bulgularında çok daha belirgin: doğru dişlerde medyan göz oranı 6,94, yanlış alarm dişlerinde 2,06 (H3, §4.3). Başka bir deyişle, modelin doğru bulguları uzmanın dikkatinin yoğunlaştığı dişlerde, yanlış alarmları ise uzmanın görece az baktığı dişlerde toplanıyor. Bu, iki grubun göz oranı dağılımlarının karşılaştırmasıdır; bakış düzeyine göre modelin isabet oranı ölçülmedi. Taban haritalarda dört grubun değerlerinin birbirine yakın olması (betimsel; §4.2), bu ayrımın dişlerin görüntüdeki konumundan ya da genel bakış alışkanlığından değil, uzmanın o röntgendeki gerçek bakışından geldiğini gösteriyor.

Bu bulgu dikkatli okunmalıdır. Doğru dişlerde tanım gereği periapikal lezyon var, yanlış alarm dişlerinde yok; uzmanın lezyonlu dişe daha çok baktığı model olmadan da görülüyor (§4.7). Bu yüzden H3 "model uzmanla aynı gerekçeyle karar veriyor" demez; "modelin doğru bulguları, uzmanın dikkatinin yoğunlaştığı yerlerde" der. Bir araştırma önerisi olarak: uzman bakışının düşük olduğu dişlerdeki model tanıları, yanlış alarm olma olasılığı yüksek bulgular olarak ayrıca incelenebilir. Bu öneri bu çalışmada sınanmadı.

**Piksel düzeyinde uyum yok.** EigenCAM dikkat haritası uzman göz haritasına, bir-dışarıda ortalama haritadan ve en basit kıyas noktası olan merkez haritasından daha az benziyor; üç ölçütte de ve röntgenlerin neredeyse hepsinde (§4.4). Bu sonuç ilk bakışta H4-dis ile çelişiyor gibi görünse de iki test farklı şeyleri ölçer. H4-dis modelin kutusuna, yani tanı koyduğu yere dayanır. H4 ise EigenCAM'in ürettiği, sınıfa ve tanıya özgü olmayan genel etkinlik haritasına dayanır. Gözle kontrolde bu haritanın görüntüye yayılmış bir kenar ve doku deseni olduğu ve görüntü kenarlarında parlak bir şerit taşıdığı görüldü (§4.4). Uzmanın birkaç yumuşak lekeden oluşan göz haritasıyla piksel piksel örtüşmemesi bu biçim farkıyla açıklanabilir. Bu açıklama sınanmadı: düşük benzerliğin ne kadarının açıklama yönteminden, ne kadarının modelden geldiği bu çalışmada ayrılmadı. EigenCAM tanıya özgü olmadığı için H4'ün sonucundan modelin karar mantığı hakkında bir sonuç çıkarılamaz.

Öğrenci kıyası (§4.8) bu yorumla uyumlu: tek bir öğrencinin göz haritası da uzmanınkine piksel düzeyinde az benziyor (CC medyanı 0,088). Piksel bazlı benzerlik iki insan gözlemci arasında bile düşük kalabiliyor; bu ölçütlerde düşük değer almak tek başına "yanlış yere bakmak" anlamına gelmiyor. Öğrenci verisi tek kişiye ait olduğu için bu yalnızca bir işarettir (V2).

**Kaçırılan periapikal lezyonlar.** Uzmanın en çok baktığı grup, modelin kaçırdığı periapikal lezyonlardır (medyan göz oranı 10,10; §4.2). Bu betimsel bir bulgudur ve test edilmedi. Yine de uzmanın açıkça dikkat ettiği lezyonların bir kısmını modelin bulamadığını gösteriyor; modelin geliştirilmesi gereken yer burasıdır.

**Sonuçları destekleyen yöntem kararları.** (1) Testler, grup tanımları ve dışlamalar sonuçlar görülmeden kaydedildi; plan sapması olmadı (§3.6). (2) Diş düzeyindeki sonuçlar, aynı röntgendeki dişlerin bağımsız olmamasına karşı görüntü düzeyinde küme bootstrap ile desteklendi; test ile güven aralığı H3'te de H4-dis'te de çelişmedi (§4.3, §4.5). (3) Her uzman sonucu iki taban haritayla karşılaştırıldı (§4.2). (4) Model kullanılmadan yapılan akıl sağlığı kontrolü, göz oranının ve koordinat hizalamasının beklenen yönde çalıştığını gösterdi (§4.7).

**Sonraki adımlar.** Piksel düzeyindeki soru için tanıya ya da kutuya özgü bir dikkat haritası (ör. kutuya özgü Grad-CAM; Selvaraju ve ark., 2017) EigenCAM'den daha uygun bir adaydır. Kenar şeridinin etkisi, ayarları tanımlanan ama yapılmayan D-25 keşif analiziyle ölçülebilir (§3.6). Birden çok uzmanın göz verisiyle uzmanlar arası değişkenlik ölçülebilir; diğer tanılar etiketlendiğinde analiz çürük ve derin çürük sınıflarına genişletilebilir.

**Özet.** Modelin doğru bulguları, uzmanın dikkatinin yoğunlaştığı dişlerde; bu ilişki önceden kayıtlı testlerle ve güçlü bir etkiyle gösterildi (H3, H4-dis). Buna karşılık EigenCAM dikkat haritası uzmanın bakışını piksel düzeyinde yansıtmıyor (H4). Bu çalışmanın "model doğru sebeple mi biliyor?" sorusuna cevabı şudur: kutu düzeyinde modelin doğru bulguları uzmanın dikkatiyle örtüşüyor; modelin iç gerekçesini uzmanla karşılaştırmak için ise tanıya özgü bir açıklama yöntemi gerekiyor.

### Sınırlılıklar

- **Tek uzman:** Her röntgen için tek bir uzman göz haritası vardır; uzmanlar arası değişkenlik ölçülemez. Öğrenci verisi de tek bir kişiye aittir; öğrenci kıyası bir grubu temsil etmez (V2).
- **Zamansız harita:** Göz haritası bakışın toplam yoğunluğudur. "Uzman önce şuraya baktı" gibi sıra yorumları yapılamaz. Bakış noktası olmadığı için nokta tabanlı ölçütler de kullanılamaz (V1).
- **Haritanın üretimi belgelenmemiş:** Tufts göz haritalarının nasıl üretildiği (örneğin bulanıklaştırma çekirdeğinin genişliği) belgelenmemiştir (`docs/TUFTS_VERI_YAPISI.md` §3). Geniş bir bulanıklaştırma, yoğunluğu kutu dışına taşırarak küçük dişlerde oranı düşürebilir.
- **Bağımsızlık:** Aynı röntgendeki dişler bağımsız değildir (D-14). Mann–Whitney bağımsızlık varsayar; bu yüzden her diş düzeyi sonuç görüntü düzeyinde küme bootstrap ile birlikte verilir.
- **Komşu dişler:** Diş kutuları örtüşebilir; aynı göz yoğunluğu birden çok dişin oranına girebilir. Oranlar diş başına yorumlanır, toplanmaz. Bir periapikal lezyonun birden çok dişe değmesi V6 ile sınırlandırıldı.
- **Dikkat haritası ≠ göz haritası:** EigenCAM, modelin bir katmanındaki etkinliğin özetidir; modelin "nereye baktığının" doğrudan ölçüsü değildir. Benzerlik iki haritanın aynı bölgeleri öne çıkarıp çıkarmadığını gösterir, nedensellik göstermez.
- **EigenCAM sınıfa ve tanıya özgü değil:** Harita, katman etkinliğinin ilk temel bileşenidir (Muhammad ve Yeasin, 2020); belirli bir tanının gerekçesini göstermez. Bu yüzden H4'teki düşük benzerlik "model tanı koyarken uzmanın baktığı yere bakmıyor" diye okunamaz (§4.4). Tanıya özgü bir dikkat haritası (ör. kutuya özgü Grad-CAM, Selvaraju ve ark., 2017; isteğe bağlı K2-J paketi) üretilmedi (K2-J, K6 kararıyla ⏭️, 2026-12-13) ve önceden kayıtlı H4'e girmez.
- **Harita biçimi ve kenar etkisi:** EigenCAM haritası yaygın bir kenar ve doku haritası, uzman göz haritası ise birkaç yumuşak leke. Model dikkat haritalarında görüntü kenarı boyunca parlak bir şerit de var (EigenCAM kenar etkisi, K2'nin S10 notu). Piksel bazlı ölçütler (CC, SIM, KL) bu biçim farklarına duyarlıdır. Bunları düzelten bir duyarlılık analizi önceden kayıtlı değildir; D-25 kapsamında yalnızca keşif olarak planlandı, yapılmadı (isteğe bağlıydı, K6 kararıyla bırakıldı) (§3.6).
- **Dış testin kapsamı:** Tufts'ta çürük ve derin çürük etiketi yoktur; gruplar ekip kararına göre sınırlı tanıları içerir (`PROJECT_STATUS.md` §8 madde 10).
- **Yalnızca periapikal lezyon:** S9'daki `dogru`, `yanlis_alarm` ve `kacirilan` satırlarının hepsi periapikal lezyondur (`results/tufts/eslesme.csv`, `dentex_tani`), çünkü Tufts'ta DENTEX tanılarından yalnızca bu etiketlidir. K1'in Tufts hata analizinde de incelenen 6 yanlış alarm ve 6 kaçırılan örneğin hepsi periapikal sınıftadır (`rapor/bolumler/K1_veri.md`, `results/hata_analizi/secilen_ornekler.csv`). Bu yüzden göz analizi ve hata analizi bulguları çürük ve derin çürük sınıflarına genellenemez.
- **KL'deki ε:** Önceden kayıtlı değer veri görülmeden değiştirildi (§3.6); değişikliğin gerekçesi ve ölçümü test planında kayıtlıdır.

## Kaynaklar (ana rapor listesinde olmayanlar)

Bu bölümde atıf yapılan Bylinskii ve ark. (2019), Muhammad ve Yeasin (2020), Panetta ve ark. (2022) ve Selvaraju ve ark. (2017) ana rapor kaynak listesindedir. Listede olmayan künyeler, K3'ün listeye taşıması için:

- Efron, B., Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall.
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics, 6(2), 65–70.
- Kerby, D. S. (2014). The simple difference formula: An approach to teaching nonparametric correlation. Comprehensive Psychology, 3, 11.IT.3.1. https://doi.org/10.2466/11.IT.3.1
- Mann, H. B., Whitney, D. R. (1947). On a test of whether one of two random variables is stochastically larger than the other. Annals of Mathematical Statistics, 18(1), 50–60. https://doi.org/10.1214/aoms/1177730491
- Wilcoxon, F. (1945). Individual comparisons by ranking methods. Biometrics Bulletin, 1(6), 80–83. https://doi.org/10.2307/3001968

Künyeler 2026-12-15'te kaynağından doğrulandı.
