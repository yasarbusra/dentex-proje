# Panoramik Röntgende Diş Tanısı ve Yapay Zekanın Uzmanla Karşılaştırılması

Panoramik diş röntgeninde dişleri bulup FDI sistemine göre numaralandıran ve hastalıklı dişe dört tanıdan birini koyan (çürük, derin çürük, periapikal lezyon, gömülü diş) bir sistem; ardından modelin Tufts verisinde dış testi ve radyoloğun göz izleme haritasıyla karşılaştırılması.

> Araştırma prototipidir; klinik kullanım için değildir.

> **README'nin sahibi K6.** Eksik ya da yanlış bir adım görürseniz `docs/BULGULAR.md`'ye K6'ya satır yazın.

## Ekip ve görevler

| Kişi | Rol | Plan |
|---|---|---|
| K1 | Veri ve ön işleme | [plans/K1.md](plans/K1.md) |
| K2 | Diş bulucu ve numaralandırma | [plans/K2.md](plans/K2.md) |
| K3 | Tanı bulucu, birleştirme ve rapor | [plans/K3.md](plans/K3.md) |
| K4 | Tufts ve dış test | [plans/K4.md](plans/K4.md) |
| K5 | Göz analizi ve istatistik | [plans/K5.md](plans/K5.md) |
| K6 | Altyapı, değerlendirme, sunum, koordinasyon | [plans/K6.md](plans/K6.md) |

Ortak referans: [PROJECT_STATUS.md](PROJECT_STATUS.md) · Arayüzler: [docs/ARAYUZLER.md](docs/ARAYUZLER.md) · Kurallar ve dosya sahipliği: [docs/EKIP_KURALLARI.md](docs/EKIP_KURALLARI.md) · Ekip arası notlar: [docs/BULGULAR.md](docs/BULGULAR.md)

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
├── tests/            # pytest (ayar: pytest.ini)
├── results/          # sayısal sonuçlar (csv/md/png); ağırlık ve veri YOK
├── rapor/            # rapor bölümleri (K1–K6) ve ana rapor (K3 birleştirir)
├── sunum/            # K6 — proje sonu sunumu, prova planı (içerik: rapor/bolumler/K<n>_sunum.md)
└── .claude/          # proje-yoneticisi Skill'i ve komutları
```

## Kurulum (Colab)

**1. Erişim belirteci (bir kez).** Depo özeldir. GitHub'da *Settings → Developer settings → Personal access tokens* altından bir belirteç üretin ve son kullanma tarihi verin. Depo sahibi için yalnız bu depoya *Contents: Read-only* yetkili "fine-grained" belirteç yeter; davetli ekip üyeleri "classic" belirteç (`repo` yetkisi) üretmelidir. Colab'da sol menü → 🔑 *Gizli anahtarlar* → `GITHUB_TOKEN` adıyla ekleyip not defterine erişim izni verin. Belirteci hücreye, dosyaya ya da mesaja yazmayın.

**2. Her oturumda ilk hücre:**

```python
from google.colab import drive, userdata
drive.mount('/content/drive')
import os
if not os.path.exists('/content/proje'):
    !git clone -q https://{userdata.get('GITHUB_TOKEN')}@github.com/yasarbusra/dentex-proje.git /content/proje
%cd /content/proje
!git pull -q
!pip install -q -r requirements.txt
```

Eğitim ve model çıkarımı için **T4 GPU** seçin (*Çalışma zamanı → Çalışma zamanı türünü değiştir*); veri hazırlığı için CPU yeter. Colab kurulumdan sonra yeniden başlatma isterse başlatıp hücreyi bir daha çalıştırın.

## Kurulum (yerel, testler için)

```bash
git clone https://github.com/yasarbusra/dentex-proje.git
cd dentex-proje
python3 -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
```

Testler veri ve GPU istemez; gerçek Tufts verisi gerektirenler veri yoksa atlanır. 2026-12-18'de temiz Colab kurulumunda: 403 geçti, 3 atlandı ([docs/TEMIZ_KURULUM_TESTI.md](docs/TEMIZ_KURULUM_TESTI.md)).

## Sürümler

Kütüphane sürümleri `requirements.txt`'te sabittir. `torch` ve `torchvision` sabitlenmez; Colab'da görülen sürümler:

| Tarih | Çalışma zamanı | Python | torch | torchvision |
|---|---|---|---|---|
| 2026-12-03 | CPU | 3.13.18 | 2.14.1+cpu | 0.29.1+cpu |
| 2026-12-02 | T4 GPU (K2 kaydı) | 3.13.16 | 2.14.1+cu130 | kaydedilmedi |

## Veri nerede durur

**Drive proje klasörü (`<KOK>`).** Varsayılan `/content/drive/MyDrive/dentex_proje`. Klasör sizde başka yerdeyse (ör. paylaşılan klasöre kısayol) kodu içe aktarmadan önce ortam değişkenini ayarlayın:

```python
import os
os.environ['PROJE_DRIVE_KOK'] = '/content/drive/MyDrive/<klasör yolu>'
```

Kodda Drive yolu sabit yazılmaz; `src.common.yollar.drive_kok()` kullanılır.

```
<KOK>/
├── data/raw/Tufts/            # Tufts verisi (başka yerdeyse TUFTS_KOK ortam değişkeni)
├── weights/                   # model ağırlıkları (*_h1.pt ilk eğitim; *_final.pt 12 Aralık'ta donduruldu)
├── runs/<deney adı>/          # eğitim yedekleri: last.pt, best.pt, results.csv, epoch_log.txt, args.yaml
└── outputs/
    ├── tufts_rapor/           # Tufts üzerinde rapor JSON'ları
    ├── tufts_disler/          # Tufts diş tahminleri
    ├── dikkat_eigencam_tufts.zip  # Tufts dikkat haritaları (S10; içinde eigencam/<kimlik>.npy)
    ├── hata_analizi/          # Tufts hata panelleri ve özet tablo (K1-F)
    └── sunum/K<n>/            # Tufts görseli içeren sunum malzemesi (kısıtlı paylaşım)
```

**DENTEX Colab diskinde tutulur.** Not defterleri veriyi her oturumda Hugging Face'ten `/content/data/` altına indirip YOLO biçimine çevirir (yaklaşık 11 GB, ölçülen süre 5–7 dk); Drive'dan binlerce küçük dosya okumak eğitimi yavaşlattığı için. YOLO setleri `/content/data/yolo/{dis_numara,tani}/` altındadır.

## Not defterleri

Not defterleri yalnızca `src/` kodunu çalıştırır ve sonuçları gösterir. Commit'ten önce çıktıları temizleyin.

| Not defteri | Sahip | Amaç | Çalışma zamanı |
|---|---|---|---|
| [01_veri.ipynb](notebooks/01_veri.ipynb) | K1 | DENTEX indirme, sızıntı kontrolü (S2), YOLO dönüşümü (S1), istatistikler (S3), FDI görsel kontrolü | CPU |
| [02_dis_bulucu.ipynb](notebooks/02_dis_bulucu.ipynb) | K2 | Diş bulucuyu doğrulama setinde ölçme, yeni eğitim başlatma ve izleme | T4 GPU |
| [03_tani.ipynb](notebooks/03_tani.ipynb) | K3 | Tanı bulucunun sınıf başına sonuçları ve karışıklık matrisi, yeni eğitim | T4 GPU |
| [04_tufts.ipynb](notebooks/04_tufts.ipynb) | K4 | Tufts dış testi: raporlar, eşleşme ve duyarlılık (S9), DENTEX ile karşılaştırma, numara doğruluğu | T4 GPU |
| [05_analiz.ipynb](notebooks/05_analiz.ipynb) | K5 | Ortalama göz haritaları, göz oranı analizi ve harita benzerliği | CPU |
| [06_dikkat.ipynb](notebooks/06_dikkat.ipynb) | K1 | EigenCAM dikkat haritası ve katman seçimi | T4 GPU |
| [07_hata_analizi.ipynb](notebooks/07_hata_analizi.ipynb) | K1 | Tufts hata analizi panelleri ve özet tablo | CPU |

## Uçtan uca akış (S7)

```bash
python -m src.pipeline --girdi <röntgen klasörü> --cikti <rapor klasörü> \
    --dis <KOK>/weights/dis_bulucu_final.pt --tani <KOK>/weights/tani_bulucu_final.pt
```

```python
from src.pipeline import calistir
yollar = calistir(goruntu_yollari, cikti_klasoru, dis_agirlik, tani_agirlik, gorsel=True)  # yazılan JSON yolları
```

Sıra: `dis_tahmin` → `son_islem` → `tani_tahmin` → `birlestir` → `rapor_yaz`. Her röntgen için `<ad>.json` (S6) ve `--gorselsiz` verilmezse kutuların çizildiği `<ad>.png` yazılır. Çıktı klasörü girdi klasöründen farklı olmalıdır.

| Eşik dosyası (varsayılan yol) | Akışın okuduğu anahtarlar |
|---|---|
| `configs/esik_dis.yaml` (K2) | `conf` (zorunlu); `iou`, `agnostic_nms`, `imgsz` (varsa) |
| `configs/esik_tani.yaml` (K3) | `conf_rapor`, `iou_birlestirme` (zorunlu); `imgsz` (varsa) |

Akış tanı bulucuyu `conf_rapor` ile çalıştırır. AP hesabı için raporlar `--ap` ile (`conf_ap`) üretilir (D-06). Değerlendirme: [src/eval/README.md](src/eval/README.md).

**Colab'da çok dosya yazarken** çıktıyı önce Colab diskine (`/content/...`) yazıp sonunda tek seferde Drive'a kopyalayın ve tek sekme açık tutun. Paylaşılan Drive klasörüne dosyaları tek tek yazmak aynı adlı birden çok klasör açabiliyor.

## Claude Code ile çalışma

Depoyu açtıktan sonra Claude Code'da `/durum` yazın. İlk seferde hangi ekip üyesi olduğunuz sorulur. Diğer komutlar: `/gorev`, `/planim`, `/kontrol`, `/rapor`, `/engel`, `/entegrasyon`.

## Kurallar (özet)

- Herkes kendi branch'inde (`k<n>/is-adi`) çalışır; `main`'e PR ile girilir.
- Sahibi olmadığınız dosyayı değiştirmeyin: `python .claude/skills/proje-yoneticisi/scripts/sahiplik.py --kim K<n> --degisenler`
- Veri, ağırlık (`*.pt`) ve Tufts dosyaları depoya konmaz.
- Dondurulmuş ağırlıkların (`dis_bulucu_final.pt`, `tani_bulucu_final.pt`) Drive bağlantıları: [dis_bulucu_final.pt](https://drive.google.com/file/d/1OwLg8m6jXtuEv-KSMS25D5aF7Bt-9WKy/view?usp=drive_link), [tani_bulucu_final.pt](https://drive.google.com/file/d/1M3nFkEMlQVv_4REFJUtgdDHGdIf-9VpT/view?usp=drive_link). İndirdikten sonra MD5'i karşılaştırın: diş `07afd2a8fa45b2f62498b928bf28fe09`, tanı `70977ef451af490419dd150ce74cc803` (`results/dis_bulucu/final_agirlik.md`, `results/tani_bulucu/final_agirlik.md`).
- DENTEX test seti yalnızca nihai koşuda, bir kez, K6 tarafından kullanıldı (15 Aralık, `results/dentex_test/`). Sonuca bakılarak eşik, ağırlık ya da ölçüt değiştirilmez.

## Atıflar

- Hamamci IE ve ark. DENTEX: An Abnormal Tooth Detection with Dental Enumeration and Diagnosis Benchmark for Panoramic X-rays. arXiv:2305.19112, 2023.
- Hamamci IE ve ark. Diffusion-Based Hierarchical Multi-Label Object Detection to Analyze Panoramic Dental X-rays. MICCAI 2023.
- Panetta K ve ark. Tufts Dental Database. IEEE JBHI 26(4), 2022: 1650–1659.
