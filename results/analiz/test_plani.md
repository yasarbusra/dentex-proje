# Önceden kayıtlı test planı (K5-D1)

> Sahibi: K5 · Yazıldığı tarih: 2026-12-07 · Branch: `k5/istatistik`
> Bu dosya **gerçek model çıktıları görülmeden** commit'lendi: S9 (`eslesme.csv`, model koşusu 15–18 Ara) ve S10 (dikkat haritaları, 18 Ara) henüz üretilmedi. Yazılırken bilinen tek sonuç, K4'ün **modelsiz** ön denemesi (`docs/TUFTS_VERI_YAPISI.md` §11.4, §11.6: Tufts maskeleriyle lezyonlu diş ve sağlam diş karşılaştırması) idi; bu deneme hipotez testi değildir.
> Bu plandan her sapma `results/analiz/testler.csv` dosyasında ayrı bir sütunda ve rapor bölümünde gerekçesiyle yazılır (K5-F5).

## 1. Genel kurallar

| Konu | Karar |
|---|---|
| Anlamlılık düzeyi | α = 0.05 |
| Yön | Bütün doğrulayıcı testler **çift yönlü**; etkinin yönü ayrıca raporlanır |
| Çoklu test | Doğrulayıcı aileye (§3) Holm düzeltmesi; `testler.csv`'de her satırda `p_ham` ve `p_holm` |
| Bağımsızlık (D-14) | Aynı röntgendeki dişler bağımsız sayılmaz. Her diş düzeyi sonucun yanında **görüntü düzeyinde küme bootstrap** güven aralığı verilir |
| Bootstrap | Görüntüler yerine koyarak yeniden örneklenir; 1000 tekrar; `seed=42`; yüzdelik %95 güven aralığı |
| Etki büyüklüğü | Mann–Whitney: rank-biserial r · Wilcoxon: medyan fark (+ eşleşmiş rank-biserial r) |
| Tekrarlanabilirlik | Bütün rastgelelik `seed=42`; aynı girdiyle iki koşu birebir aynı sonucu verir |
| Göz oranı | `goz_orani(harita, kutu)` (`results/analiz/goz_orani_tanimi.md`) |
| Harita ölçütleri | CC, SIM, KL (G = uzman, M = model ya da taban; KL'de ε = 2.2e-16, makine epsilonu; ilk kayıtta 1e-7 idi, veri görülmeden değiştirildi → §6). Haritaların toplamı 1 |
| Taban haritalar | Bir-dışarıda ortalama uzman haritası ve merkez haritası (`sigma_orani=0.25`), `src/analysis/taban.py` |

## 2. Önceden kayıtlı veri kararları

Bu kararlar `docs/BULGULAR.md`'deki K4 → K5 bulgularına (2026-12-01) verilen cevaplardır.

| # | Konu | Karar | Gerekçe |
|---|---|---|---|
| V1 | Bakış noktası yok (§11.5) | NSS ve AUC-Judd hesaplanmaz; K5-E3 ⏭️ (K6 işaretler). Yalnızca CC, SIM, KL kullanılır | Veride bakış noktası yok; haritadan nokta üretmek savunulamaz |
| V2 | Tek öğrenci (§10.4, §11.9) | K5-G yapılır. Sonuç "tek bir gözlemcinin uzmanla uyumu" olarak raporlanır, "insan tavanı" denmez; "tek gözlemci" raporda sınırlılık olarak yazılır. K5-G **keşif** analizidir, doğrulayıcı aileye girmez | Veri hazır; tek kişi bir grubu temsil etmez |
| V3 | Boş göz haritası (`BosGozHaritasi`) | Hata yakalanır, görüntü o analizden dışlanır, dışlanan sayı raporlanır. Yerine düzgün ya da başka bir harita konmaz. Gerçek veride yalnızca 2 öğrenci haritasında görülür; uzman analizi etkilenmez | Boş haritayı doldurmak veri uydurmak olur |
| V4 | Görüntü 449 (§10.5) | Görüntü numarasına göre dışlama **yapılmaz**. Dışlamalar yalnızca bu plandaki genel kurallarla yapılır (V7). 449'daki lezyonlar çene eklemindedir, "Non-Odontogenic" kategorisindedir ve hiçbir diş kutusuna değmez; bu kurallarla diş bazlı gruplara girmemesi beklenir. K5-C/F'de bu sayılarak doğrulanır | Sonuca bakarak tek görüntü çıkarmak seçim yanlılığı yaratır |
| V5 | Düşük harita değerleri (§11.4) | **Ham** göz haritası kullanılır, eşikleme veya kırpma yapılmaz. Raporda tek cümle: "5'in altındaki değerleri sıfırlamak sonucu değiştirmedi (sıra korelasyonu 0,9998, K4 ölçümü)" | Sonucu değiştirmiyor; keyfi bir eşik eklemez |
| V6 | Bir lezyon birden çok dişe değiyor (§11.7) | **Ana analiz:** `dogru` grubuna lezyon başına yalnızca **en çok örtüştüğü diş** girer (S9'a önerilen isteğe bağlı `en_cok_ortusen` sütunu; K4 ekler, K6 onaylar). Lezyonun değdiği bütün dişleri alan "gevşek" ek analiz **zorunlu değildir**; zaman kalırsa keşif analizi olarak eklenir | Aynı lezyonu 2–4 kez saymak grubu şişirir ve bağımlılığı artırır |
| V7 | Genel dışlamalar | (a) `kaynak=model` ve `dis_fdi` boş satırlar diş bazlı orana alınmaz (D-20). (b) Görüntü dışında kalan kutu (`goz_orani` → `nan`) alınmaz. (c) Hiçbir diş kutusuna değmeyen lezyonlar diş bazlı analize girmez (§11.7'de 200 görüntüden 8'i). Her dışlamanın sayısı grup başına raporlanır | Kurallar sonuçtan bağımsız ve önceden belli |

**V6 için yedek kural:** K5-F başladığında (18 Ara) S9'da `en_cok_ortusen` sütunu yoksa, K5 bunu `docs/BULGULAR.md`'ye K4'e yazar ve H3'ü sütun gelene kadar bekletir. Süre yetmezse H3 gevşek tanımla koşulur ve `testler.csv`'de **plan sapması** olarak işaretlenir.

## 3. Doğrulayıcı aile (Holm düzeltmesi bu 5 teste uygulanır)

| Kimlik | Hipotez (sıfır hipotezi H0) | Veri / birim | Test | Çıktı |
|---|---|---|---|---|
| **H3** | Uzman göz oranı `dogru` ve `yanlis_alarm` gruplarında aynı dağılımdan gelir | S9 + S8; birim diş (`oran_uzman`) | Mann–Whitney U, çift yönlü (proje belgesindeki test) + grup medyan farkı için görüntü düzeyinde küme bootstrap %95 GA. İkisi çelişirse (p < 0.05 ama GA 0'ı içeriyor, ya da tersi) raporda açıkça yazılır ve yorum GA'ya dayanır | `testler.csv`, `goz_orani_gruplar.csv` |
| **H4-CC** | Model dikkat haritasının uzman haritasına benzerliği (CC), bir-dışarıda ortalama haritanın uzman haritasına benzerliğiyle aynıdır | S10 + S8; birim görüntü | Wilcoxon işaretli sıra, eşleşmiş (model↔uzman vs ortalama↔uzman), çift yönlü | `testler.csv`, `harita_benzerlik.csv` |
| **H4-SIM** | Aynısı, SIM ile | aynı | aynı | aynı |
| **H4-KL** | Aynısı, KL ile (düşük = daha benzer) | aynı | aynı | aynı |
| **H4-dis** | Modelin tanı koyduğu dişlerde uzman göz oranı, ortalama haritanın aynı kutudaki oranıyla aynıdır | S9 (`kaynak=model`, `dogru` + `yanlis_alarm`) + S8; birim görüntü | Her görüntüde `oran_uzman − oran_ortalama` farklarının medyanı alınır; bu görüntü medyanları üzerinde tek örneklem Wilcoxon (0'a karşı), çift yönlü + diş düzeyi medyan fark için küme bootstrap %95 GA (D-14, K5-F4) | `testler.csv` |

- `harita_benzerlik.csv`'deki `fark` sütunu = model − ortalama_harita (KL için negatif fark, modelin daha benzer olduğu anlamına gelir).
- **S10 gelmezse** (K2-I gecikmesi): H4-CC/SIM/KL "yapılamadı (ikincil)" olarak raporlanır ve aileden çıkar; Holm koşulan testlere uygulanır. Ana ölçüt (H3, H4-dis) etkilenmez (D-10).
- Model dikkat haritaları K1'in sabitlediği `model.15` katmanından gelir (`results/dikkat/katman_secimi.md`); katman sonuca bakılarak değiştirilmez.

## 4. Betimsel ve keşif analizleri (Holm ailesine girmez, p değeri "keşif" etiketiyle verilir)

1. **Dört grup tablosu** (`goz_orani_gruplar.csv`, S12): `dogru`, `yanlis_alarm`, `kacirilan`, `saglikli_rastgele` için n, medyan, ortalama ve küme bootstrap %95 GA; uzman, ortalama ve merkez haritasıyla ayrı ayrı.
2. **Merkez haritası:** H4 karşılaştırmaları merkez haritasıyla da raporlanır (model↔uzman vs merkez↔uzman).
3. **Mann–Whitney'nin diş düzeyi varyantları** (ör. `kacirilan` vs `dogru`): yalnızca ek bilgi.
4. **K5-C2 provası** (Tufts maskesine değen diş vs rastgele sağlam diş, model yok): akıl sağlığı kontrolü; rapora hipotez testi olarak girmez.
5. **K5-G** (V2): öğrenci↔uzman ile model↔uzman CC/SIM/KL kıyası, betimsel + keşif Wilcoxon.
6. **V6 gevşek tanım:** Zaman kalırsa, H3'ün lezyonun değdiği bütün dişlerle tekrarı.

## 5. Bu planla yapılmayacaklar

- Test, eşik, katman veya grup tanımı sonuçlara bakılarak değiştirilmez; değişirse sapma olarak yazılır.
- Göz haritasından zaman yorumu yapılmaz ("uzman önce şuraya baktı" denmez).
- Dikkat haritası göz haritasıyla aynı şey sayılmaz; benzerlik "model doğru sebeple biliyor" diye klinik iddiaya çevrilmez.

## 6. Veri görülmeden yapılan değişiklikler

İlk kayıt `5c6765f` (2026-12-07). Aşağıdaki değişiklikler S9 ve S10 üretilmeden, yalnızca sentetik verilerle yapılan ölçümlere dayanarak yapıldı. Plan sapması değildir; rapor bölümünde (K5-H1) yöntem kısmında belirtilir.

| Tarih | Ne değişti | Eski → yeni | Gerekçe ve kanıt |
|---|---|---|---|
| 2026-12-12 | KL'deki ε | 1e-7 → 2.2e-16 (`np.finfo(float).eps`) | Tufts haritası 1615 × 840 ve toplamı 1, yani ortalama piksel değeri ≈ 7.4e-7; ε = 1e-7 bununla aynı büyüklükte. Sentetik haritalarla ölçüm (K5-E1): ε = 1e-7 iken KL(G, G) = −0.10 ile −0.13 arası (sıfır olmalı); bir merkez haritasına karşı KL 2.48 yerine 1.40, daha geniş olanda 1.04 yerine 0.82. Sıkışma haritanın odaklılığına bağlı olduğu için H4-KL'de model ile ortalama harita farklı etkilenebilirdi. 2.2e-16, Bylinskii ve ark.'nın özgün kodundaki değer; bununla KL(G, G) = 0. Test: `tests/test_analiz_benzerlik.py::test_kl_epsilon_makine_epsilonu_ve_tufts_boyutunda_kl_sifir` |

### 6.1 Sonuç görülmeden yapılan uygulama ayrıntıları

S9 sürüm 2 (`results/tufts/eslesme.csv`, K4 PR #64, 2026-12-13) görüldükten sonra, ama gerçek göz haritalarıyla hiçbir göz oranı ya da test sonucu üretilmeden yazıldı. Planın kurallarını değiştirmez; V6'nın nasıl uygulandığını netleştirir. Plan sapması değildir.

| Tarih | Konu | Ayrıntı | Gerekçe ve kanıt |
|---|---|---|---|
| 2026-12-13 | Aynı kutu tekrarı (V6'nın genellemesi), **tüm gruplar** | Her grupta (`dogru`, `yanlis_alarm`, `kacirilan`, `saglikli_rastgele`) aynı görüntüde **aynı kutuya** düşen birden çok dahil satır teke indirilir: en yüksek `guven`li satır kalır (güveni olmayan gruplarda ve eşitlikte tablodaki ilk satır), ötekiler `ayni_kutu_tekrari` nedeniyle dışlanır ve sayısı grup başına raporlanır. Farklı gruplardaki aynı kutu birbirini etkilemez. Diğer dışlamalardan (V6, V7) sonra uygulanır | Aynı diş kutusunun bir grupta birden çok kez sayılması o dişin göz oranını gruba birden çok kez sokar ve grubu şişirir (V6'nın gerekçesiyle aynı). S9 sürüm 2'de görüntü 784'te üç model bulgusu aynı 36 kutusunda ve üçü de `en_cok_ortusen=True`. Sayılar (S9 sürüm 2, göz oranı hesaplanmadan, kuru koşu): `dogru` 2, `yanlis_alarm` 1, `kacirilan` 0, `saglikli_rastgele` 0 satır dışlanır. Sonra `dogru` 30 satır (katı ölçütte yakalanan 30 lezyonla aynı sayı), `yanlis_alarm` 64. İlk sürüm (aynı gün, yalnız `dogru`) sonuç görülmeden tüm gruplara genişletildi. Kod `src/analysis/s9_analiz.py` `tekrarlari_ayikla`; testler `tests/test_analiz_s9_analiz.py::test_ayni_kutu_tekrari_teke_iner_en_yuksek_guven_kalir`, `test_tekrar_ayiklama_butun_gruplarda`, `test_farkli_gruplarda_ayni_kutu_ayiklanmaz` |

## 7. Sonuç görüldükten sonra eklenen keşif analizi: H4 kenar maskesi ve yumuşatma (D-25)

> **Bu bölüm H4 sonucu (K5-F3, `results/analiz/harita_benzerlik.csv`) görüldükten sonra eklendi.** Önceden kayıtlı değildir; yalnızca **keşif** analizidir. Holm ailesine girmez, p değerleri "keşif" etiketiyle verilir. H4-CC/SIM/KL'nin önceden kayıtlı sonucu ve yorumu değişmez. Ayarlar analiz kodu yazılmadan ve çalıştırılmadan sabitlendi (2026-12-13); sonuca bakılarak değiştirilmez.

> **Durum (2026-12-20):** Analiz yapılmadı (isteğe bağlıydı, K6 kararıyla bırakıldı). K6'nın kararı, analizin 20 Aralık'a yetişmezse bırakılmasını öngörüyordu; K5 bu kurala göre 2026-12-20 tarihinde bıraktı. Analiz kodu yazılmadı, hiçbir sonuç üretilmedi; aşağıdaki çıktı dosyaları yoktur. Ayarlar kayıt için olduğu gibi duruyor.

**Soru:** Model haritasının uzman haritasına düşük benzerliği ne ölçüde görüntü kenarı boyunca uzanan parlak şeritten (EigenCAM kenar etkisi, K2'nin S10 notu; K1 ve K2'nin görüşü `docs/BULGULAR.md` 2026-12-13) ve iki haritanın biçim farkından (yaygın kenar ve doku haritası ile birkaç yumuşak leke) kaynaklanıyor?

**Karar:** K6, D-25 (`PROJECT_STATUS.md` §5; `docs/BULGULAR.md` 2026-12-13 K6 → K5). Son tarih **20 Aralık**; yetişmezse yapılmaz ve rapor bölümünde "yapılmadı" diye yazılır. H1 ve ana analizler önceliklidir.

| Ayar | Değer (sabit) |
|---|---|
| (a) Kenar maskesi | Her kenardan genişliğin ve yüksekliğin %5'i sıfırlanır. Piksel sayısı `round(0,05 × W)` (sol ve sağ) ve `round(0,05 × H)` (üst ve alt); Tufts 1615 × 840 için 81 ve 42 piksel. Maske **dört haritaya da** (uzman, model, bir-dışarıda ortalama, merkez) uygulanır; her harita sonra yeniden toplamı 1'e normalize edilir |
| (b) Kenar maskesi + yumuşatma | (a)'ya ek olarak **yalnızca model haritası** Gauss ile yumuşatılır: σ = `0,02 × W` piksel (Tufts'ta 32,3), iki eksende aynı. Sıra: model haritası maskelenir → yumuşatılır (`scipy.ndimage.gaussian_filter`, kenar dışı sıfır: `mode="constant"`, `cval=0`) → yumuşatmanın kenara taşırdığı kütle sıfırlanmak için maske yeniden uygulanır → toplam 1'e normalize edilir. Uzman, ortalama ve merkez haritası (a)'daki gibidir |
| Ölçütler | CC, SIM, KL; §1'deki tanımlar ve ε = 2.2e-16 aynen |
| Karşılaştırma | §3'teki H4 ile aynı: her röntgende model↔uzman ile ortalama↔uzman, eşleşmiş çift yönlü Wilcoxon (+ medyan fark, eşleşmiş rank-biserial r); merkez haritasıyla aynı kıyas da verilir. Birim görüntü |
| Görüntüler | K5-F3'e giren 1000 röntgenin hepsi. Maskeden sonra toplamı 0 olan harita olursa o görüntü dışlanır ve sayılır (V3'teki gibi yerine harita konmaz) |
| Çıktılar | (a) `results/analiz/h4_ek_kenar_maskeli.csv`, (b) `results/analiz/h4_ek_kenar_maskeli_yumusak.csv`; sütunlar `harita_benzerlik.csv` ile aynı (`goruntu, olcut, model, ortalama_harita, merkez_harita, fark`). Testler `results/analiz/h4_ek_testleri.csv` (`aile = kesif`). Yalnızca sayı (D-17); maskeli ya da yumuşatılmış harita görseli depoya girmez |
| Yorum | Betimsel: (a) ve (b)'de model ile ortalama harita arasındaki farkın H4'e göre ne kadar küçüldüğü. Fark kapanmazsa kenar şeridi ve biçim farkı düşük benzerliği tek başına açıklamaz; kapanırsa bunun keşif bulgusu olduğu, H4'ün önceden kayıtlı sonucunu değiştirmediği yazılır |
