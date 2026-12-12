# K5 — Doğru sebeple mi biliyor? (göz analizi) · sunum içeriği

> **TASLAK İSKELET (2026-12-12).** Şablon: `sunum/sunum_icerik_sablonu.md` · Slaytlar 11–12 · Süre 2 dk (varsayım, `sunum/README.md`).
> Sonuç cümleleri ve sayılar K5-F (18–20 Ara) tamamlanınca doldurulacak; bu sürümde **sonuç sayısı yoktur**. `< >` içindeki yerler henüz doldurulmadı. Teslim: 24 Aralık.

## Slayt 11: Uzman nereye baktı, model nereye baktı?
**Ana mesaj:** <K5-F'den sonra doldurulacak: H3 sonucunu tek cümlede, ör. "Uzman, modelin doğru tanı koyduğu dişlere yanlış alarm verdiği dişlerden … baktı" — yön ve büyüklük `testler.csv`'den>
- Ölçüt: diş bazında göz oranı = dişe düşen göz yoğunluğu / dişin alan payı; 1 = rastgele bakış
- <K5-F'den sonra doldurulacak: dört grupta medyan oran ve %95 GA (`goz_orani_gruplar.csv`)>
- Aynı röntgendeki dişler bağımsız değil: her sonuç röntgen düzeyinde küme bootstrap güven aralığıyla verildi

## Slayt 12: Modelin dikkat haritası uzmanın bakışına benziyor mu?
**Ana mesaj:** <K5-F'den sonra doldurulacak: H4 sonucunu tek cümlede; S10 gelmezse "dikkat haritası karşılaştırması yapılamadı, ana ölçüt göz oranı">
- Kıyas: model↔uzman ile bir-dışarıda ortalama harita↔uzman (CC, SIM, KL)
- <K5-F'den sonra doldurulacak: Holm düzeltmesinden sonra hangi testler anlamlı (`testler.csv`)>
- Testler sonuçlar görülmeden kaydedildi (`results/analiz/test_plani.md`, 7 Ara)

## Sayılar ve kaynakları
| Slayttaki sayı | CSV yolu | Satır / sütun | Veri seti, bölme, görüntü sayısı |
|---|---|---|---|
| <K5-F'den sonra> | `results/analiz/goz_orani_gruplar.csv` | <grup satırı / `medyan`, `ci95_alt`, `ci95_ust`> | Tufts (dış test, bölme yok), <görüntü sayısı K5-F'den sonra> |
| <K5-F'den sonra> | `results/analiz/testler.csv` | <`hipotez` = H3 / `p_holm`, `etki_buyuklugu`> | Tufts (dış test, bölme yok), <görüntü sayısı K5-F'den sonra> |
| <K5-F'den sonra> | `results/analiz/harita_benzerlik.csv` | <`olcut` / `model`, `ortalama_harita`, `fark`> | Tufts (dış test, bölme yok), <görüntü sayısı K5-F'den sonra> |

## Görseller (en çok 3)
| Dosya yolu (depo ya da Drive) | Ne gösteriyor | Hangi slayt | Tufts görseli içeriyor mu |
|---|---|---|---|
| `results/analiz/goz_orani_gruplar.png` (K5-F1'de üretilecek; şablonu `goz_orani_gruplar_sablon.png`) | Dört grupta uzman, ortalama ve merkez haritasıyla göz oranı (kutu grafiği) | 11 | hayır |
| <Drive: `<KOK>/outputs/sunum/K5/` altında, K5-F'den sonra karar verilecek; yoksa "yok"> | <ör. bir röntgende uzman göz haritası ile model dikkat haritası yan yana> | 12 | evet (D-17: depoya girmez, yalnızca Drive yolu; sunumda kullanımı ekip/danışman teyidine bağlı, `PROJECT_STATUS.md` §8 madde 8) |

## Sınırlılık (tek cümle)
Her röntgende tek bir uzmanın zaman bilgisi olmayan göz haritası var; bu yüzden sonuç "model ile uzman aynı bölgelere ağırlık veriyor mu" sorusunu cevaplar, uzmanın bakış sırasını ya da klinik doğruluğu göstermez.

## Atıf ve kaynak
- Panetta K ve ark. Tufts Dental Database. IEEE JBHI 26(4), 2022: 1650–1659.
- Bylinskii Z ve ark. What do different evaluation metrics tell us about saliency models? IEEE TPAMI 41(3), 2019: 740–757.
- Holm S. A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics 6(2), 1979: 65–70.

## Gelmesi muhtemel soru
Aynı röntgendeki dişler birbirinden bağımsız değilken Mann–Whitney nasıl kullanılabilir? — cevaplayacak: K5 (görüntü düzeyinde küme bootstrap güven aralığı; ikisi çelişirse yorum güven aralığına dayanır, test planı §3)
