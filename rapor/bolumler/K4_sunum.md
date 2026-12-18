# K4 — Başka hastanede çalışıyor mu? (Tufts dış test) · sunum içeriği

> Şablon: `sunum/sunum_icerik_sablonu.md` · Slaytlar 9–10 · Süre 2 dk (varsayım, `sunum/README.md`) · Sürüm: 2026-12-19 (K6'nın 18 Aralık geri bildirimi uygulandı).
> DENTEX testi dışındaki sayılar **Tufts Dental Database (1000 röntgen)** sonuçlarıdır; model ve eşikler DENTEX'te donduruldu, Tufts'ta yeniden eğitim ya da ayar yok.
> DENTEX sayıları K6'nın tek seferlik nihai testindendir (K6-F3, 15 Aralık 2026, 164 görüntü).

## Slayt 9: Başka bir kurumun röntgenlerinde periapikal lezyon
**Ana mesaj:** Model periapikal lezyonların iki veri setinde de yalnızca yaklaşık beşte birini yakaladı; Tufts'ta belirgin bir düşüş görülmedi.
- Duyarlılık: DENTEX test 12 / 53 = 0,226 (164 görüntü), Tufts 46 / 217 = 0,212 (1000 görüntü); ikisinde de aynı "değiyor" kuralı
- Fark 0,014 (%95 güven aralığı −0,095 – 0,152): aralık geniş, "düşüş yok" diye kesin konuşulamaz
- Tufts'ta katı ölçütle (bulgu lezyonun asıl dişinde) 30 / 217 = 0,138

## Slayt 10: Numaralandırma güçlü, periapikal lezyon zayıf
**Ana mesaj:** Model Tufts'ta bulduğu dişleri yüksek doğrulukla numaralandırıyor; periapikal lezyondaki zayıflık ise Tufts'a özgü değil.
- Kalıcı dişlerin %88,7'si bulundu (22.408 / 25.254); bulunanların %91,5'i doğru FDI numarasını aldı (20.495 / 22.408; Tufts, 968 görüntü)
- Lezyonlu gömülü diş (keşif) 40 / 48; çürük ve derin çürük Tufts'ta etiketli olmadığı için değerlendirilemez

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
| %88,7 (22.408 / 25.254) | `results/tufts/numara_dogrulugu.csv` | bütün satırlar (25.254 kalıcı diş) içinde `model_fdi` dolu olanlar (22.408) | Tufts (dış test), kalıcı dişi olan 968 röntgen |
| %91,5 (20.495 / 22.408) | `results/tufts/numara_dogrulugu.csv` | `model_fdi` dolu satırlar (22.408) içinde `dogru` = 1 olanlar (20.495) | Tufts (dış test), kalıcı dişi olan 968 röntgen (`goruntu` sütunundaki farklı değerler) |
| 3 kaçırılan lezyon görseli | `results/tufts/eslesme.csv` | `grup` = kacirilan (171 satır) içinden `random.Random(42).sample(..., 5)`; sıradaki ilk 3 (görüntü 1004, 202, 42) | Tufts (dış test); inceleme `rapor/bolumler/K4_tufts.md` §8.1 |

## Görseller (en çok 3)
| Dosya yolu (depo ya da Drive) | Ne gösteriyor | Hangi slayt | Tufts görseli içeriyor mu |
|---|---|---|---|
| `<KOK>/outputs/sunum/K4/kacirilan_ornekler/kacirilan_1_goruntu1004.png` | Kaçırılan periapikal lezyon 1: tam röntgen ve büyütülmüş bölge | 10 | evet |
| `<KOK>/outputs/sunum/K4/kacirilan_ornekler/kacirilan_2_goruntu202.png` | Kaçırılan periapikal lezyon 2 | 10 | evet |
| `<KOK>/outputs/sunum/K4/kacirilan_ornekler/kacirilan_3_goruntu42.png` | Kaçırılan periapikal lezyon 3 | 10 | evet |

Seçim kuralı: 171 kaçırılan lezyondan `random.Random(42)` ile çekilen 5 örneğin rastgele sıradaki ilk 3'ü kullanıldı; görseller sonuca bakılarak seçilmedi. Renkler: mor = uzman lezyon sınırı, beyaz = lezyonun dişi, yeşil = modelin aynı röntgende yakaladığı başka bir lezyon. Sunumda gösterilmeleri `PROJECT_STATUS.md` §8 madde 8'deki izin teyidine bağlıdır.

### Görselsiz sürüm (izin netleşmezse)
Slayt 10'daki Tufts görselinin yerine aşağıdaki tablo konur. Slayt 9 ve iki slaydın metni aynı kalır; tabloda Tufts görüntüsü yoktur.

| Tufts'ta ölçülen | Sonuç |
|---|---|
| Kalıcı diş bulundu | %88,7 (22.408 / 25.254) |
| Diş numarası doğru (bulunan kalıcı dişlerde) | %91,5 (20.495 / 22.408) |
| Periapikal lezyon yakalandı | %21,2 (46 / 217); DENTEX testinde %22,6 (12 / 53) |
| Periapikal lezyon doğru dişte yakalandı (katı ölçüt) | %13,8 (30 / 217) |

Kaynaklar yukarıdaki "Sayılar ve kaynakları" tablosundadır.

## Sınırlılık (tek cümle)
Tufts'ta yalnızca periapikal lezyon karşılaştırılabiliyor (hata analizi de yalnızca bu sınıfı kapsıyor, çürüğe genellenemez) ve DENTEX testinde yalnızca 53 periapikal lezyon var, bu yüzden küçük ya da orta büyüklükte bir düşüş dışlanamıyor.

## Atıf ve kaynak
- Panetta K., Rajendran R., Ramesh A., Rao S. P., Agaian S. Tufts Dental Database: A Multimodal Panoramic X-Ray Dataset for Benchmarking Diagnostic Systems. *IEEE Journal of Biomedical and Health Informatics*, 26(4):1650–1659, 2022.
- Hamamci I. E. ve ark. DENTEX: An Abnormal Tooth Detection with Dental Enumeration and Diagnosis Benchmark for Panoramic X-rays. arXiv:2305.19112, 2023.

## Gelmesi muhtemel soru (şablon alanı)
Eşiği Tufts'ta düşürseydiniz daha çok lezyon yakalanmaz mıydı? — cevaplayacak: K4 (eşik DENTEX doğrulama setinde seçilip donduruldu; Tufts sonucuna bakarak değiştirmek test setinde ayar yapmak olur ve dış testi geçersiz kılar. Model periapikal lezyonu 1000 röntgenin yalnızca 104'ünde bildirdi, gözle incelenen kaçırılan örnekler de tipik görünümde değil; `rapor/bolumler/K4_tufts.md` §8.1, §9)

## Konuşma metni (2 dakika, yaklaşık 180 kelime)

> Prova için. Sayılar yukarıdaki slaytlarla ve "Sayılar ve kaynakları" tablosuyla aynıdır.

**Giriş (Slayt 9 açılırken):** Peki model başka bir hastanenin verisinde de çalışıyor mu? Bunu Tufts Dental Database'le sınadık: başka bir kurumdan 1000 panoramik röntgen. Modeli Tufts'ta yeniden eğitmedik, hiçbir ayarını değiştirmedik; eşikler DENTEX'te donduruldu.

Tufts'ta çürük etiketi yok; bu yüzden karşılaştırabildiğimiz tek tanı periapikal lezyon. Bir bulguyu, uzmanın çizdiği lezyona en az bir pikselde değiyorsa yakalanmış saydık ve aynı kuralı DENTEX testine de uyguladık. Bu kuralı DENTEX test sonucunu görmeden belirledik.

**Slayt 9:** Model Tufts'taki 217 periapikal lezyonun 46'sını yakaladı: 0,212. DENTEX testinde 53 lezyonun 12'sini yakalamıştı: 0,226. Fark yalnızca 0,014; Tufts'ta belirgin bir düşüş görmedik. Ama DENTEX testinde yalnızca 53 lezyon var ve güven aralığı geniş; düşüş olmadığını da kanıtlamış değiliz. Asıl önemli nokta şu: zayıflık Tufts'a özgü değil. Model kendi veri setinde de periapikal lezyonların ancak beşte birini buluyor.

**Slayt 10:** Diş numaralandırma ise Tufts'ta güçlü: model kalıcı dişlerin yüzde 88,7'sini buldu, bulduklarının yüzde 91,5'ine doğru FDI numarası verdi. Görsellerde rastgele seçilmiş üç kaçırılan lezyon var: mor çizgi uzmanın işaretlediği lezyon.

**Kapanış:** Kısacası model başka bir kurumda dişleri iyi numaralandırıyor, periapikal lezyonda ise iki veri setinde de zayıf. Son soru: model doğru sebeple mi biliyor?

## Gelmesi muhtemel sorular (prova planı §3 ve ek)

**1. Tufts'ta neden her tanı sınıfı için sonuç yok?** — Tufts uzmanı lezyonları hastalığa göre değil konuma göre etiketlemiş: kök ucu çevresi, diş tacı çevresi, kökler arası, dişten kaynaklanmayan. Çürük ve derin çürük etiketi yok, gömülü diş de yalnızca çevresinde lezyon varsa işaretli. Bu yüzden ana sonuç yalnızca periapikal lezyon; lezyonlu gömülü diş (40 / 48) yalnızca keşif olarak raporlandı. Dayanak: `docs/TUFTS_VERI_YAPISI.md` §6, `docs/KATEGORI_ESLEME.md`.

**2. Eşiği Tufts'ta düşürseydiniz daha çok lezyon yakalanmaz mıydı?** — Büyük olasılıkla evet, ama eşik DENTEX doğrulama setinde seçilip donduruldu. Tufts sonucuna bakarak değiştirmek test setinde ayar yapmak olur ve dış testi geçersiz kılar (D-06). Model periapikal lezyonu 1000 röntgenin yalnızca 104'ünde bildirdi; gözle incelenen kaçırılan örnekler de tipik görünümde değil (`rapor/bolumler/K4_tufts.md` §8.1, §9).

**3. DENTEX → Tufts karşılaştırması hangi eşleşme ölçütüyle yapıldı?** — İki veri setinde de "değiyor" kuralıyla: aynı tanı, rapor eşiği 0,35, en az bir piksel kesişme. Kesişim oranı kullanılamazdı, çünkü Tufts maskesi yalnızca lezyonu, model kutusu ise dişi çevreliyor. Ölçüt DENTEX test sonucu görülmeden, 13 Aralık'ta yazıldı. İkincil olarak DENTEX'te kesişim oranı ≥ 0,5 ile 0,189, Tufts'ta katı ölçütle 0,138 bulundu; bu ikisi farklı kurallarla hesaplandığı için aralarındaki fark yorumlanmaz (`results/tufts/dusus.csv`, `rapor/bolumler/K4_tufts.md` §8.2).

**4. (Ek) Düşüş yoksa "model başka hastanede de çalışıyor" diyebilir miyiz?** — Hayır. Karşılaştırma tek tanıyla ve yalnızca 53 DENTEX lezyonuyla yapıldı; güven aralığı 0,15'e varan bir düşüşü dışlamıyor. Söyleyebildiğimiz: periapikal lezyondaki zayıflık Tufts'a özgü değil, model kendi verisinde de bu tanıda zayıf.

**5. (Ek) Periapikal lezyon neden bu kadar zayıf?** — Bu çalışmada sınanmadı. Olası bir neden örnek azlığı: DENTEX eğitim setinde periapikal lezyon 158 kutuyla en küçük sınıf (`results/veri/sinif_dagilimi.csv`). Kesin bir neden söylemiyoruz.

**6. (Ek) Kaçırılan lezyonlar neye benziyor?** — Kaçırılan 171 lezyondan seed 42 ile rastgele seçilen 5'ine uzman açıklamalarıyla birlikte baktık. Hiçbiri sağlam bir dişin kök ucunda tipik, sınırları belirgin bir radyolüsensi değildi: ikisi kök artıkları çevresindeydi, biri sklerozan osteit, biri periodontal aralık genişlemesi, biri gelişimsel bir radyoopasiteydi. Bu inceleme uzman olmayan bir gözle yapıldı ve örnek küçük; genellemiyoruz (`rapor/bolumler/K4_tufts.md` §8.1).
