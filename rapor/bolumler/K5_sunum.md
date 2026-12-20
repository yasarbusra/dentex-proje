# K5 — Doğru sebeple mi biliyor? (göz analizi) · sunum içeriği

> Şablon: `sunum/sunum_icerik_sablonu.md` · Slaytlar 11–12 · Süre 2 dk (varsayım, `sunum/README.md`) · Sürüm: 2026-12-20 (K6'nın 18 Aralık geri bildirimi).
> Bütün sayılar `results/analiz/` CSV'lerinden ve rapor bölümünden (`rapor/bolumler/K5_goz_analizi.md` §4) gelir. Teslim: 24 Aralık.

## Slayt 11: Uzman nereye baktı, model nereye tanı koydu?
**Ana mesaj:** Uzman, modelin doğru tanı koyduğu dişlere yanlış alarm verdiği dişlerden belirgin biçimde daha fazla baktı (medyan göz oranı 6,94'e karşı 2,06).
- Ölçüt: diş bazında göz oranı = dişe düşen uzman göz yoğunluğu / dişin alan payı; 1 = rastgele bakış
- Taban haritalarda (ortalama, merkez) dört grup birbirine yakın (1,56–2,14; betimsel): fark dişlerin konumundan gelmiyor
- Uzmanın en çok baktığı grup, modelin kaçırdığı periapikal lezyonlar (medyan 10,10; betimsel)

Kaynak: `results/analiz/testler.csv`, `results/analiz/goz_orani_gruplar.csv` · Tufts (dış test, 968 görüntü, 2189 diş; doğru ve yanlış alarm karşılaştırması: 87 görüntü, 30 doğru / 64 yanlış alarm diş; Holm p = 1,0 × 10⁻⁹; r = 0,80)

**Konuşmacı notu (~1 dk):** "Son soru şuydu: model doğru sebeple mi biliyor? Tufts'ta her röntgen için uzmanın göz haritası var. Modelin işaret ettiği her dişe uzmanın ne kadar baktığını ölçtük; 1 rastgele bakış demek. Model haklıyken uzman o dişe medyan olarak yaklaşık 7 kat, yanlış alarmda yaklaşık 2 kat bakmış. Aynı ölçümü uzmanın genel bakış alışkanlığıyla yaptığımızda gruplar birbirine çok yakın çıkıyor; yani farkı dişlerin konumu değil, uzmanın o röntgendeki gerçek bakışı yaratıyor. İlginç bir not: uzmanın en çok baktığı dişler, modelin kaçırdığı lezyonlar."

## Slayt 12: Modelin dikkat haritası uzmanın bakışına benziyor mu?
**Ana mesaj:** Kutu düzeyinde evet, piksel düzeyinde hayır: uzman modelin tanı koyduğu dişlere genel alışkanlığından fazla bakıyor, ama EigenCAM dikkat haritası uzman göz haritasına ortalama haritadan bile az benziyor.
- Modelin tanı koyduğu dişlere uzman, genel alışkanlığından fazla bakıyor (röntgen başına medyan fark +2,28; Holm p = 8,0 × 10⁻⁹; r = 0,71)
- H4: dikkat haritası ↔ uzman CC −0,03, ortalama harita ↔ uzman 0,46; üç ölçütte de (CC, SIM, KL) model daha az benziyor (Holm p < 10⁻¹⁶³)
- Olası açıklama (sınanmadı): EigenCAM sınıfa ve tanıya özgü değil; yaygın kenar-doku haritası ve kenar şeridi

| Uzman göz haritasına benzerlik (medyan) | Model dikkat haritası | Ortalama harita |
|---|---|---|
| CC (yüksek = daha benzer) | −0,03 | 0,46 |
| SIM (yüksek = daha benzer) | 0,25 | 0,51 |
| KL (düşük = daha benzer) | 7,11 | 0,80 |

Tablo kaynağı: `results/analiz/harita_benzerlik.csv` (`model` ve `ortalama_harita` sütunlarının ölçüt başına medyanı) · Tufts (dış test, 1000 görüntü)

Kaynak: `results/analiz/testler.csv`, `results/analiz/testler_ayrinti.csv`, `results/analiz/harita_benzerlik.csv` · Tufts (dış test; dikkat haritası: 1000 görüntü; tanı konan dişler: 87 görüntü, 94 diş)

**Konuşmacı notu (~1 dk):** "İkinci soru: modelin dikkat haritası uzmanın bakışına benziyor mu? Burada iki farklı cevap çıktı. Modelin kutusuna bakınca uyum var: uzman, modelin tanı koyduğu dişlere genel alışkanlığından fazla bakıyor. Ama EigenCAM haritasıyla piksel piksel karşılaştırınca benzerlik çok düşük, ortalama haritadan bile düşük. Olası bir açıklama, EigenCAM'in tanıya özgü olmaması: modelin genel olarak neye tepki verdiğini gösteriyor, belirli bir tanının gerekçesini değil. Ama düşük benzerliğin ne kadarının yöntemden, ne kadarının modelden geldiğini sınamadık. Bir sonraki adım tanıya özgü bir yöntem, ör. kutuya özgü Grad-CAM. Testlerin hepsini sonuçları görmeden kaydettik."

## Sayılar ve kaynakları
| Slayttaki sayı | CSV yolu | Satır / sütun | Veri seti, bölme, görüntü sayısı |
|---|---|---|---|
| 6,94; 2,06; 10,10 (medyan göz oranı) | `results/analiz/goz_orani_gruplar.csv` | `harita = uzman`; `dogru`, `yanlis_alarm`, `kacirilan` / `medyan` | Tufts (dış test, bölme yok), 968 görüntü, 2189 diş |
| 1,56–2,14 (taban haritalar) | `results/analiz/goz_orani_gruplar.csv` | `harita = ortalama`, `merkez` / `medyan` | Tufts (dış test, bölme yok), 968 görüntü |
| H3: p (Holm) 1,0 × 10⁻⁹; r = 0,80 | `results/analiz/testler.csv` | `hipotez = H3` / `p_holm`, `etki_buyuklugu` | Tufts, 87 görüntü, 30 + 64 diş |
| H4-dis: +2,28 (görüntü medyanı); p (Holm) 8,0 × 10⁻⁹; r = 0,71 | `results/analiz/testler.csv`, `testler_ayrinti.csv` | `hipotez = H4-dis` / `p_holm`, `etki_buyuklugu`, `medyan_fark` | Tufts, 87 görüntü, 94 diş |
| CC −0,03 / 0,46; SIM 0,25 / 0,51; KL 7,11 / 0,80 (model / ortalama harita) | `results/analiz/harita_benzerlik.csv` | `olcut = cc`, `sim`, `kl` / `model` ve `ortalama_harita` sütunlarının medyanı | Tufts (dış test, bölme yok), 1000 görüntü |
| Holm p < 10⁻¹⁶³ | `results/analiz/testler.csv` | `hipotez = H4-CC`, `H4-SIM`, `H4-KL` / `p_holm` | Tufts, 1000 görüntü |

## Görseller (en çok 3)
| Dosya yolu (depo ya da Drive) | Ne gösteriyor | Hangi slayt | Tufts görseli içeriyor mu |
|---|---|---|---|
| `results/analiz/goz_orani_gruplar.png` | Dört grupta uzman, ortalama ve merkez haritasıyla göz oranı (kutu grafiği) | 11 | hayır |
| yok | Slayt 12'de görsel yok (D-17, lisans); CC, SIM ve KL medyanları slayt metnindeki tabloda | 12 | hayır |

## Sınırlılık (tek cümle)
Her röntgende tek bir uzmanın zaman bilgisi olmayan göz haritası var ve bütün bulgular periapikal lezyon; bu yüzden sonuç "model ile uzman aynı bölgelere ağırlık veriyor mu" sorusunu cevaplar, bakış sırasını, klinik doğruluğu ya da çürük sınıflarını göstermez.

## Atıf ve kaynak
- Panetta K ve ark. Tufts Dental Database. IEEE JBHI 26(4), 2022: 1650–1659.
- Bylinskii Z ve ark. What do different evaluation metrics tell us about saliency models? IEEE TPAMI 41(3), 2019: 740–757.
- Muhammad MB, Yeasin M. Eigen-CAM: Class activation map using principal components. IJCNN 2020: 1–7.
- Holm S. A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics 6(2), 1979: 65–70.

## Gelmesi muhtemel sorular ve cevapları (K5)
1. **Model dikkat haritası uzmanın bakışına neden benzemiyor?** Nedenini sınamadık; olası açıklama yöntemin kendisi. EigenCAM, katman etkinliğinin ilk temel bileşenidir; sınıfa ve tanıya özgü değildir. Görüntüye yayılmış bir kenar-doku haritası ve kenarlarda parlak bir şerit üretiyor; uzmanın göz haritası ise birkaç yumuşak leke. Piksel bazlı ölçütler bu biçim farkına çok duyarlı. Hizalama hatası değil: 5 röntgende gözle kontrol ettik, harita anatomiyle hizalı. Ayrıca tek öğrencinin göz haritası da uzmana az benziyor (CC 0,088). Kaynak: `results/analiz/h4_benzerlik_testleri.csv`, `results/analiz/ogrenci_benzerlik.csv` (CC 0,088), rapor §4.4, §4.8.
2. **Dişler bağımsız değilken Mann–Whitney nasıl kullanıldı?** Bunu önceden planladık (D-14). Mann–Whitney'in yanında röntgenleri yeniden örnekleyen küme bootstrap güven aralığı verdik; ikisi çelişirse yoruma güven aralığını esas alacaktık. Çelişmedi: H3'te fark 4,87, %95 GA [3,07; 6,78], sıfırı içermiyor. Kaynak: `results/analiz/test_plani.md` §3, `testler_ayrinti.csv`.
3. **Göz haritasından bakış sırası ya da süresi çıkarılabilir mi?** Hayır. Tufts göz haritası bakışın toplam yoğunluğu; zaman ve bakış noktası bilgisi yok. Bu yüzden NSS ve AUC gibi nokta tabanlı ölçütleri de kullanmadık. Kaynak: `docs/TUFTS_VERI_YAPISI.md` §3.
4. **Doğru dişlerde zaten lezyon var; uzmanın oraya bakması doğal değil mi?** Evet, ve bunu açıkça yazdık. Model olmadan yaptığımız kontrolde uzman lezyonlu dişe sağlam dişin yaklaşık 6 katı bakıyor. H3 "model uzmanla aynı gerekçeyle karar veriyor" demiyor; "modelin doğru bulguları uzmanın dikkatinin yoğunlaştığı yerlerde" diyor. Kaynak: rapor §4.3, §4.7; `dentex_proje/outputs/K5/C2_prova.csv` (Drive, depoda değil; 9,68 / 1,51 ≈ 6,4).
