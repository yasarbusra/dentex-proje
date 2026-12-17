# K4 — Başka hastanede çalışıyor mu? (Tufts dış test) · sunum içeriği

> Şablon: `sunum/sunum_icerik_sablonu.md` · Slaytlar 9–10 · Süre 2 dk (varsayım, `sunum/README.md`) · Sürüm: 2026-12-18.
> DENTEX testi dışındaki sayılar **Tufts Dental Database (1000 röntgen)** sonuçlarıdır; model ve eşikler DENTEX'te donduruldu, Tufts'ta yeniden eğitim ya da ayar yok.
> DENTEX sayıları K6'nın tek seferlik nihai testindendir (K6-F3, 15 Aralık 2026, 164 görüntü).

## Slayt 9: Başka bir kurumun röntgenlerinde periapikal lezyon
**Ana mesaj:** Model periapikal lezyonların iki veri setinde de yalnızca yaklaşık beşte birini yakaladı; Tufts'ta belirgin bir düşüş görülmedi.
- Duyarlılık: DENTEX test 12 / 53 = 0,226 (164 görüntü), Tufts 46 / 217 = 0,212 (1000 görüntü); ikisinde de aynı "değiyor" kuralı
- Fark 0,014 (%95 güven aralığı −0,095 – 0,152): aralık geniş, "düşüş yok" diye kesin konuşulamaz
- Tufts'ta katı ölçütle (bulgu lezyonun asıl dişinde) 30 / 217 = 0,138; yanlış alarm ana ölçüt değil, çünkü Tufts uzmanı her lezyonu işaretlemiş olmayabilir

## Slayt 10: Numaralandırma güçlü, periapikal lezyon zayıf
**Ana mesaj:** Model Tufts'ta bulduğu dişleri yüksek doğrulukla numaralandırıyor; periapikal lezyondaki zayıflık ise Tufts'a özgü değil.
- Bulunan kalıcı dişlerin %91,5'i doğru FDI numarasını aldı (20.495 / 22.408 diş, Tufts, 968 görüntü)
- Lezyonlu gömülü diş (keşif) 40 / 48; çürük ve derin çürük Tufts'ta etiketli olmadığı için değerlendirilemez
- Rastgele seçilen 5 kaçırılan lezyonun hiçbiri sağlam bir dişin kök ucunda tipik, sınırları belirgin bir radyolüsensi değil (gözle inceleme, keşif)

## DENTEX → Tufts karşılaştırma tablosu (K4-E3)

| Tanı | DENTEX test duyarlılığı | Tufts duyarlılığı | Fark (DENTEX − Tufts) | Kaynak |
|---|---|---|---|---|
| periapikal lezyon | 0,226 (12 / 53; %95 GA 0,135 – 0,355) | 0,212 (46 / 217; %95 GA 0,163 – 0,271) | 0,014 (%95 GA −0,095 – 0,152) | `results/tufts/dusus.csv` |

İki veri setinde de "değiyor" kuralı (aynı tanı, güven ≥ 0,35, en az bir piksel kesişme) kullanıldı; ölçüt test sonucundan önce belirlendi (`rapor/bolumler/K4_tufts.md` §8.2). DENTEX'te bu kural, komşu diş kutuları birbirine bindiği için cömert olabilir.

## Sayılar ve kaynakları
| Slayttaki sayı | CSV yolu | Satır / sütun | Veri seti, bölme, görüntü sayısı |
|---|---|---|---|
| 12 / 53 = 0,226 | `results/dentex_test/sonuclar.csv` | `son_islemli`, `DuyarlilikDegiyor`, periapikal lezyon / `dogru`, `toplam`, `deger` (0.2264) | DENTEX test, 164 görüntü |
| Fark 0,014 (−0,095 – 0,152) ve güven aralıkları | `results/tufts/dusus.csv` | `karsilastirma` = ana / `fark`, `fark_ga_alt`, `fark_ga_ust`, `*_ga_*` | DENTEX test, 164 görüntü; Tufts, 1000 röntgen |
| 46 / 217 = 0,212 | `results/tufts/duyarlilik.csv` | `dentex_tani` = periapikal lezyon / `yakalanan`, `gercek_bulgu`, `duyarlilik` | Tufts (dış test), 1000 röntgen |
| 30 / 217 = 0,138 | `results/tufts/duyarlilik_kati.csv` | `dentex_tani` = periapikal lezyon / `yakalanan`, `gercek_bulgu`, `duyarlilik` (0.1382) | Tufts (dış test), 1000 röntgen |
| 40 / 48 | `results/tufts/kesif_duyarlilik.csv` | `dentex_tani` = gömülü diş / `yakalanan`, `gercek_bulgu` | Tufts (dış test, keşif), 1000 röntgen |
| %91,5 (20.495 / 22.408) | `results/tufts/numara_dogrulugu.csv` | `model_fdi` dolu satırlar (22.408) içinde `dogru` = 1 olanlar (20.495) | Tufts (dış test), kalıcı dişi olan 968 röntgen (`goruntu` sütunundaki farklı değerler) |
| 5 kaçırılan lezyon | `results/tufts/eslesme.csv` | `grup` = kacirilan (171 satır) içinden `random.Random(42).sample(..., 5)` | Tufts (dış test); inceleme `rapor/bolumler/K4_tufts.md` §8.1 |

## Görseller (en çok 3)
| Dosya yolu (depo ya da Drive) | Ne gösteriyor | Hangi slayt | Tufts görseli içeriyor mu |
|---|---|---|---|
| `<KOK>/outputs/sunum/K4/kacirilan_ornekler/` (5 PNG; mor = uzman lezyon sınırı, beyaz = lezyonun dişi, yeşil = modelin aynı röntgende yakaladığı başka bir lezyon) | Seed 42 ile seçilen 5 kaçırılan periapikal lezyon: tam röntgen ve büyütülmüş bölge | 10 | evet; sunumda gösterilmesi `PROJECT_STATUS.md` §8 madde 8'deki izin teyidine bağlı |

### Görselsiz sürüm (izin netleşmezse)
Slayt 10'daki Tufts görselinin yerine aşağıdaki tablo konur. Slayt 9 ve iki slaydın metni aynı kalır; tabloda Tufts görüntüsü yoktur.

| Tufts'ta ölçülen | Sonuç |
|---|---|
| Diş numarası doğru (bulunan kalıcı dişlerde) | %91,5 (20.495 / 22.408) |
| Periapikal lezyon yakalandı | %21,2 (46 / 217); DENTEX testinde %22,6 (12 / 53) |
| Periapikal lezyon doğru dişte yakalandı (katı ölçüt) | %13,8 (30 / 217) |

Kaynaklar yukarıdaki "Sayılar ve kaynakları" tablosundadır.

## Sınırlılık (tek cümle)
Tufts'ta yalnızca periapikal lezyon karşılaştırılabiliyor (hata analizi de yalnızca bu sınıfı kapsıyor, çürüğe genellenemez) ve DENTEX testinde yalnızca 53 periapikal lezyon var, bu yüzden küçük ya da orta büyüklükte bir düşüş dışlanamıyor.

## Atıf ve kaynak
- Panetta K., Rajendran R., Ramesh A., Rao S. P., Agaian S. Tufts Dental Database: A Multimodal Panoramic X-Ray Dataset for Benchmarking Diagnostic Systems. *IEEE Journal of Biomedical and Health Informatics*, 26(4):1650–1659, 2022.
- Hamamci I. E. ve ark. DENTEX: An Abnormal Tooth Detection with Dental Enumeration and Diagnosis Benchmark for Panoramic X-rays. arXiv:2305.19112, 2023.

## Gelmesi muhtemel soru
Eşiği Tufts'ta düşürseydiniz daha çok lezyon yakalanmaz mıydı? — cevaplayacak: K4 (eşik DENTEX doğrulama setinde seçilip donduruldu; Tufts sonucuna bakarak değiştirmek test setinde ayar yapmak olur ve dış testi geçersiz kılar. Model periapikal lezyonu 1000 röntgenin yalnızca 104'ünde bildirdi, gözle incelenen kaçırılan örnekler de tipik görünümde değil; `rapor/bolumler/K4_tufts.md` §8.1, §9)
