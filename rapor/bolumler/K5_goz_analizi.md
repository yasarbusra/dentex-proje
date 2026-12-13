# Model doğru sebeple mi biliyor? Göz analizi

> Sahibi: K5 · Rapor bölümü (K5-H1) · **Sürüm: TASLAK (2026-12-13).** Yöntem, önceden kayıtlı kararlar ve sınırlılıklar yazıldı. Dolu sonuçlar: §4.4 (H4 harita benzerliği, K5-F3), §4.7 (akıl sağlığı kontrolü, K5-C2) ve §4.8'deki öğrenci kıyası (K5-G1). S9'a bağlı sonuçlar (§4.1–4.3, §4.5) ve Holm düzeltmesi (§4.6) K5-F tamamlanınca doldurulacak.
> Bu bölümde Tufts röntgeni, maskesi ya da göz haritası içeren görsel yoktur (karar D-17). Tablolar ve grafikler yalnızca sayı içerir.

## 1. Amaç

Üçüncü araştırma sorusu: **model doğru sebeple mi biliyor?** DENTEX'te eğitilen model bir dişe tanı koyduğunda, radyoloğun dikkatinin ne kadarının o dişe düştüğünü sayısal olarak ölçüyoruz. İki hipotezi sınıyoruz:

- **H3:** Uzman, modelin **doğru** tanı koyduğu dişlere, **yanlış alarm** verdiği dişlerden farklı ölçüde bakar (beklenen yön: doğru grupta daha fazla).
- **H4:** Modelin dikkat haritası uzmanın göz haritasına, uzmanın genel bakış alışkanlığından (bir-dışarıda ortalama harita) daha çok benzer.

Göz haritasının bir zaman boyutu yoktur ve dikkat haritası göz haritasıyla aynı şey değildir. Bu yüzden sonuçlar "model ile uzman aynı bölgelere ağırlık veriyor mu?" sorusunun cevabıdır. Klinik bir iddia değildir.

## 2. Veri

| Kaynak | İçerik | Sözleşme |
|---|---|---|
| Tufts Dental Database (Panetta ve ark., 2022) | Her röntgen için uzmanın gri tonlu göz ısı haritası. Bakış noktası listesi ve zaman bilgisi **yok**. Haritalar röntgenle aynı boyutta (1615 × 840) | S8, `docs/TUFTS_VERI_YAPISI.md` §3, §4 |
| Göz haritası yükleyicisi (K4) | Haritayı röntgen boyutunda ve toplamı 1 olacak biçimde verir; K5 bunu yeniden yapmaz, yalnızca toplamı denetler | S8 `goz_haritasi_yukle` |
| Tufts eşleşme tablosu (K4) | Her satır bir diş ya da bulgu: grup (`dogru`, `yanlis_alarm`, `kacirilan`, `saglikli_rastgele`), diş numarası, kutu, kaynak | S9 `results/tufts/eslesme.csv` |
| Model dikkat haritaları (K2, K1'in fonksiyonuyla) | EigenCAM, tanı bulucunun `model.15` katmanı; orijinal röntgen boyutunda, toplamı 1. Katman DENTEX doğrulama setinde seçildi ve sonuca bakılarak değiştirilmez | S10, `results/dikkat/katman_secimi.md` |

Model Tufts'ta yeniden eğitilmedi; eşikler DENTEX doğrulama setinde donduruldu (K4 bölümü). Tufts'ta çürük ve derin çürük etiketi bulunmadığından dış testin kapsamı ekip kararına bağlıdır (`PROJECT_STATUS.md` §8 madde 10). Grupların hangi tanıları içerdiği K5-F'de bu karara göre yazılacak.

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

Her satırın grubu K4'ün eşleşme kuralından gelir (S9; "değiyor" kuralı, karar D-09). Kuralın ayrıntısı K4 bölümündedir; aşağıdaki tablo özettir:

| Grup | Anlamı | Kutu |
|---|---|---|
| `dogru` | Modelin tanısı Tufts maskesine değiyor | Diş kutusu |
| `yanlis_alarm` | Modelin tanısı hiçbir maskeye değmiyor | Diş kutusu |
| `kacirilan` | Maske var, model tanı koymamış | Diş kutusu varsa o, yoksa maskenin sınırlayıcı kutusu |
| `saglikli_rastgele` | Bulgusu olmayan dişlerden görüntü başına en çok 2 diş (seed = 42) | Diş kutusu |

Grup tanımları ve dışlamalar sonuçlar görülmeden kaydedildi (§3.6, V6 ve V7). Bir lezyon çoğu zaman 2–3 dişe değdiği için `dogru` grubuna lezyon başına yalnızca **en çok örtüştüğü diş** girer. Dışlanan satırlar silinmez, nedeniyle işaretlenir ve grup başına sayılır. Kod: `src/analysis/gruplar.py`.

### 3.3 Taban haritalar

Uzman oranının yüksek çıkması yalnızca "dişler genelde bakılan yerde duruyor" anlamına da gelebilir. Bunu ayırmak için aynı oran iki taban haritada da hesaplanır:

- **Bir-dışarıda ortalama harita:** O röntgen hariç bütün uzman göz haritalarının ortalaması (toplamı 1). Uzmanın röntgenden bağımsız genel bakış alışkanlığını temsil eder. H4'ün ana taban çizgisidir.
- **Merkez haritası:** Görüntü merkezinde Gauss (standart sapma = genişlik ve yüksekliğin 0,25'i), toplamı 1. En basit kıyas noktasıdır; betimsel olarak raporlanır.

Kod: `src/analysis/taban.py`, `src/analysis/gruplar.py` (`birdisarida_getirici`).

### 3.4 Harita benzerlik ölçütleri

Bylinskii ve ark. (2019) tanımları kullanılır. G uzman haritası, M model dikkat haritası ya da taban haritadır. İki harita aynı boyuttadır ve SIM ile KL'de ikisi de toplamı 1'e normalize edilir.

| Ölçüt | Tanım | Aralık ve yorum |
|---|---|---|
| CC | Pearson korelasyonu, ρ(G, M) | [−1, 1]; yüksek = daha benzer |
| SIM | Σ min(G, M) | [0, 1]; yüksek = daha benzer |
| KL | Σ G · log(ε + G / (ε + M)), ε = 2,2 × 10⁻¹⁶ | ≥ 0; **düşük** = daha benzer; simetrik değildir (sıra: uzman, model) |

Tufts'ta bakış noktası olmadığı için nokta tabanlı ölçütler (NSS, AUC-Judd) hesaplanmaz (V1). Kod: `src/analysis/benzerlik.py`.

### 3.5 İstatistik

| Konu | Karar |
|---|---|
| Anlamlılık düzeyi | α = 0,05; bütün doğrulayıcı testler çift yönlü, etkinin yönü ayrıca raporlanır |
| Çoklu test | Doğrulayıcı aile 5 testtir (aşağıda); Holm düzeltmesi uygulanır; her test için ham ve düzeltilmiş p verilir |
| Bağımsızlık (D-14) | Aynı röntgendeki dişler aynı okumadan gelir ve bağımsız değildir. Diş düzeyindeki her sonucun yanında **görüntü düzeyinde küme bootstrap** güven aralığı verilir: dişler değil röntgenler yerine koyarak yeniden örneklenir |
| Bootstrap | 1000 tekrar, seed = 42, yüzdelik %95 güven aralığı |
| Etki büyüklüğü | Mann–Whitney: rank-biserial r = 2U / (n₁n₂) − 1 · Wilcoxon: medyan fark ve eşleşmiş rank-biserial r |

Doğrulayıcı aile:

| Kimlik | Sıfır hipotezi | Birim | Test |
|---|---|---|---|
| H3 | Uzman göz oranı `dogru` ve `yanlis_alarm` gruplarında aynı dağılımdan gelir | Diş | Mann–Whitney U + grup medyan farkı için küme bootstrap %95 GA |
| H4-CC | Model↔uzman CC'si, ortalama harita↔uzman CC'sine eşittir | Görüntü | Eşleşmiş Wilcoxon işaretli sıra |
| H4-SIM | Aynısı, SIM ile | Görüntü | Eşleşmiş Wilcoxon |
| H4-KL | Aynısı, KL ile | Görüntü | Eşleşmiş Wilcoxon |
| H4-dis | Modelin tanı koyduğu dişlerde uzman oranı, ortalama haritanın aynı kutudaki oranına eşittir | Görüntü | Görüntü başına medyan(oran_uzman − oran_ortalama) üzerinde tek örneklem Wilcoxon + diş düzeyi küme bootstrap %95 GA |

H3'te Mann–Whitney ile küme bootstrap güven aralığı çelişirse (p < 0,05 ama aralık 0'ı içeriyor, ya da tersi) bu açıkça yazılır ve yorum güven aralığına dayanır. Model dikkat haritaları gelmezse (S10 gecikmesi) H4-CC/SIM/KL "yapılamadı (ikincil)" olarak raporlanır ve aileden çıkar; ana ölçüt (H3, H4-dis) etkilenmez (D-10).

Kod: `src/analysis/istatistik.py` (`mann_whitney`, `wilcoxon_eslesmis`, `holm`, `kume_bootstrap`).

### 3.6 Önceden kayıtlı plan

Test planı (`results/analiz/test_plani.md`) model çıktıları ve dikkat haritaları üretilmeden, 7 Aralık'ta commit'lendi (`5c6765f`). Veri kararları:

| # | Konu | Karar |
|---|---|---|
| V1 | Bakış noktası yok | NSS ve AUC-Judd hesaplanmaz; yalnızca CC, SIM, KL |
| V2 | Öğrenci göz verisi tek kişiye ait | Öğrenci↔uzman kıyası keşif analizi; "insan tavanı" denmez, "tek gözlemci" olarak raporlanır |
| V3 | Boş göz haritası | Görüntü o analizden dışlanır, sayısı raporlanır; yerine harita konmaz |
| V4 | Bakışın maskeye hiç düşmediği görüntü | Görüntü numarasına göre dışlama yapılmaz; yalnızca genel kurallar uygulanır |
| V5 | Düşük harita değerleri | Ham harita kullanılır, eşikleme yok (K4'ün ölçümüne göre 5'in altını sıfırlamak sonucu değiştirmiyor: sıra korelasyonu 0,9998) |
| V6 | Bir lezyon birden çok dişe değiyor | `dogru` grubuna lezyon başına yalnızca en çok örtüşen diş girer |
| V7 | Genel dışlamalar | (a) Diş kutusu olmayan model bulgusu (D-20), (b) görüntü dışında kalan kutu, (c) hiçbir dişe değmeyen lezyon diş bazlı analize girmez; her birinin sayısı grup başına raporlanır |

**Veri görülmeden yapılan değişiklik (test planı §6, 12 Aralık):** KL'deki ε, ilk kayıttaki 10⁻⁷ değerinden makine epsilonuna (2,2 × 10⁻¹⁶; Bylinskii ve ark.'nın özgün kodundaki değer) çekildi. Tufts haritası 1615 × 840 piksel ve toplamı 1 olduğu için ortalama piksel değeri ≈ 7,4 × 10⁻⁷'dir. ε = 10⁻⁷ bununla aynı büyüklükte olduğundan, sentetik haritalarla yapılan ölçümde bir haritanın kendisiyle KL'si sıfır yerine −0,10 ile −0,13 arasında çıktı. KL değerleri de haritanın ne kadar odaklı olduğuna bağlı olarak sıkıştı. Bu, H4-KL'de model ile ortalama haritayı farklı etkileyebilirdi. Değişiklik S9 ve S10 üretilmeden yapıldı; plan sapması değildir.

**Plan sapmaları:** <K5-F'den sonra doldurulacak. Yoksa "Plandan sapma olmadı" yazılacak. Özellikle: S9'da `en_cok_ortusen` sütunu gelmezse H3 gevşek tanımla koşulur ve bu, sapma olarak `results/analiz/testler.csv`'de işaretlenir (V6 yedek kuralı).>

### 3.7 Yazılım ve doğrulama

Bütün analiz kodu `src/analysis/` altındadır ve sentetik verilerle birim testlerinden geçer (`tests/test_analiz_goz_orani.py`, `test_analiz_istatistik.py`, `test_analiz_gruplar.py`, `test_analiz_benzerlik.py`). Bütün rastgelelik seed = 42'ye bağlıdır; aynı girdiyle iki koşu birebir aynı sonucu verir.

## 4. Sonuçlar

> **§4.1–4.3, §4.5 ve §4.6 K5-F'den sonra doldurulacak** (S9 ve Holm). Her sayı `results/analiz/` altındaki bir CSV satırından gelir (S12). Bu taslakta §4.4, §4.7 ve §4.8'deki öğrenci kıyası doludur. §4.4'teki p değerleri **ham**dır; Holm düzeltmesi bütün doğrulayıcı aile (H3, H4-CC/SIM/KL, H4-dis) hazır olunca §4.6'da uygulanır.

### 4.1 Analize giren ve dışlanan satırlar

<K5-F'den sonra doldurulacak: grup başına dahil diş sayısı ve dışlama nedenleri (D-20, V7b, V7c, V6), `gruplar.dislanma_ozeti` çıktısından. V3 nedeniyle dışlanan görüntü sayısı.>

### 4.2 Dört grupta göz oranı

<K5-F'den sonra doldurulacak: `results/analiz/goz_orani_gruplar.csv` (S12 sürüm 2: `grup, n, medyan, ortalama, ci95_alt, ci95_ust, harita`; uzman, ortalama ve merkez haritası tek dosyada 12 satır, D-24). Dışlama sayıları `goz_orani_dislanma.csv`, `dogru` tanımı `goz_orani_gruplar_kunye.csv`. Kutu grafiği: `results/analiz/goz_orani_gruplar.png`.>

| Grup | n | Medyan | Ortalama | %95 GA |
|---|---|---|---|---|
| Doğru | — | — | — | — |
| Yanlış alarm | — | — | — | — |
| Kaçırılan | — | — | — | — |
| Rastgele sağlıklı | — | — | — | — |

### 4.3 H3: doğru ve yanlış alarm

<K5-F'den sonra doldurulacak: Mann–Whitney U, ham ve Holm p, rank-biserial r, medyan fark ve küme bootstrap %95 GA; ikisi çelişiyorsa açık not.>

### 4.4 H4: harita benzerliği

**Veri:** Tufts'taki 1000 röntgenin hepsi. S10 arşivinde 1000 model dikkat haritası vardı (EigenCAM, `model.15`); hepsi S10 denetiminden geçti ve dışlanan görüntü olmadı. Her röntgen için uzman haritasının model haritasına, bir-dışarıda ortalama haritaya ve merkez haritasına benzerliği CC, SIM ve KL ile hesaplandı.

**Sonuç (önceden kayıtlı H4, çift yönlü):** Model dikkat haritası uzman göz haritasına, bir-dışarıda ortalama haritadan da merkez haritasından da **daha az** benziyor. Bu, H4'ün beklediği yönün tersidir. Üç ölçüt aynı yönü gösteriyor ve fark neredeyse her röntgende tekrarlanıyor.

| Ölçüt (daha iyi) | Model↔uzman, medyan | Ortalama↔uzman, medyan | Merkez↔uzman, medyan | Modelin ortalamadan iyi olduğu röntgen |
|---|---|---|---|---|
| CC (yüksek) | −0,030 | 0,462 | 0,311 | 12 / 1000 |
| SIM (yüksek) | 0,252 | 0,508 | 0,445 | 2 / 1000 |
| KL (düşük) | 7,11 | 0,80 | 1,00 | 0 / 1000 |

Eşleşmiş Wilcoxon işaretli sıra testi, çift yönlü, n = 1000 röntgen, **ham p**. Medyan fark = medyan(model − karşılaştırma). r eşleşmiş rank-biserial; pozitifse modelin değeri büyüktür. KL'de büyük değer daha az benzer demektir.

| Hipotez | Aile | Karşılaştırma | W | p (ham) | Medyan fark | r |
|---|---|---|---|---|---|---|
| H4-CC | doğrulayıcı | model − ortalama harita | 231 | 6,7 × 10⁻¹⁶⁵ | −0,488 | −0,999 |
| H4-SIM | doğrulayıcı | model − ortalama harita | 14 | 3,5 × 10⁻¹⁶⁵ | −0,244 | −1,000 |
| H4-KL | doğrulayıcı | model − ortalama harita | 0 | 3,3 × 10⁻¹⁶⁵ | +6,21 | +1,000 |
| H4-CC-merkez | keşif | model − merkez haritası | 2731 | 1,2 × 10⁻¹⁶¹ | −0,341 | −0,989 |
| H4-SIM-merkez | keşif | model − merkez haritası | 99 | 4,5 × 10⁻¹⁶⁵ | −0,185 | −1,000 |
| H4-KL-merkez | keşif | model − merkez haritası | 0 | 3,3 × 10⁻¹⁶⁵ | +6,03 | +1,000 |

p değerleri normal yaklaşımla hesaplanır. Bu büyüklükteki değerler yalnızca "son derece küçük" diye okunmalıdır; yorum etki büyüklüğüne ve yöne dayanır. Holm düzeltmesi §4.6'da bütün aileye uygulanacak; bu kadar küçük ham p değerlerinde düzeltme sonucun yönünü değiştirmez.

Kaynaklar: `results/analiz/harita_benzerlik.csv` (S12; röntgen × ölçüt satırları) ve `results/analiz/h4_benzerlik_testleri.csv`; kod `src/analysis/harita_benzerlik.py`, Colab `notebooks/05_analiz.ipynb` hücre 5 (2026-12-13).

**Gözle kontrol (nitel, K5, Colab, seed 42 ile seçilen 5 röntgen; görseller Drive'da, D-17):**
- **Hizalama doğru:** Model haritası anatomiyle hizalı; diş ve çene hatlarını izliyor. Düşük benzerlik bir koordinat ya da boyut hatasından kaynaklanmıyor. Bütün haritalar S10 denetiminden de geçti (boyut = röntgen boyutu, toplam 1).
- **Haritaların biçimi farklı:** EigenCAM haritası görüntüye yayılmış bir kenar ve doku haritası. Uzman haritası ise birkaç yumuşak lekeden oluşuyor. CC ve SIM piksel bazında örtüşmeyi ölçtüğü için bu biçim farkı benzerliği doğrudan düşürür.
- **Kenar şeridi:** Model haritalarında görüntü kenarları boyunca parlak bir şerit var. Bu, K2'nin S10 teslim notundaki kenar etkisiyle uyumlu: 5 örneğin 3'ünde haritanın en yüksek değeri kenarda (`PROJECT_STATUS.md` §4 S10; `rapor/bolumler/K2_dis_bulucu.md`). Uzman haritasında karşılığı olmayan bu kütle benzerliği düşürür.

**Yorum:** Bu sonuç bir uygulama hatası değil, kullanılan yöntemin sonucudur. EigenCAM, seçilen katmandaki etkinliğin ilk temel bileşenini gösterir; **sınıfa ve tanıya özgü değildir**. Yani modelin belirli bir tanı için "neye dayandığını" değil, katmanın genel olarak neye tepki verdiğini özetler. Bu nedenle H4'ün sonucu "model, tanı koyarken uzmanın baktığı yerlere bakmıyor" diye okunmamalıdır. Doğru okuma şudur: "EigenCAM'in gösterdiği genel etkinlik deseni, uzmanın bakış dağılımına taban haritalardan daha az benziyor." Göz analizinin ana ölçütü olan diş bazında göz oranı (H3, H4-dis; D-10) bu haritaya dayanmaz ve S9 gelince ayrıca sınanacaktır.

**Henüz yapılmayanlar:** Kenar şeridini maskeleme ve model haritasını uzman lekeleri genişliğinde yumuşatma gibi bir duyarlılık analizi önceden kayıtlı planda yoktur. Sonuçlar görüldükten sonra eklenecekse yalnızca keşif olarak eklenir. Karar K6'da (`docs/BULGULAR.md` 2026-12-13).

### 4.5 H4-dis: tanı konan dişte uzman ve ortalama harita

<K5-F'den sonra doldurulacak: görüntü düzeyinde Wilcoxon ve diş düzeyi küme bootstrap %95 GA.>

### 4.6 Doğrulayıcı aile ve Holm düzeltmesi

<K5-F'den sonra doldurulacak: `results/analiz/testler.csv` (S12: `hipotez, test, istatistik, p_ham, p_holm, etki_buyuklugu, n1, n2` + test planının istediği `plan_sapmasi`); GA, medyan fark ve çelişki `results/analiz/testler_ayrinti.csv`.>

| Hipotez | Test | İstatistik | p (ham) | p (Holm) | Etki büyüklüğü | n₁ | n₂ |
|---|---|---|---|---|---|---|---|
| H3 | Mann–Whitney U | — | — | — | — | — | — |
| H4-CC | Wilcoxon (eşleşmiş) | — | — | — | — | — | — |
| H4-SIM | Wilcoxon (eşleşmiş) | — | — | — | — | — | — |
| H4-KL | Wilcoxon (eşleşmiş) | — | — | — | — | — | — |
| H4-dis | Wilcoxon (tek örneklem) | — | — | — | — | — | — |

### 4.7 Akıl sağlığı kontrolü (model yok)

Bu analiz **hipotez testi değildir** ve Holm ailesine girmez (test planı §4 madde 4). Model kullanılmadı; amaç, göz oranı yönteminin ve koordinat hizalamasının beklenen yönde çalıştığını göstermektir. Uzman, gerçek bir lezyonun bulunduğu dişe sağlam dişlerden fazla bakıyorsa, göz oranı bunu yakalamalıdır.

**Yöntem:** Tufts'ta periapikal lezyonu olan 210 görüntüden 204'ü kullanıldı. Dışlanan 6 görüntü: 4'ünde lezyon hiçbir diş kutusuna değmiyor (V7c), 2'sinde diş kutusu yok. Her görüntüde lezyonun en çok örtüştüğü diş (V6), aynı görüntüdeki en fazla 2 sağlam dişle karşılaştırıldı (seed = 42; sağlam dişlerin ortancası alındı). Birim görüntüdür (D-14): her görüntü için bir lezyonlu diş oranı ile bir sağlam diş oranı eşleşir. Test görüntü düzeyinde eşleşmiş Wilcoxon işaretli sıra (çift yönlü); fark için görüntüler yeniden örneklenerek bootstrap %95 güven aralığı (1000 tekrar, seed = 42) hesaplandı.

| Harita | Ortanca göz oranı, lezyonlu diş | Ortanca göz oranı, sağlam diş |
|---|---|---|
| Uzman göz haritası | 9,68 | 1,51 |
| Bir-dışarıda ortalama harita | 1,81 | 1,72 |
| Merkez haritası | 1,88 | 2,25 |

- Görüntülerin %96'sında lezyonlu dişin uzman oranı sağlam dişlerinkinden yüksek.
- Eşleşmiş Wilcoxon: W = 181, p = 6,6 × 10⁻³⁴; medyan fark 7,64; eşleşmiş rank-biserial r = 0,98.
- Görüntü bootstrap %95 GA (medyan fark): [6,58; 8,60].

**Yorum:** Beklenen yön tuttu. Uzman haritası lezyonlu dişi sağlam dişlerden belirgin biçimde ayırıyor; iki taban harita ise ayırmıyor (ortalama haritada ortancalar birbirine yakın, merkez haritasında sağlam dişlerin ortancası daha yüksek). Yüksek uzman oranı, dişlerin yalnızca "genelde bakılan yerde durmasından" kaynaklanmıyor. Bu sonuç göz oranının ve hizalamanın çalıştığını gösterir; modelin doğru sebeple bilip bilmediği hakkında bir şey söylemez (o soru H3 ve H4'ündür).

Kaynak: Colab koşusu, 2026-12-12 (K5-C2); CSV Drive'da `<KOK>/outputs/K5/C2_prova.csv` (`<KOK>` = Drive'daki `dentex_proje`; Tufts verisi içerdiği için depoya girmez). Kod: `notebooks/05_analiz.ipynb` (hücre 4).

### 4.8 Keşif analizleri

Bu bölümdeki analizler **keşif** analizleridir; Holm ailesine girmez. Merkez haritasıyla H4 karşılaştırmaları §4.4'teki tabloda "keşif" satırları olarak verildi.

**Öğrenci kıyası (K5-G1, test planı V2):** Tufts'ta öğrenci göz haritası **tek bir öğrenciye** aittir. Bu yüzden sonuç bir insan grubunu ya da ulaşılabilecek bir üst sınırı temsil etmez; "tek bir gözlemcinin uzmanla uyumu" olarak okunmalıdır. Her röntgende öğrenci↔uzman ve model↔uzman benzerliği hesaplandı. Öğrenci haritası tamamen boş olan 2 röntgen (V3) dışlandı, 998 röntgen kaldı.

| Ölçüt (daha iyi) | Öğrenci↔uzman, medyan | Model↔uzman, medyan | Medyan fark (model − öğrenci) | Modelin öğrenciden iyi olduğu röntgen | W | p (ham, keşif) | r |
|---|---|---|---|---|---|---|---|
| CC (yüksek) | 0,088 | −0,030 | −0,119 | 259 / 998 | 80849 | 2,5 × 10⁻⁷⁶ | −0,676 |
| SIM (yüksek) | 0,274 | 0,252 | −0,011 | 455 / 998 | 201605 | 1,7 × 10⁻⁷ | −0,191 |
| KL (düşük) | 11,06 | 7,11 | −3,63 | 787 / 998 | 63871 | 4,4 × 10⁻⁹² | −0,744 |

Eşleşmiş Wilcoxon işaretli sıra, çift yönlü. Kaynaklar: `results/analiz/ogrenci_benzerlik.csv` ve `results/analiz/g1_ogrenci_testleri.csv`; Colab `notebooks/05_analiz.ipynb` hücre 6 (2026-12-13).

**Yorum:**
- **Öğrenci de uzmana az benziyor:** Öğrencinin bakış haritası da uzmanın haritasına piksel bazında az benziyor (CC medyanı 0,088). Bu tek gözlemcide de uzman haritasına yüksek piksel benzerliği görülmedi.
- **CC ve SIM:** Model CC'de öğrencinin altında (medyan fark −0,119; röntgenlerin 259/998'inde model daha iyi). SIM'de ise öğrenciye çok yakın, biraz altında (medyan fark −0,011; 455/998).
- **KL:** Model öğrenciden daha düşük, yani KL'ye göre uzmana daha yakın (787/998). Olası açıklama: KL, karşılaştırılan haritanın sıfıra yakın olduğu yerlerde uzman haritasında yoğunluk varsa çok büyük ceza verir. Model haritası bütün görüntüye yayıldığı için bu cezadan kaçınır, seyrek bir harita ise cezalanır. Öğrenci haritasının seyrekliği ölçülmedi; bu açıklama doğrulanmış değildir.
- **Ölçütler çelişiyor:** CC ve SIM bir yönü, KL öbür yönü gösteriyor. Bu yüzden "model öğrenci kadar iyi" ya da "öğrenciden iyi" denemez.

`kacirilan` ve `dogru` gibi ek grup karşılaştırmaları S9 gelince eklenecek.

## 5. Tartışma

<K5-F'den sonra doldurulacak. Yazılırken: benzerlik "model doğru sebeple biliyor" diye klinik bir iddiaya çevrilmez; göz haritasından zaman yorumu yapılmaz.>

## 6. Sınırlılıklar

- **Tek uzman:** Her röntgen için tek bir uzman haritası vardır; uzmanlar arası değişkenlik ölçülemez. Öğrenci verisi de tek bir kişiye aittir; öğrenci kıyası bir grubu temsil etmez (V2).
- **Zamansız harita:** Göz haritası bakışın toplam yoğunluğudur. "Uzman önce şuraya baktı" gibi sıra yorumları yapılamaz. Bakış noktası olmadığı için nokta tabanlı ölçütler de kullanılamaz (V1).
- **Haritanın üretimi belgelenmemiş:** Tufts göz haritalarının nasıl üretildiği (örneğin bulanıklaştırma çekirdeğinin genişliği) belgelenmemiştir (`docs/TUFTS_VERI_YAPISI.md` §3). Geniş bir bulanıklaştırma, yoğunluğu kutu dışına taşırarak küçük dişlerde oranı düşürebilir.
- **Bağımsızlık:** Aynı röntgendeki dişler bağımsız değildir (D-14). Mann–Whitney bağımsızlık varsayar; bu yüzden her diş düzeyi sonuç görüntü düzeyinde küme bootstrap ile birlikte verilir.
- **Komşu dişler:** Diş kutuları örtüşebilir; aynı göz yoğunluğu birden çok dişin oranına girebilir. Oranlar diş başına yorumlanır, toplanmaz. Bir lezyonun birden çok dişe değmesi V6 ile sınırlandırıldı.
- **Dikkat haritası ≠ göz haritası:** EigenCAM, modelin bir katmanındaki etkinliğin özetidir; modelin "nereye baktığının" doğrudan ölçüsü değildir. Benzerlik iki haritanın aynı bölgeleri öne çıkarıp çıkarmadığını gösterir, nedensellik göstermez.
- **EigenCAM sınıfa ve tanıya özgü değil:** Harita, katman etkinliğinin ilk temel bileşenidir; belirli bir tanının gerekçesini göstermez. Bu yüzden H4'teki düşük benzerlik "model tanı koyarken uzmanın baktığı yere bakmıyor" diye okunamaz (§4.4). Tanıya özgü bir harita (ör. kutuya özgü Grad-CAM, isteğe bağlı K2-J paketi) üretilmedi (K2-J, K6 kararıyla ⏭️, 2026-12-13) ve önceden kayıtlı H4'e girmez.
- **Harita biçimi ve kenar etkisi:** EigenCAM haritası yaygın bir kenar ve doku haritası, uzman haritası ise birkaç yumuşak leke. Model haritalarında görüntü kenarı boyunca parlak bir şerit de var (EigenCAM kenar etkisi, K2'nin S10 notu). Piksel bazlı ölçütler (CC, SIM, KL) bu biçim farklarına duyarlıdır. Bunları düzelten bir duyarlılık analizi önceden kayıtlı değildir.
- **Dış testin kapsamı:** Tufts'ta çürük ve derin çürük etiketi yoktur; gruplar ekip kararına göre sınırlı tanıları içerir (`PROJECT_STATUS.md` §8 madde 10).
- **Yalnızca periapikal lezyon:** S9'daki `dogru`, `yanlis_alarm` ve `kacirilan` satırlarının hepsi periapikal lezyondur (`results/tufts/eslesme.csv`, `dentex_tani`), çünkü Tufts'ta DENTEX tanılarından yalnızca bu etiketlidir. K1'in Tufts hata analizinde de incelenen 6 yanlış alarm ve 6 kaçırılan örneğin hepsi periapikal sınıftadır (`rapor/bolumler/K1_veri.md`, `results/hata_analizi/secilen_ornekler.csv`). Bu yüzden göz analizi ve hata analizi bulguları çürük ve derin çürük sınıflarına genellenemez.
- **KL'deki ε:** Önceden kayıtlı değer veri görülmeden değiştirildi (§3.6); değişikliğin gerekçesi ve ölçümü test planında kayıtlıdır.

## 7. Kaynakça

- Bylinskii Z, Judd T, Oliva A, Torralba A, Durand F. What do different evaluation metrics tell us about saliency models? IEEE TPAMI 41(3), 2019: 740–757.
- Holm S. A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics 6(2), 1979: 65–70.
- Panetta K ve ark. Tufts Dental Database. IEEE JBHI 26(4), 2022: 1650–1659.
