# DENTEX nihai test koşusu (K6-F) · koşu kaydı

> **Durum: koşu YAPILDI (2026-12-15, 20:01, tek koşu, D-08).** Sonuçlar `sonuclar.csv`, tam çıktı `kosu.log` (aşağıda "Nihai koşu"). Yeniden koşulmaz; hata olursa raporlar Drive yedeğinden açılır.

## 1. Ön kontrol (K6-F1)

Koşudan önce hepsi işaretli olmalı.

- [x] Ağırlık MD5'leri K2 ve K3'ün yazdıklarıyla aynı (2026-12-15, Colab 2. hücre: `dis_bulucu_final.pt` `07afd2a8fa45b2f62498b928bf28fe09`, `tani_bulucu_final.pt` `70977ef451af490419dd150ce74cc803` tuttu; Drive'da nihai rapor yedeği yok; 3. hücre `250 görüntü, 250 etiket`; Colab kodu `fb70d0f`, `git status` boş. Koşu günü 2. hücre yeniden çalıştırılır)
- [x] `configs/esik_dis.yaml` ve `configs/esik_tani.yaml` `main`'de commit'li (2026-12-15: `git ls-files` ikisini de gösteriyor, son değişiklik `b48b356`, çalışma ağacı temiz)
- [x] K3 teyidi: final tanı modeli hâlâ `tani_bulucu_h1.pt` (2026-12-14, K3: MD5 `70977ef451af490419dd150ce74cc803` kalıyor, `tani_v8m_1024` val'de h1'i geçmedi; `docs/BULGULAR.md` K6 → K3 satırı)
- [x] Ekip kararı yazıldı: "küretaj" ve "derin çürük" (aşağıda; 2026-12-15, öneri A)
- [x] `results/veri/test_cikarilanlar.txt` uygulanıyor (akış komutunda `--haric`; 164 rapor beklenir) (2026-12-15: dosyada 86 ad, yorum/boş satır yok, 250 − 86 = 164; `src/pipeline.py` `--haric` seçeneğini okuyor)
- [x] `results/deneyler/*.csv` içinde DENTEX test skoru yok (2026-12-15: `results/deneyler/*.csv` içinde DENTEX test girdisi yok; `K4.csv`'deki `tufts_dis_test` Tufts'a ait; `results/dentex_test/sonuclar.csv` yok)

**Ekip kararı (küretaj / derin çürük): 2026-12-15, öneri A.** Yalnızca karşılığı olan üç tanı (çürük, periapikal lezyon, gömülü diş) değerlendirilir; küretaj kutuları ayrıca işlenmez, o bölgedeki tahminler yanlış alarm sayılır ve bu sınırlılık olarak yazılır; "derin çürük" puanlanmaz. İtiraz süresi 15 Aralık'ta doldu: K3 ve K4 `docs/BULGULAR.md`'de "itiraz yok" yazdı, K1, K2 ve K5'in itiraz etmediği K6'ya bildirildi. Test sonucu görüldükten sonra değiştirilmez.

Karar verilmezse kodun davranışı: testte yalnız çürük, periapikal lezyon ve gömülü diş etiketi alınır; "küretaj", "kanal" vb.
dişlerdeki tahminler yanlış alarm sayılır; "derin çürük" puanlanmaz.

## 2. Koşu hücreleri (Colab, CPU yeter, tek sekme)

Kural: **4. hücre yalnız bir kez çalışır.** Sonrasında hata olursa akış yeniden koşulmaz; raporlar Drive'daki yedekten
açılır ve yalnız değerlendirme (5. hücre) tekrarlanır.

### Hücre 1: kurulum

```python
from google.colab import drive, userdata
drive.mount('/content/drive')
import os
if not os.path.exists('/content/proje'):
    !git clone -q https://{userdata.get('GITHUB_TOKEN')}@github.com/yasarbusra/dentex-proje.git /content/proje
%cd /content/proje
!git pull -q
!pip install -q -r requirements.txt
!git log --oneline -1
!git status --short
```

### Hücre 2: ağırlık kontrolü

```python
import hashlib, os
KOK = '/content/drive/MyDrive/dentex_proje'
YEDEK = f'{KOK}/outputs/nihai_test_raporlar.zip'
beklenen = {'dis_bulucu_final.pt': '07afd2a8fa45b2f62498b928bf28fe09',
            'tani_bulucu_final.pt': '70977ef451af490419dd150ce74cc803'}
for ad, md5 in beklenen.items():
    bulunan = hashlib.md5(open(f'{KOK}/weights/{ad}', 'rb').read()).hexdigest()
    assert bulunan == md5, f'{ad} FARKLI: {bulunan}'
    print(ad, 'TAMAM', md5)
assert not os.path.exists(YEDEK), 'Test raporları Drive\'da zaten var: koşu yapılmış, yeniden koşma'
```

### Hücre 3: test görüntüleri ve etiketleri

```python
import zipfile
from pathlib import Path
from huggingface_hub import hf_hub_download

yol = hf_hub_download('ibrahimhamamci/DENTEX', 'DENTEX/test_data.zip', repo_type='dataset', local_dir='/content/hfzip')
goruntu, etiket = Path('/content/data/raw/images/test'), Path('/content/data/raw/test_label')
goruntu.mkdir(parents=True, exist_ok=True); etiket.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(yol) as z:
    for u in z.namelist():
        if '-checkpoint' in u:      # Jupyter artığı (val zip'inde vardı: src/data/indir.py)
            continue
        if u.startswith('disease/input/') and u.endswith('.png'):
            (goruntu / Path(u).name).write_bytes(z.read(u))
        elif u.startswith('disease/label/') and u.endswith('.json'):
            (etiket / Path(u).name).write_bytes(z.read(u))
adet = (len(list(goruntu.glob('*.png'))), len(list(etiket.glob('*.json'))))
print(adet[0], 'görüntü,', adet[1], 'etiket')
assert adet == (250, 250), 'Beklenmeyen sayı: 4. hücreyi ÇALIŞTIRMA'
```

### Hücre 4: TEK KOŞU (akış) ve hemen Drive yedeği

```python
import os, shutil
assert not os.path.exists(YEDEK), 'Koşu yapılmış, yeniden koşma'
os.makedirs('/content/test', exist_ok=True)
!git log --oneline -1 | tee /content/test/kosu.log
!python -m src.pipeline --girdi /content/data/raw/images/test --haric results/veri/test_cikarilanlar.txt --ap \
    --cikti /content/test/son_islemli --son-islemsiz-cikti /content/test/son_islemsiz \
    --dis "{KOK}/weights/dis_bulucu_final.pt" --tani "{KOK}/weights/tani_bulucu_final.pt" 2>&1 | tee -a /content/test/kosu.log

sayi = [len(list(Path(f'/content/test/{k}').glob('*.json'))) for k in ('son_islemli', 'son_islemsiz')]
print('rapor sayıları:', sayi)   # [164, 164] beklenir
if sayi == [164, 164]:
    shutil.make_archive('/content/nihai_test_raporlar', 'zip', '/content/test')
    shutil.copy('/content/nihai_test_raporlar.zip', YEDEK)
    print('Drive yedeği:', YEDEK)
else:
    print('BEKLENMEYEN SAYI: hiçbir şeyi yeniden koşmadan önce çıktıyı incele')
```

### Hücre 5: değerlendirme

```python
for kosu in ['son_islemli', 'son_islemsiz']:
    !python -m src.eval --bolme test --raporlar /content/test/{kosu} --gt /content/data/raw/test_label \
        --csv results/dentex_test/sonuclar.csv --kosu {kosu} 2>&1 | tee -a /content/test/kosu.log
shutil.copy('results/dentex_test/sonuclar.csv', f'{KOK}/outputs/nihai_test_sonuclar.csv')
shutil.copy('/content/test/kosu.log', f'{KOK}/outputs/nihai_test_kosu.log')
!cat results/dentex_test/sonuclar.csv
from google.colab import files
files.download('results/dentex_test/sonuclar.csv'); files.download('/content/test/kosu.log')
```

## 3. Koşudan sonra

- [x] `sonuclar.csv` depoya kondu (`results/dentex_test/`)
- [x] `sonuclar.csv`'de `DuyarlilikDegiyor` satırları var (periapikal lezyon 12/53); K4'e bildirim `docs/BULGULAR.md` K6 → K4 satırı (2026-12-15)
- [x] Komut çıktısı (`kosu.log`) aşağıdaki "Nihai koşu" başlığına eklendi (K6-F2)
- [ ] Yarışma kıyas tablosu `yarisma_kiyasi.md`, "yaklaşık" etiketiyle (K6-F4)
- [x] K3'e rapor yedeğinin yolu bildirildi (`docs/BULGULAR.md` K6 → K3 satırı, 2026-12-15)

## Nihai koşu

2026-12-15 (koşu günü öne alındı; ağırlıklar ve eşikler 12 Aralık'ta donmuştu). Colab CPU, tek sekme, kod `917b0a9` (`main`).
Ön kontrol §1 tamam: iki MD5 tuttu, 250 görüntü + 250 etiket, `--haric` ile 86 görüntü çıkarıldı.
Küretaj kararı A (§1): "derin çürük" testte etiketsiz, bu yüzden duyarlılığı `0/0` ve puanlanmaz.

Komut (hücre 4, tek seferlik; ayrıntı §2):

```
python -m src.pipeline --girdi /content/data/raw/images/test --haric results/veri/test_cikarilanlar.txt --ap \
    --cikti /content/test/son_islemli --son-islemsiz-cikti /content/test/son_islemsiz \
    --dis <KOK>/weights/dis_bulucu_final.pt --tani <KOK>/weights/tani_bulucu_final.pt
python -m src.eval --bolme test --raporlar /content/test/<kosu> --gt /content/data/raw/test_label \
    --csv results/dentex_test/sonuclar.csv --kosu <son_islemli|son_islemsiz>
```

Çıktı: 164 + 164 rapor, 5.135 bulgu (`conf_ap`), dişsiz bulgu yok, hata yok. Rapor yedeği Drive'da
`<KOK>/outputs/nihai_test_raporlar.zip`; sonuçlar ve günlük `<KOK>/outputs/nihai_test_sonuclar.csv`, `nihai_test_kosu.log`.
Tam günlük: `results/dentex_test/kosu.log`. Sayıların kaynağı: `results/dentex_test/sonuclar.csv` (DENTEX test, 164 görüntü).

| Düzey | Son işlemli AP | AP50 | Son işlemsiz AP | AP50 |
|---|---|---|---|---|
| Kadran | 0,3974 | 0,5945 | 0,3974 | 0,5945 |
| Numara | 0,2274 | 0,3282 | 0,2335 | 0,3353 |
| Tanı | 0,3736 | 0,5513 | 0,3736 | 0,5513 |
| Ortalama | 0,3328 | 0,4914 | 0,3348 | 0,4937 |

Sınıf başına duyarlılık (conf >= 0,35; iki koşuda aynı):

| Sınıf | IoU >= 0,5 | değiyor |
|---|---|---|
| çürük | 152/479 (0,3173) | 264/479 (0,5511) |
| derin çürük | 0/0 | 0/0 |
| periapikal lezyon | 10/53 (0,1887) | 12/53 (0,2264) |
| gömülü diş | 150/168 (0,8929) | 151/168 (0,8988) |

Val ile aynı yönde: son işlem numara AP'sini artırmadı (0,2274 son işlemli, 0,2335 son işlemsiz). Sonuçlara bakılarak eşik,
ağırlık ya da ölçüt değiştirilmedi.

## Prova (val, 2026-12-13)

Kod `acb7356` (PR #57), Colab CPU, dondurulmuş ağırlıklar (ikisinin MD5'i tuttu), val 50 görüntü, `--bolme val`.
50 rapor, 1532 bulgu (`conf_ap`), dişsiz bulgu yok. Test görüntüsü indirilmedi.

| Koşu | Düzey | AP | AP50 |
|---|---|---|---|
| son işlemli | kadran | 0.4060 | 0.6228 |
| son işlemli | numara | 0.2859 | 0.4505 |
| son işlemli | tanı | 0.3475 | 0.5430 |
| son işlemli | ortalama | 0.3465 | 0.5388 |
| son işlemsiz | numara | 0.2877 | 0.4541 |
| son işlemsiz | ortalama | 0.3471 | 0.5400 |

Sınıf başına duyarlılık (conf >= 0.35): çürük 44/101, derin çürük 15/32, periapikal lezyon 4/9, gömülü diş 36/40;
toplam 99/182. K3'ün dondurma ölçümüyle (`results/tani_bulucu/final_agirlik.md`: AP 0.347, AP50 0.540) uyumlu.

## Prova 2 (val, 2026-12-13): "değiyor" ölçütü

Kod `252c23f` (PR #66), Colab, dondurulmuş ağırlıklar (ikisinin MD5'i tuttu), val 50 görüntü, `--bolme val`.
50 rapor, 1532 bulgu, dişsiz bulgu yok; hatasız çalıştı. AP değerleri ve IoU duyarlılığı ilk provayla aynı.
İlk denemede val zip'indeki `val_0-checkpoint.png` de açıldığı için 51 rapor oluştu ve değerlendirme durdu;
dosya silinip yeniden koşuldu. Test görüntüsü indirilmedi.

| Sınıf (conf >= 0.35) | IoU >= 0.5 | değiyor |
|---|---|---|
| çürük | 44/101 | 64/101 |
| derin çürük | 15/32 | 16/32 |
| periapikal lezyon | 4/9 | 4/9 |
| gömülü diş | 36/40 | 36/40 |

Sayılar son işlemli ve son işlemsiz koşuda aynı. Val sayılarıdır; test sonucu ya da Tufts kıyası olarak kullanılmaz.
