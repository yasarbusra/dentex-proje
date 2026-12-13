# DENTEX değerlendirmesi (K6-C)

## Kullanım (doğrulama seti)

```bash
python -m src.eval --bolme val --raporlar <rapor klasörü> --gt /content/data/raw/validation_triple.json --cikti sonuc.json
```

- `<rapor klasörü>`: her val görüntüsü için bir S6 JSON'u (`rapor_yaz` çıktısı). Klasörde başka `.json` olmamalı. Bulgusuz görüntünün de raporu (boş `bulgular`) gerekir.
- AP için raporlar `conf_ap=0.001` ile üretilmelidir (D-06). Rapor eşiğiyle üretilmiş raporlardan hesaplanan AP düşük çıkar.
- Koddan: `evaluate(gt, tahmine_cevir(raporlari_oku(klasor), gt))` (`src/eval/dentex_eval.py`, `src/eval/donustur.py`).
- `--bolme test` yalnız K6-F'de kullanılır (aşağıda).

## Nihai test koşusu (K6-F, yalnız bir kez)

Önce K6-F1 ön kontrolü yapılır. Komutlar Colab'da depo kökünden çalışır; raporlar Colab diskine yazılır.

```bash
python -m src.pipeline --girdi /content/data/raw/images/test --haric results/veri/test_cikarilanlar.txt \
    --cikti /content/test/son_islemli --son-islemsiz-cikti /content/test/son_islemsiz --ap \
    --dis <KOK>/weights/dis_bulucu_final.pt --tani <KOK>/weights/tani_bulucu_final.pt

for kosu in son_islemli son_islemsiz; do
  python -m src.eval --bolme test --raporlar /content/test/$kosu --gt /content/data/raw/test_label \
      --csv results/dentex_test/sonuclar.csv --kosu $kosu
done
```

- Model çıkarımı bir kez yapılır; iki rapor kümesi aynı tahminlerden gelir.
- AP `conf_ap` ile yazılmış bütün bulgulardan, sınıf başına duyarlılık `conf_rapor` ve üstü bulgulardan hesaplanır.
- Sınıf başına duyarlılık iki ölçütle yazılır: `Duyarlilik` (IoU >= 0,5, bire bir) ve `DuyarlilikDegiyor` (en az bir ortak piksel). DENTEX → Tufts düşüşünün ana ölçütü ikincisidir (`rapor/bolumler/K4_tufts.md` §8.2).
- Testte yalnız çürük, periapikal lezyon ve gömülü diş etiketi vardır. "Küretaj", "kanal" vb. dişlerdeki tahminler yanlış alarm sayılır; kadran ve numara düzeyi de yalnız bu üç tanının kutularıyla hesaplanır.

## Resmi değerlendirme ne yapıyor (K6-C1)

Kaynak: <https://github.com/ibrahimethemhamamci/DENTEX>, commit `a33bc4c`, `DentexChallenge-AlgorithmPhases-Evaluation-Docker/evaluation.py` (2026-12-03'te okundu).

- Üç ayrı düzey: kadran (`categories_1`), numara (`categories_2`), tanı (`categories_3`). Her biri için ayrı `COCOeval(..., "bbox")`.
- Ölçütler: `AP` (IoU 0.50:0.95), `AP50`, `AP75`, `AR` (`stats[8]`, görüntü başına en çok 100 tespit). `Aggregates` = üç düzeyin ortalaması.
- Yarışma konteynerinin tahmin dosyası: `{"boxes": [{"name": "q - n - t", "corners": [[x1,y1,id],[x1,y2,id],[x2,y1,id],[x2,y2,id]], "probability": p}]}` (`HierarchialDet-FinalPhase-Docker/process.py`). Betik bunu COCO `[x, y, genişlik, yükseklik]` biçimine çevirir.
- Kategori numaraları 0 tabanlıdır. `validation_triple.json`'da tanı sırası: 0 Impacted, 1 Caries, 2 Periapical Lesion, 3 Deep Caries. Bizim `TANI_ADLARI` sırası farklıdır; eşleme adla yapılır.

`dentex_eval.py` aynı hesabı Docker'sız yapar ve konteyner biçimi yerine doğrudan COCO biçimli tahmin alır. Eşdeğerlik **kod okunarak** karşılaştırıldı; resmi betik çalıştırılıp sayısal karşılaştırma yapılmadı.

## Dönüştürme kuralları (K6-C2)

| S6 alanı | Tahmin alanı |
|---|---|
| `kutu` (tanı kutusu) | `bbox` |
| `guven` | `score` |
| `dis` (FDI) | `category_id_1` (kadran), `category_id_2` (diş) |
| `tani` | `category_id_3` (gerçek etiket dosyasındaki ada göre) |

`dis: null` olan bulgu kadran ve numara düzeyinde değerlendirilmez, tanı düzeyinde değerlendirilir.

## Test seti ve yarışma kıyası (K6-C4)

**Sonuç: kıyas doğrudan değil, en fazla "yaklaşık" etiketiyle verilebilir.**

| Soru | Bulgu | Kaynak |
|---|---|---|
| Açık test seti yarışmanınkiyle aynı görüntüler mi? | Büyük olasılıkla: resmi final aşaması konteyneri `test_0.png`–`test_249.png` adlarını listeliyor, açık setteki adlar da bu biçimde. Piksel düzeyinde aynılık doğrulanamaz. | `process.py` `list_ids`; `results/veri/test_cikarilanlar.txt` (86 adın 86'sı listede) |
| Açık test etiketleri yarışma biçiminde mi? | Hayır. LabelMe biçiminde, farklı sınıf listesiyle: "derin çürük" yok; kanal, küretaj, çekim, kırık, sağlam gibi karşılığı olmayan sınıflar var (557 kutu dışarıda). | `src/data/donustur.py`, `results/veri/donusum_bilgisi.json` (K1); test etiketleri K6 tarafından açılmadı |
| Yarışmanın kullandığı COCO test etiketi yayımlanmış mı? | Bulunamadı: Hugging Face dosya listesinde ayrı COCO dosyası yalnız `validation_triple.json`; `test_data.zip` içeriği için K1'in dönüşümü esas alındı. | HF `ibrahimhamamci/DENTEX` dosya listesi (2026-12-03) |
| Bütün test görüntüleri kullanılabilir mi? | Hayır: 86 görüntü eğitim setleriyle birebir aynı, 164 kaldı. | `results/veri/sizinti_notu.md` |

Karar bekleyen (16 Aralık'tan önce): testte tanı düzeyinin hangi sınıflarla raporlanacağı ve "küretaj"ın anlamı. `pycocotools` gerçek kutusu olmayan sınıfı ortalamaya katmaz; "derin çürük" tahminleri testte puanlanmaz.
