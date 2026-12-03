# Panoramik Röntgende Diş Tanısı ve Yapay Zekanın Uzmanla Karşılaştırılması

Panoramik diş röntgeninde dişleri bulup FDI sistemine göre numaralandıran ve hastalıklı dişe dört tanıdan birini koyan (çürük, derin çürük, periapikal lezyon, gömülü diş) bir sistem; ardından modelin Tufts verisinde dış testi ve radyoloğun göz izleme haritasıyla karşılaştırılması.

> Araştırma prototipidir; klinik kullanım için değildir.

> **README'nin sahibi K6.** Bu ilk sürüm iskelettir; kurulum ve çalıştırma adımları ilgili kod yazıldıkça doldurulacak.

## Ekip ve görevler

| Kişi | Rol | Plan |
|---|---|---|
| K1 | Veri ve ön işleme | [plans/K1.md](plans/K1.md) |
| K2 | Diş bulucu ve numaralandırma | [plans/K2.md](plans/K2.md) |
| K3 | Tanı bulucu, birleştirme ve rapor | [plans/K3.md](plans/K3.md) |
| K4 | Tufts ve dış test | [plans/K4.md](plans/K4.md) |
| K5 | Göz analizi ve istatistik | [plans/K5.md](plans/K5.md) |
| K6 | Altyapı, değerlendirme, sunum, koordinasyon | [plans/K6.md](plans/K6.md) |

Ortak referans: [PROJECT_STATUS.md](PROJECT_STATUS.md) · Arayüzler: [docs/ARAYUZLER.md](docs/ARAYUZLER.md) · Kurallar ve dosya sahipliği: [docs/EKIP_KURALLARI.md](docs/EKIP_KURALLARI.md)

## Klasör yapısı

```
├── plans/            # kişisel çalışma planları (K1–K6)
├── docs/             # arayüz sözleşmeleri, ekip kuralları, veri belgeleri
├── configs/          # eğitim ve eşik ayarları (yaml)
├── src/
│   ├── common/       # K6 — FDI dönüşümü, sabitler, yollar, deney kaydı
│   ├── data/         # K1 — indirme, JSON→YOLO, sızıntı kontrolü, CLAHE
│   ├── train/        # K2 — ortak eğitim sarmalayıcısı
│   ├── postprocess/  # K2 numaralandirma.py · K3 birlestirme.py
│   ├── report/       # K3 — dental rapor JSON/görsel
│   ├── eval/         # K6 — DENTEX değerlendirme
│   ├── dikkat/       # K1 eigencam.py · K2 tufts_haritalari.py, gradcam.py
│   ├── tufts/        # K4 — Tufts okuma, eşleme, dış test
│   ├── analysis/     # K5 — göz oranı, istatistik, benzerlik
│   └── hata_analizi/ # K1 — Tufts hata panelleri
├── notebooks/        # yalnızca çalıştırma ve görselleştirme
├── tests/
├── results/          # sayısal sonuçlar (csv/md/png); ağırlık ve veri YOK
├── rapor/            # rapor bölümleri (K1–K6) ve ana rapor (K3 birleştirir)
├── sunum/            # K6 — proje sonu sunumu, prova planı (içerik: rapor/bolumler/K<n>_sunum.md)
└── .claude/          # proje-yoneticisi Skill'i ve komutları
```

## Hızlı başlangıç (Colab)

```python
from google.colab import drive; drive.mount('/content/drive')
!git clone https://github.com/yasarbusra/dentex-proje.git /content/proje   # depo özel: Colab'da erişim belirteci (token) gerekir
%cd /content/proje
!pip install -q -r requirements.txt
```

Kütüphane sürümleri `requirements.txt`'te sabittir. `torch` ve `torchvision` sabitlenmez; Colab'da görülen sürümler:

| Tarih | Çalışma zamanı | Python | torch | torchvision |
|---|---|---|---|---|
| 2026-12-03 | CPU | 3.13.18 | 2.14.1+cpu | 0.29.1+cpu |
| 2026-12-02 | T4 GPU (K2 kaydı) | 3.13.16 | 2.14.1+cu130 | kaydedilmedi |

Veri ve ağırlıklar Google Drive'da durur: `/content/drive/MyDrive/dentex_proje/` (ortam değişkeni `PROJE_DRIVE_KOK` ile değiştirilebilir).

## Claude Code ile çalışma

Depoyu açtıktan sonra Claude Code'da `/durum` yazın. İlk seferde hangi ekip üyesi olduğunuz sorulur. Diğer komutlar: `/gorev`, `/planim`, `/kontrol`, `/rapor`, `/engel`, `/entegrasyon`.

## Kurallar (özet)

- Herkes kendi branch'inde (`k<n>/is-adi`) çalışır; `main`'e PR ile girilir.
- Sahibi olmadığınız dosyayı değiştirmeyin: `python .claude/skills/proje-yoneticisi/scripts/sahiplik.py --kim K<n> --degisenler`
- Veri, ağırlık (`*.pt`) ve Tufts dosyaları depoya konmaz.

## Atıflar

- Hamamci IE ve ark. DENTEX: An Abnormal Tooth Detection with Dental Enumeration and Diagnosis Benchmark for Panoramic X-rays. arXiv:2305.19112, 2023.
- Hamamci IE ve ark. Diffusion-Based Hierarchical Multi-Label Object Detection to Analyze Panoramic Dental X-rays. MICCAI 2023.
- Panetta K ve ark. Tufts Dental Database. IEEE JBHI 26(4), 2022: 1650–1659.
