# Sayı izlenebilirliği kontrolü (K6-I1)

Kural: rapordaki ve sunumdaki her sayının bir CSV satırına (ya da CSV'den bir sayıma) izlenebilir olması. Bu dosya kontrolün kaydıdır; sayıları değiştirmez. Düzeltme gereken yer ilgili sahibe `docs/BULGULAR.md` satırıyla yazılır.

## Tur 1 · 2026-12-15 (ana rapor henüz yok, bölüm dosyaları üzerinden)

**Yöntem.** `rapor/bolumler/K1..K5_*.md` ve `K1..K6_sunum.md` dosyalarındaki her sayı (kod blokları, tarihler ve atıf sayfaları hariç) `results/` altındaki CSV, MD, TXT, YAML ve JSON dosyalarında aranır; ondalık yazımı (virgül), yüzde ve yuvarlama dikkate alınır. Eşleşmeyenler elle izlenir. Bu denetim sayının dosyada var olduğunu gösterir; doğru ölçüte ait olduğunu göstermez (onu bölüm sahibi ve K6'nın sunum geri bildirimi kontrol eder).

**Sonuç.** Eşleşmeyen sayıların hepsi CSV'den sayımla türetilmiş ya da `results/` dışı kaynaklı çıktı; tutarsızlık bulunmadı.

| Dosya | Sayı | Kaynak | Sonuç |
|---|---|---|---|
| K4_tufts, K4_sunum, K2_dis_bulucu, K2_sunum | 25.254, 22.408, 20.495, 21.680, 20.269, 728, 226 | `results/tufts/numara_dogrulugu.csv`: 25.254 satır; `model_fdi` dolu 22.408; `dogru` = 1 olan 20.495; `duzeltildi` = False 21.680 (20.269 doğru), True 728 (226 doğru) | Sayımla doğrulandı |
| K4_tufts (Tablo X) | 7170, 3671, 6667, 6268, 1478 | aynı CSV, `tufts_fdi` son hane: kesici (1+2) 7170, köpek 3671, küçük azı (4+5) 6667, büyük azı (6+7) 6268, yirmi yaş (8) 1478 | Sayımla doğrulandı |
| K1_veri, K5_goz_analizi | 2.228 | `results/tufts/eslesme.csv`: 2228 satır | Sayımla doğrulandı |
| K1_veri | 1.553 | `results/veri/goruntu_boyutlari.csv`: 1553 satır (başlık hariç) | Sayımla doğrulandı |
| K1_veri | 693, 1.571 | DENTEX'in kullanılmayan iki alt kümesi; CSV yok (indirilmedi, `PROJECT_STATUS.md` §6) | Dış kaynak (DENTEX veri açıklaması); CSV izi yok, kabul edildi |
| K2_dis_bulucu | 2073–2304, 1941–2117 (val_15 kutuları), 1609 (EigenCAM sütunu) | Drive çıktıları (`<KOK>/outputs/pipeline_val5/val_15.json`, `dikkat_eigencam_tufts.zip`); depoda yok | Drive'da, depoda doğrulanamadı |
| K5_goz_analizi | 0,9998 | K4'ün ölçümü (`docs/TUFTS_VERI_YAPISI.md` §11.4); `results/` altında CSV yok | Dış kaynak (K4 belgesi), CSV izi yok |
| K1_veri, K5_sunum, K4_sunum | 1650 | Panetta ve ark. (2022) atıf sayfa aralığı (1650–1659) | Sayı değil, atıf |

**Önceki geri bildirimlerin kapanışı.** K1'e 2026-12-13'te yazılan `%7,0` ve `1,31×` sayıları artık `results/` altında bir dosyada bulunuyor (K1_sunum eşleşmeyen: 0). K2'nin slayt 5–6 sayıları (K2_sunum eşleşmeyen: 0) ve K3 (K3_tani_rapor, K3_sunum eşleşmeyen: 0) eşleşiyor.

**Henüz doldurulmamış yerler (tur 2'ye kalır).**
- `K3_sunum.md`: `[test sonrası]` (uçtan uca DENTEX skoru val'den test'e).
- `K4_sunum.md`: `[K6-F3 sonrası]`, `K4_tufts.md` §8.2 (düşüş tablosu). Sayılar hazır: periapikal lezyon "değiyor" 12/53 (0,2264), `results/dentex_test/sonuclar.csv`.
- Ana rapor (`rapor/ana_rapor.md`) birleştirilince ve K3-I bitince (26 Aralık) tam tur.

## Tur 2 · 24–27 Aralık (yapılacak)

Ana rapordaki sayılar, `K<n>_sunum.md` son sürümleri ve `sunum/taslak/`; test sonuçlarının doldurulmuş hâli.
