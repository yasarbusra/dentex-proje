# Sızıntı kontrolü notu (Hafta 1 ön çalışma, 2026-12-01)

Kaynak: `src/data/sizinti.py`, çıktı `cakisma_raporu.csv`, `test_cikarilanlar.txt`.

| Karşılaştırma | Yöntem | Çift | Karar |
|---|---|---|---|
| test ~ enum (diş numarası eğitimi) | MD5 | 85 | testten çıkarıldı |
| test ~ disease (tanı eğitimi) | MD5 | 1 | testten çıkarıldı |
| val ~ enum | MD5 | 18 | korundu: tanı bulucu enum'u görmez. **Uçtan uca (diş bulucu dahil) değerlendirmede bu 18 görüntü ayrıca raporlanmalı.** |
| test ~ disease | pHash ≤ 5 | 1 (`test_239` ~ `train_22`, mesafe 4) | korundu, gözle bakılmalı |
| val ~ disease | pHash ≤ 5 | 1 (`val_40` ~ `train_352`, mesafe 4) | korundu, gözle bakılmalı |

Sonuç: 250 test görüntüsünden 86'sı çıkarıldı, **164** kaldı.

**pHash adayları** birebir kopya değil. Görüntü genişlikleri 12–15 px farklı. Kaydırmalı şablon eşleştirmede (merkez %75, `TM_CCOEFF_NORMED`)
en iyi skor 0.37 (test_239) ve 0.64 (val_40) çıktı. Kırpılmış kopyada ~0.99 beklenir, rastgele iki röntgende 0.18 çıkıyor.
Yani aynı görüntü değiller, ama aynı hastanın başka çekimi olabilirler. K1-D2 gereği gözle karar verilmeli.

**Ek bulgu:** DENTEX val zip'inde `val_0-checkpoint.png` var. `val_0.png` ile MD5 aynı (Jupyter artığı).
`indir.py` bunu atlıyor, val = 50.

**Plandan sapma (K1-A2):** veri Drive'a değil Colab diskine iniyor (ölçüm: ~52 MB/s, ~5 dk). Gerekçe `src/data/indir.py` başında.

## Gözle doğrulama kararı (K1-D2, 2026-12-04)
- **`test_239.png` ↔ `train_22.png` (pHash mesafe=4):** `test_239` çok sayıda parlak dolgu/kuron içeriyor, `train_22` dolgusuz (benzerlik yalnızca VistaPano cihaz çerçevesinden). **Karar: farklı hastalar, `korundu`.**
- **`val_40.png` ↔ `train_352.png` (pHash mesafe=4):** `val_40` alt arka dişleri eksik ve tel yok, `train_352` alt-üst ön dişlerde sabit tel (retainer) içeriyor. **Karar: farklı hastalar, `korundu`.**
