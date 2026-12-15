# DENTEX 2023 yarışma kıyası (K6-F4)

> **Durum: bizim satırlar dolu (2026-12-15, `results/dentex_test/sonuclar.csv`, DENTEX test 164 görüntü).** Makale sayılarının gözle kontrolü (aşağıda) bekliyor.
> **Kıyas etiketi: yaklaşık.** Aşağıdaki skorlar ile bizimkiler aynı test üzerinde hesaplanmıyor.

## Neden yalnızca yaklaşık

| | Yarışma | Bizim koşu |
|---|---|---|
| Görüntü | 250 (gizli test) | 164 (86'sı eğitim setleriyle birebir aynı olduğu için çıkarıldı, `results/veri/sizinti_notu.md`) |
| Tanı sınıfları | çürük, derin çürük, periapikal lezyon, gömülü diş | açık etiketlerde derin çürük yok: çürük, periapikal lezyon, gömülü diş |
| Etiket | düzenleyicilerin test etiketi | herkese açık LabelMe etiketi (farklı sınıf listesi, `src/eval/README.md`) |

- Tanı düzeyi en az kıyaslanabilir olanıdır: sınıf listesi farklı ve "küretaj" vb. dişlerdeki tahminlerimiz yanlış alarm sayılır.
- Kadran ve numara düzeyinde bizde yalnızca üç tanının kutuları değerlendirilir.
- "Yarışmada şu sıraya girerdik" gibi bir ifade kullanılmaz.

## Skorlar

Kaynak: Hamamci I. E. ve ark., *DENTEX: Dental Enumeration and Tooth Pathosis Detection Benchmark for Panoramic X-rays*,
[arXiv:2305.19112v2](https://arxiv.org/html/2305.19112v2) (13 Kasım 2025 damgalı), **Tablo II**. Takım adları Tablo I'den.
Okuma tarihi: 2026-12-13; sayılar 2026-12-15'te makale sayfasından yeniden karşılaştırıldı.

Makale AP, AP50 ve AP75'i yüzde olarak verir; burada bizim CSV ile aynı olsun diye 100'e bölündü. AR makalede de 0–1 ölçeğindedir.
Satırlar makaledeki genel ortalama sıraya (12 ölçütün sıra ortalaması) göre dizildi.

### Kadran

| Yöntem | AP | AP50 | AP75 | AR |
|---|---|---|---|---|
| He ve ark. (Sjtu-seiee-426) | 0.4745 | 0.6787 | 0.5846 | 0.7539 |
| Mei ve ark. (Chohotech) | 0.4659 | 0.6840 | 0.5760 | 0.7256 |
| HierarchicalDet (yarışma temel modeli, düzenleyiciler) | 0.4320 | 0.6510 | 0.5100 | 0.7170 |
| Choi ve ark. (Sdent) | 0.4329 | 0.6502 | 0.5238 | 0.7839 |
| Chen S. (karşılaştırma yöntemi) | 0.3880 | 0.6070 | 0.4610 | 0.6770 |
| van Nistelrooij ve ark. (Radboud_ISMI) | 0.3317 | 0.5401 | 0.3918 | 0.6804 |
| Carion N. (karşılaştırma yöntemi) | 0.3910 | 0.6050 | 0.4760 | 0.6590 |
| Ren S. (karşılaştırma yöntemi) | 0.2950 | 0.4860 | 0.3300 | 0.5880 |
| Wu ve ark. (Impact) | 0.3177 | 0.4940 | 0.3811 | 0.6533 |
| Lin T.Y. (karşılaştırma yöntemi) | 0.2510 | 0.4170 | 0.2880 | 0.6040 |
| Dascalu ve ark. (TeethSeg) | 0.1624 | 0.2842 | 0.1723 | 0.4158 |
| **Bizim, son işlemli** (yaklaşık) | 0.3974 | 0.5945 | 0.4702 | 0.7215 |
| **Bizim, son işlemsiz** (yaklaşık) | 0.3974 | 0.5945 | 0.4702 | 0.7215 |

### Numara (FDI numarasının diş hanesi)

| Yöntem | AP | AP50 | AP75 | AR |
|---|---|---|---|---|
| He ve ark. (Sjtu-seiee-426) | 0.3535 | 0.5106 | 0.4207 | 0.6819 |
| Mei ve ark. (Chohotech) | 0.3347 | 0.5007 | 0.4070 | 0.6483 |
| HierarchicalDet (yarışma temel modeli, düzenleyiciler) | 0.3050 | 0.4760 | 0.3710 | 0.6680 |
| Choi ve ark. (Sdent) | 0.3077 | 0.4663 | 0.3676 | 0.6985 |
| Chen S. (karşılaştırma yöntemi) | 0.2990 | 0.4740 | 0.3420 | 0.6170 |
| van Nistelrooij ve ark. (Radboud_ISMI) | 0.2351 | 0.3878 | 0.2761 | 0.6063 |
| Carion N. (karşılaştırma yöntemi) | 0.2310 | 0.3730 | 0.2660 | 0.4400 |
| Ren S. (karşılaştırma yöntemi) | 0.2560 | 0.4370 | 0.2700 | 0.4960 |
| Wu ve ark. (Impact) | 0.2251 | 0.3492 | 0.2762 | 0.5690 |
| Lin T.Y. (karşılaştırma yöntemi) | 0.2540 | 0.4150 | 0.2850 | 0.5600 |
| Dascalu ve ark. (TeethSeg) | 0.0968 | 0.1719 | 0.0999 | 0.2315 |
| **Bizim, son işlemli** (yaklaşık) | 0.2274 | 0.3282 | 0.2751 | 0.5834 |
| **Bizim, son işlemsiz** (yaklaşık) | 0.2335 | 0.3353 | 0.2844 | 0.5979 |

### Tanı

| Yöntem | AP | AP50 | AP75 | AR |
|---|---|---|---|---|
| He ve ark. (Sjtu-seiee-426) | 0.3706 | 0.5431 | 0.4477 | 0.5921 |
| Mei ve ark. (Chohotech) | 0.3744 | 0.5672 | 0.4549 | 0.5972 |
| HierarchicalDet (yarışma temel modeli, düzenleyiciler) | 0.3760 | 0.6020 | 0.4400 | 0.6910 |
| Choi ve ark. (Sdent) | 0.3648 | 0.5730 | 0.4284 | 0.7585 |
| Chen S. (karşılaştırma yöntemi) | 0.3700 | 0.5810 | 0.4260 | 0.6440 |
| van Nistelrooij ve ark. (Radboud_ISMI) | 0.3015 | 0.5038 | 0.3422 | 0.6489 |
| Carion N. (karşılaştırma yöntemi) | 0.3340 | 0.5280 | 0.4170 | 0.5140 |
| Ren S. (karşılaştırma yöntemi) | 0.3320 | 0.5430 | 0.3800 | 0.5330 |
| Wu ve ark. (Impact) | 0.3063 | 0.4836 | 0.3632 | 0.6062 |
| Lin T.Y. (karşılaştırma yöntemi) | 0.3250 | 0.5420 | 0.3560 | 0.5870 |
| Dascalu ve ark. (TeethSeg) | 0.1403 | 0.2602 | 0.1354 | 0.3033 |
| **Bizim, son işlemli** (yaklaşık) | 0.3736 | 0.5513 | 0.4563 | 0.6320 |
| **Bizim, son işlemsiz** (yaklaşık) | 0.3736 | 0.5513 | 0.4563 | 0.6320 |

## Genel sıralama (makale)

| Yöntem | Ortalama sıra |
|---|---|
| He ve ark. (Sjtu-seiee-426) | 2.33 |
| Mei ve ark. (Chohotech) | 2.58 |
| HierarchicalDet (yarışma temel modeli, düzenleyiciler) | 2.92 |
| Choi ve ark. (Sdent) | 3.08 |
| Chen S. (karşılaştırma yöntemi) | 4.75 |
| van Nistelrooij ve ark. (Radboud_ISMI) | 7.33 |
| Carion N. (karşılaştırma yöntemi) | 7.58 |
| Ren S. (karşılaştırma yöntemi) | 8.00 |
| Wu ve ark. (Impact) | 8.17 |
| Lin T.Y. (karşılaştırma yöntemi) | 8.25 |
| Dascalu ve ark. (TeethSeg) | 11.00 |

## Kaynağın sınırları

- Makaleye göre son sıralama aşamasına 24 takım gönderim yaptı; Tablo II bunların yalnızca altısını, ayrıca dört karşılaştırma
  yöntemini ve temel modeli gösterir. Diğer takımların skorları bilinmiyor.
- Yarışma sitesi ([dentex.grand-challenge.org](https://dentex.grand-challenge.org/)) otomatik erişimi reddettiği için oradan
  doğrulanmadı. Tablo II makale sayfasıyla karşılaştırıldı (aşağıda, 2026-12-15).

## Gözle kontrol (K6)

- [x] Makalenin Tablo II'si ile bu dosyadaki sayılar karşılaştırıldı (2026-12-15: arXiv 2305.19112v2 HTML sayfasından Tablo II okundu, Section IV-A; 11 yöntemin kadran, numara, tanı AP/AP50/AP75/AR değerleri ve genel sıra dosyayla birebir aynı. Okuma otomatik yapıldı (düzleştirilmiş tablo metni); sütun hizası her blokta görev sıra ortalamalarıyla çapraz kontrol edildi. Tabloda ad biçimleri farklı: "He L.", "Mei S.", "Hamamci I.*" = Sjtu-seiee-426, Chohotech, HierarchicalDet. Yarışma sitesinden ayrıca doğrulanmadı)
