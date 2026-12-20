# PROJECT_STATUS — Panoramik Röntgende Diş Tanısı ve Uzman Karşılaştırması

> Ekibin ortak referansı. **Herkes yalnızca kendi `K<n>` satırlarını günceller** (bkz. `docs/EKIP_KURALLARI.md`).
> Son yapısal güncelleme: 2026-12-01 · Yapının sahibi: K6

## 0. Durum işaretleri (güncelleme sistemi)

| İşaret | Anlamı | Kim koyar |
|---|---|---|
| ⬜ | Başlamadı | — |
| 🟦 | Devam ediyor | görev sahibi |
| 🟨 | Kod/çıktı hazır, test veya kanıt eksik | görev sahibi |
| ✅ | Bitti: testler geçti, kanıtlar plan dosyasında | görev sahibi |
| ⛔ | Engelli (§7'ye kayıt açılır) | görev sahibi |
| ⏭️ | Ertelendi / kapsam dışı (ekip kararıyla) | K6, toplantı kararıyla |

**Akış:** kişi kendi `plans/K<n>.md` dosyasında adımları `[x]` + kanıt ile işaretler → testler geçince ve kanıtlar yazılınca buradaki satırı ✅ yapar. Merge için onay gerekmez.
Bir kişinin işini **başka biri** 🟨/✅ yapamaz. Tüketen kişi, girdiyi kendi planında "girdi doğrulandı" olarak işaretler.

## 1. Proje özeti

- **Amaç:** Panoramik röntgende her dişi bulup FDI numarası vermek ve hastalıklı dişe dört tanıdan birini koymak (çürük, derin çürük, periapikal lezyon, gömülü diş); sonra modeli Tufts'ta yeniden eğitmeden test edip tanı koyduğu dişleri radyoloğun göz izleme haritasıyla karşılaştırmak.
- **Araştırma soruları:** S1 doğru mu biliyor · S2 başka hastanede çalışıyor mu · S3 doğru sebeple mi biliyor. Hipotezler H1–H4 (proje belgesi s.2).
- **Kapsam:** Araştırma prototipi; klinik iddia yok. Süt dişi, implant, kist, kemik kaybı vb. kapsam dışı.
- **Takvim:** 1 Aralık (Salı) – 28 Aralık 2026. Haftalar Salı–Pazartesi.
  - H1 1–7 Ara · Veri ve ilk eğitimler
  - H2 8–14 Ara · Uçtan uca sistem
  - H3 15–21 Ara · Test ve analiz — **Kilometre taşı: Aşama 1 tamam, 16 Aralık** ✅ (nihai DENTEX testi 15 Aralık'ta koşuldu: `results/dentex_test/`; K6-F)
  - H4 22–28 Ara · Rapor ve sunum — **Teslim 28 Aralık**
- **Başarı düzeyleri:** Asgari = uçtan uca sistem + DENTEX test + yarışma kıyası · Hedef = + Tufts duyarlılığı + göz oranı analizi ve testleri · İleri = + kutuya özgü Grad-CAM, öğrenci kıyası, CLAHE deneyi.

## 2. Ekip ve görev paketleri

| Kişi | Rol | İsim | Branch öneki | İnceleme eşi (ops.) | Genel durum | İlerleme | Sıradaki iş |
|---|---|---|---|---|---|---|---|
| K1 | Veri ve ön işleme | _(ekip yazar)_ | `k1/` | K2 | 🟦 | %94 | ✅ K1-F/H, K1-G1/G2 (temiz kurulum, iki koşu); sırada K1-I2 (24 Ara teslim) ve K1-I3 (prova) |
| K2 | Diş bulucu ve numaralandırma | Mehmet Emre Erdoğan | `k2/` | K3 | 🟦 | %84 | ✅ zorunlu işlerin hepsi (dondurma, S10, rapor, sunum teslimi); kalan: K2-H3 prova; K2-C1/C2, F1, J1 için K6 ⏭️ kararı |
| K3 | Tanı bulucu, birleştirme ve rapor | _(ekip yazar)_ | `k3/` | K4 | 🟦 | %89 | ✅ K3-E (test hata analizi 20 Ara), ✅ K3-H1 (`K3_sunum.md` test sayılarıyla, 20 Ara); ✅ K3-G rapor bölümü test sonuçlarıyla, ✅ K3-I2 ana rapor birleştirildi (20 Ara); sırada makale (IEEE, Türkçe) ve K3-H3 prova (final sunum + makale 22 Ara 09:30) |
| K4 | Tufts ve dış test | _(ekip yazar)_ | `k4/` | K5 | 🟦 | %97 | Tufts dış testi, DENTEX ile karşılaştırma, rapor bölümü ve sunum içeriği bitti; K6'nın sunum geri bildirimi uygulandı (19 Ara). Periapikal duyarlılık: DENTEX test 12/53 = 0,226, Tufts 46/217 = 0,212; belirgin düşüş gösterilemedi. Sırada: K4-H3 prova (sunum tarihi bekleniyor) |
| K5 | Göz analizi ve istatistik | _(ekip yazar)_ | `k5/` | K6 | 🟦 | %92 | K5-F bitti (14 Ara; H3 ve H4-dis Holm sonrası reddedildi, plan sapması yok). Rapor bölümü (H1) ve sunum içeriği (I1, slayt 11–12) tamamlandı (15 Ara). K6'nın 18 Ara sunum geri bildirimi uygulandı (20 Ara). H4 ek analizi (D-25) yapılmadı (isteğe bağlıydı, K6 kararıyla bırakıldı). Sırada: sunumun K6'ya teslimi (I2, 24 Ara), prova (I3) |
| K6 | Altyapı, değerlendirme, sunum, koordinasyon | _(ekip yazar)_ | `k6/` | K1 | 🟦 | %84 | ✅ K6-D, ✅ K6-F, ✅ K6-K; 18 Ara: README güncellendi, S1 sürüm 2 (D-27), slayt 13 düzeltildi, izlenebilirlik tur 1c; 19 Ara: taslak slayt 9–10 K4'ün güncel içeriğine göre yenilendi; 20 Ara: sunum tarihi 22 Ara 09:30; taslakta kapak ve slayt 8 test skoru dolduruldu, ilk final sürümü (`sunum/final/sunum_v1`); slayt 11–12 K5'in güncel içeriğine göre yenilendi, D-25 satırı güncellendi; 20 Ara: final sunum yeniden tasarlandı (14 slayt, ortak düzen; slayt 5–6 düzeltmeleri uygulandı); sırada prova (K6-J6), K6-J4, K6-J5, K6-I1 tur 2 ve K6-I3 |

> "İlerleme" yüzdesi `python .claude/skills/proje-yoneticisi/scripts/ilerleme.py --hepsi` ile plan dosyalarındaki checkbox'lardan hesaplanır; elle tahmin yazılmaz.

### Görev paketleri (ayrıntılı adımlar kişinin plan dosyasında)

| ID | Paket | Sahip | Hafta / son gün | Bağımlı olduğu | Engellediği | Durum |
|---|---|---|---|---|---|---|
| K1-A | DENTEX indirme + JSON alan adlarının belgelenmesi | K1 | H1 · 2 Ara | — | K1-B | ✅ |
| K1-B | Pilot dönüşüm (~50 görüntü) | K1 | H1 · 3 Ara | K1-A, K6-B | K2-C, K3-B (pilot) | ✅ B1; B2/B3 ⏭️ (K6 kararı 13 Ara) |
| K1-C | Tam dönüşüm + FDI görsel kontrol (20 görüntü) | K1 | H1 · 4 Ara | K1-B | K2-C, K3-B (tam) | ✅ |
| K1-D | Sızıntı kontrolü (MD5 + algısal hash) + sınıf istatistikleri | K1 | H1 · 5 Ara | K1-C | K6-F | ✅ |
| K1-E | CLAHE deneyi (ileri düzey) | K1 | H2 · 14 Ara | K1-C, K2-A, K3-B (karşılaştırma için tanı eğitimi) | — | ✅ |
| K1-F | Tufts hata analizi panelleri + sesli düşünme | K1 | H3 · 21 Ara | K4-E, K2-I, S8 | rapor | ✅ `results/hata_analizi/secilen_ornekler.csv` (18 örnek, `seed=42`), 18 panel + `ozet_tablo.csv` Drive `<KOK>/outputs/hata_analizi/` altında, `notebooks/07_hata_analizi.ipynb` |
| K1-G | Temiz Colab'da README'ye göre baştan çalıştırma | K1 | H4 · 24 Ara | K6-D, README | teslim | ✅ G1 ve G2 tamam (`docs/TEMIZ_KURULUM_TESTI.md`, koşu 1 ve 2) |
| K1-H | Rapor bölümü | K1 | H4 · 23 Ara | K1-D/E/F | K3-I | ✅ `rapor/bolumler/K1_veri.md` (DENTEX + CLAHE + EigenCAM + Tufts hata analizi + kaynaklar) |
| K1-I | Sunum içeriği teslimi (tablolar, 1–2 slayt özeti, görseller) + prova | K1 | H4 · 24 Ara | K1-H | K6-J | 🟦 I1 (`rapor/bolumler/K1_sunum.md`) teslim taslağı hazır; prova bekleniyor |
| K1-J | EigenCAM sarmalayıcısı + katman seçimi (DENTEX val) — K6'dan devredildi | K1 | H2 · 14 Ara | K2-C veya K3-B ağırlığı | K2-I | ✅ |
| K2-A | Ortam, `src/train` sarmalayıcısı, coco8 duman testi, resume testi | K2 | H1 · 2 Ara | K6-A (requirements) | K3-B, K1-E | ✅ |
| K2-B | Son işlem kuralları + birim testleri (sentetik) | K2 | H1 · 4 Ara | S4 tanımı | K6-D | ✅ |
| K2-C | Pilot eğitim → ilk tam eğitim (YOLOv8s, 32 sınıf) | K2 | H1 · 7 Ara | K1-B, K1-C | K2-D | 🟨 C3 (Hafta 1 `dis_v8s_1024`, val mAP50 0.940) ve C4 (eğitim eğrisi) tamam; pilot C1/C2 gereksiz kaldı |
| K2-D | agnostic NMS + son işlemli/son işlemsiz AP | K2 | H2 · 12 Ara | K2-B, K2-C, K6-C | K2-E | ✅ `results/dis_bulucu/son_islem_karsilastirma.csv`, `son_islem_etkisi.csv` (son işlem: 8 düzeltme / 24 bozma, F1 0.913 → 0.906) |
| K2-E | `esik_dis.yaml` seçimi + ağırlık dondurma | K2 | H2 sonu · 15 Ara | K2-D | K6-F, K4-E | ✅ `dis_bulucu_final.pt` (= h1, MD5 `results/dis_bulucu/final_agirlik.md`) + `configs/esik_dis.yaml` (conf 0.35) donduruldu 12 Ara |
| K2-F | (ops.) mosaic açık/kapalı, imgsz 1280 | K2 | H3 | K2-C | — | ⏭️ K6 kararı, 2026-12-13: isteğe bağlı, GPU kotası doldu |
| K2-G | Rapor bölümü | K2 | H4 · 23 Ara | K2-E | K3-I | ✅ `rapor/bolumler/K2_dis_bulucu.md` |
| K2-H | Sunum içeriği teslimi + prova | K2 | H4 · 24 Ara | K2-G | K6-J | 🟦 H1, H2 ✅ (`rapor/bolumler/K2_sunum.md`, `<KOK>/outputs/K2_dis_bulucu_sunum.pptx`); H3 prova bekliyor |
| K2-I | Tufts dikkat haritaları (S10) — K6-G'den devredildi | K2 | H3 · 18 Ara | K1-J, K4-B | K5-F, K1-F | ✅ 1000/1000 harita (`tani_bulucu_final.pt`, `model.15`), S10 denetimi geçti; `<KOK>/outputs/dikkat_eigencam_tufts.zip` (açınca `eigencam/<kimlik>.npy`) |
| K2-J | (ops.) Kutuya özgü Grad-CAM (30–50 tespit) — K6-H'den devredildi | K2 | H3–H4 | K1-J | — | ⏭️ K6 kararı, 2026-12-13: isteğe bağlı, GPU kotası doldu |
| K3-A | Birleştirme + rapor JSON/görsel + şema doğrulayıcı (sentetik) | K3 | H1 · 4 Ara | S4, S6 tanımı | K6-D, K4-E | ✅ |
| K3-B | Tanı bulucu pilot → ilk tam eğitim + `tani_tahmin()` (S5) | K3 | H1 · 7 Ara (`tani_tahmin` 11 Ara) | K2-A, K1-B, K1-C | K3-C, K6-D | ✅ B1, B3, B4, B5 bitti; B2 ⏭️ (K6 kararı 13 Ara) |
| K3-C | Sınıf başına sonuçlar, karışıklık matrisi, çürük+derin birleşik | K3 | H2 · 12 Ara | K3-B, K6-C | K3-D | ✅ |
| K3-D | `esik_tani.yaml` (rapor eşiği + IoU eşiği) + ağırlık dondurma | K3 | H2 sonu · 15 Ara | K3-C, K2-C (ara ağırlık; IoU taraması için) | K6-F, K4-E | 🟦 ✅ `tani_bulucu_final.pt` (= h1) + `configs/esik_tani.yaml` (conf_rapor 0.35, iou 0.3) donduruldu 12 Ara; D4 pipeline 5/5 rapor geçti |
| K3-E | DENTEX hata analizi + kâhin deneyi | K3 | H3 · 20 Ara | K3-D, K6-F | rapor | ✅ E2 kâhin (val); E1/E3 test (20 Ara): `results/dentex_hata/hata_turleri_test.csv`, `ornekler_test/` (23 görsel) |
| K3-F | (ops.) Gradio demo | K3 | H4 | K6-D | sunum | ✅ `demo/app.py` (15 Ara) |
| K3-G | Rapor bölümü | K3 | H4 · 23 Ara | K3-E | K3-I | ✅ `rapor/bolumler/K3_tani_rapor.md` (val 12 Ara; DENTEX test sonuçları §8.4–8.5, 20 Ara) |
| K3-H | Sunum içeriği teslimi + prova | K3 | H4 · 24 Ara | K3-G | K6-J | 🟦 ✅ H1 (`K3_sunum.md`, slayt 8 DENTEX test skoruyla, 20 Ara); H2 teslim, H3 prova |
| K3-I | Ana rapor birleştirme (iskelet 21 Ara, birleştirme 26 Ara) — K6-I2'den devredildi | K3 | H3–H4 · 26 Ara | herkesin rapor bölümü (23 Ara) | K6-I, teslim | ✅ I1 (15 Ara), I2 `rapor/ana_rapor.md` (20 Ara, `python -m src.report.ana_rapor`; final sunum 22 Ara'ya öne çekildi) |
| K4-A | Tufts klasör yapısı belgesi | K4 | H1 · 3 Ara | Tufts erişimi | K4-B, K5-B | ✅ |
| K4-B | `src/tufts/yukle.py` (S8) + testler | K4 | H1 · 7 Ara | K4-A | K5-B, K5-C, K2-I | ✅ |
| K4-C | Kategori eşleme tablosu | K4 | H2 · 9 Ara | K4-A | K4-D | ✅ |
| K4-D | Koordinat hizalama + doğru/yanlış/kaçırılan kuralı (GT ile test) | K4 | H2 · 14 Ara | K4-B, K4-C | K4-E | ✅ |
| K4-E | Modeli Tufts'ta çalıştır + kategori başına duyarlılık (S9) | K4 | H3 · 18 Ara | K6-D, K2-E, K3-D, K4-D | K5-F, K1-F | ✅ 1000/1000 geçerli rapor (Drive `<KOK>/outputs/tufts_rapor/`), `results/tufts/` S9 CSV'leri (sürüm 2), `dusus.csv` (18 Ara): "değiyor" kuralıyla DENTEX test 0,226, Tufts 0,212, fark 0,014 (%95 −0,095 – 0,152) |
| K4-F | (koşullu) Tufts FDI numaralandırma doğruluğu | K4 | H3 | K4-A (FDI var mı?) | — | ✅ `results/tufts/numara_dogrulugu.csv` (13 Ara): bulunma %88,7, numara doğruluğu %91,5, kadran %99,7 |
| K4-G | Rapor bölümü | K4 | H4 · 23 Ara | K4-E | K3-I | ✅ `rapor/bolumler/K4_tufts.md` (18 Ara; §8.2 ve yorum DENTEX test sonucuyla tamamlandı) |
| K4-H | Sunum içeriği teslimi + prova | K4 | H4 · 24 Ara | K4-G | K6-J | 🟦 H1, H2 ✅ `rapor/bolumler/K4_sunum.md` (19 Ara; K6 geri bildirimi uygulandı, 3 görsel, görselsiz sürüm var); H3 prova sunum tarihini bekliyor |
| K5-A | Göz oranı fonksiyonu + testler (sentetik) | K5 | H1 · 3 Ara | — | K5-C | ✅ |
| K5-B | Ortalama göz haritası (bir-dışarıda) + merkez haritası | K5 | H1 · 7 Ara | K4-B | K5-C | ✅ B1, B2 (`src/analysis/taban.py`); B3 Colab: 1000/1000 harita 1615 × 840 doğrulandı, 5 röntgende taban harita görseli Drive'da (D-17) |
| K5-C | Dört grup analizi — Tufts maskeleriyle provası | K5 | H2 · 11 Ara | K5-A, K5-B, K4-B | K5-F | ✅ C1 `src/analysis/gruplar.py`, C3 kutu grafiği şablonu; C2 Colab provası (204 periapikal görüntü, akıl sağlığı kontrolü beklenen yönde; `rapor/bolumler/K5_goz_analizi.md` §4.7) |
| K5-D | Mann–Whitney U, Wilcoxon, Holm, bootstrap (görüntü düzeyinde) | K5 | H2 · 13 Ara | K5-A | K5-F | ✅ D1 önceden kayıtlı test planı (`results/analiz/test_plani.md`); D2–D4 `src/analysis/istatistik.py` + `tests/test_analiz_istatistik.py` (24 test geçti) |
| K5-E | Harita benzerlik ölçütleri CC/SIM/KL (+ varsa NSS/AUC) | K5 | H2 · 14 Ara | K4-B | K5-F | ✅ E1–E2 (`src/analysis/benzerlik.py` CC/SIM/KL + 14 test; KL ε = 2.2e-16, `test_plani.md` §6); E3 ⏭️ (K6 kararı, 2026-12-13: bakış noktası yok, NSS/AUC raporlanmaz) |
| K5-F | Gerçek model çıktılarıyla analiz | K5 | H3 · 20 Ara | K4-E, K2-I | rapor | ✅ F1–F5 (14 Ara, S9 sürüm 2, ana tanım V6, plan sapması yok): `results/analiz/goz_orani_gruplar.csv` (12 satır) + `.png`, `goz_orani_dis.csv`, `testler.csv` (5 doğrulayıcı test, Holm sonrası hepsi reddedildi), `testler_ayrinti.csv`; H3 r = +0,80, H4-dis r = +0,71; Colab çıktıları yerelde yeniden hesaplanıp birebir doğrulandı |
| K5-G | (koşullu) Öğrenci göz verisiyle tavan kıyası | K5 | H3 | K4-A (öğrenci verisi var mı?) | — | ✅ G1 (keşif, tek gözlemci): 998 röntgen (2 boş öğrenci haritası V3 ile dışlandı); `results/analiz/ogrenci_benzerlik.csv`, `g1_ogrenci_testleri.csv` |
| K5-H | Rapor bölümü | K5 | H4 · 23 Ara | K5-F | K3-I | ✅ H1 (15 Ara): `rapor/bolumler/K5_goz_analizi.md` yöntem, önceden kayıtlı plan, sonuçlar §4.1–4.8, §5 Tartışma, `### Sınırlılıklar`; ana raporun yazım kurallarına uygun (PR #71), ana listede olmayan 5 künye bölüm sonunda (K3 taşıyacak) |
| K5-I | Sunum içeriği teslimi + prova | K5 | H4 · 24 Ara | K5-H | K6-J | 🟦 I1 ✅ (15 Ara): `rapor/bolumler/K5_sunum.md` slayt 11–12, sayılar ve kaynakları, 4 olası soru; K6 geri bildirimi uygulandı (20 Ara); I2 teslim (24 Ara) ve I3 prova bekliyor |
| K6-A | `requirements.txt` sürüm sabitleme, `.gitignore`, README iskeleti, PR şablonu (depo + `main` koruması + davetler depo sahibinde, yapıldı) | K6 | H1 · 1–2 Ara | — | herkes | ✅ |
| K6-B | `src/common` (fdi, sabitler, yollar, deney_kaydi) + test | K6 | H1 · 1 Ara | — | K1-B, herkes | ✅ |
| K6-C | DENTEX değerlendirme kodunu çalışır hale getirme | K6 | H1 · 7 Ara | K1-C | K2-D, K3-C, K6-F | ✅ |
| K6-D | Uçtan uca `src/pipeline.py` (S7) | K6 | H2 · 13 Ara | K2-B, K3-A, K2-D (`dis_tahmin`, 12 Ara), K3-B (`tani_tahmin`, 11 Ara) | K4-E, K1-G, K6-F | ✅ |
| K6-F | **Nihai DENTEX test koşusu (tek sefer) + yarışma kıyas tablosu** | K6 | H3 · **16 Ara** | K2-E, K3-D, K1-C, K1-D, K6-C, K6-D | Aşama 1 | ✅ nihai test koşuldu (15 Ara, tek koşu, 164 görüntü, `results/dentex_test/`); kıyas "yaklaşık"; Aşama 1 kilometre taşı ✅ |
| K6-I | `deneyler.csv` birleştirme + rapordaki sayıların CSV'ye izlenebilirliği + teslim listesi (ana raporu K3-I birleştirir) | K6 | H4 · 27 Ara | K3-I, K1-G | teslim | 🟦 I1 tur 1 yapıldı (15 Ara, `sunum/izlenebilirlik_kontrolu.md`: tutarsızlık yok; `results/deneyler.csv` birleştirildi); 1c (18 Ara) tutarsızlık yok, teslim listesi ön durumu aynı dosyada; I3 ön kontrolü ve tur 2 (ana rapor üzerinde) 20 Ara (aynı dosya); tur 2 24–27 Ara |
| K6-K | Rapor bölümü (ana rapor bölüm 5: akış, DENTEX değerlendirmesi, test protokolü) | K6 | H4 · 23 Ara | K6-F | K3-I | ✅ K1 (17 Ara): `rapor/bolumler/K6_altyapi_degerlendirme.md`, Tablo 1–3 sayıları CSV ile betikle doğrulandı; K3 birleştirmeye alacak |
| K6-J | **Sunum:** iskelet/şablon, içerik toplama, birleştirme, tasarım-akış tutarlılığı, prova planı ve provalar (22 Ara 09:30) | K6 | H2–H4 · 22 Ara 09:30 | K1-I … K5-I (24 Ara), K3-I | sunum | 🟦 J1 (şablon), J2 (duyuru), J3 (prova planı) bitti; J4: geri bildirimler verildi (13 ve 18 Ara); J5: 14 slaytlık taslak `sunum/taslak/sunum_taslak.pptx` (18 Ara; slayt 9–10 19 Ara'da yenilendi), K3 test sayıları, düzeltmeler ve kapak bilgileri bekleniyor |

## 3. Bağımlılık grafiği

```mermaid
flowchart LR
  subgraph H1[Hafta 1]
    K6A[K6-A/B requirements + ortak modül] --> K1B
    K1A[K1-A indirme] --> K1B[K1-B pilot]
    K1B --> K1C[K1-C tam dönüşüm]
    K1C --> K1D[K1-D sızıntı + istatistik]
    K2A[K2-A eğitim sarmalayıcısı] --> K2C
    K1B --> K2C[K2-C diş bulucu eğitimi]
    K1C --> K2C
    K2A --> K3B
    K1B --> K3B[K3-B tanı eğitimi]
    K2B[K2-B son işlem - sentetik]
    K3A[K3-A birleştirme + rapor - sentetik]
    K3B --> K3T[K3-B5 tani_tahmin]
    K4A[K4-A Tufts yapısı] --> K4B[K4-B Tufts yükleyici]
    K5A[K5-A göz oranı - sentetik]
    K1C --> K6C[K6-C DENTEX değerlendirme]
  end
  subgraph H2[Hafta 2]
    K2C --> K2D[K2-D NMS + son işlem skoru] --> K2E[K2-E eşik + dondur]
    K3B --> K3C[K3-C sınıf sonuçları] --> K3D[K3-D eşikler + dondur]
    K2B --> K6D[K6-D pipeline]
    K3A --> K6D
    K3T --> K6D
    K2D --> K6D
    K4B --> K4D[K4-D doğru/yanlış kuralı]
    K4A --> K4C[K4-C kategori eşleme] --> K4D
    K4B --> K5B[K5-B ortalama harita] --> K5C[K5-C dört grup provası]
    K5A --> K5D[K5-D istatistik]
    K4B --> K5E[K5-E benzerlik ölçütleri]
    K2C --> K1J[K1-J EigenCAM + katman]
    K3B --> K1J
    K3B --> K1E
    K1C --> K1E[K1-E CLAHE]
  end
  subgraph H3[Hafta 3]
    K2E --> K6F[K6-F nihai test 16 Ara]
    K3D --> K6F
    K1D --> K6F
    K6D --> K6F
    K6D --> K4E[K4-E Tufts dış test]
    K2E --> K4E
    K3D --> K4E
    K4D --> K4E
    K1J --> K2I[K2-I Tufts dikkat haritaları]
    K4B --> K2I
    K1J --> K2J[K2-J ops. Grad-CAM]
    K4E --> K5F[K5-F gerçek analiz]
    K2I --> K5F
    K4E --> K1F[K1-F hata panelleri]
    K2I --> K1F
    K6F --> K3E[K3-E DENTEX hata + kâhin]
  end
  subgraph H4[Hafta 4]
    K5F --> K3I[K3-I ana rapor birleştirme]
    K3E --> K3I
    K1F --> K3I
    K3I --> K6I[K6-I sayı izlenebilirliği + teslim listesi]
    K6D --> K1G[K1-G temiz kurulum testi]
    K1G --> K6I
    K3I --> K6J[K6-J sunum birleştirme + prova]
    K1I[K1-I … K5-I sunum içerikleri 24 Ara] --> K6J
  end
```

**Kritik yol:** K1-A → K1-C → K2-C → K2-D → K2-E → K6-F (16 Ara) ve K2-E/K3-D → K4-E → K5-F → K3-I → K6-J (sunum). Bu zincirdeki bir gecikme herkesin H3 işini kaydırır; ilk haftada en çok izlenecek paketler **K1-C** ve **K2-C**'dir.

**Paralel çalışma garantisi:** Hafta 1'de kimse başkasını beklemez: K2-A/K2-B, K3-A, K5-A ve K6-A/B veri gerektirmez; K4-A yalnızca Tufts dosyalarını gerektirir.

## 4. Arayüz (entegrasyon) durumu

| Sözleşme | Üreten → Tüketen | Teslim hedefi | Durum | Doğrulayan tüketen |
|---|---|---|---|---|
| S0 ortak modül | K6 → herkes | 1 Ara (bugün; K1-B ve K2-A buna bağlı) | ✅ | — |
| S1 YOLO verisi (pilot) | K1 → K2, K3 | 3 Ara | ⏭️ pilot set üretilmedi, tam veri kullanıldı | — |
| S1 YOLO verisi (tam) | K1 → K2, K3 | 4 Ara | ✅ Colab `/content/data/yolo/` + `results/veri/donusum_bilgisi.json` | — |
| S2 sızıntı raporu | K1 → K6 | 5 Ara | ✅ `results/veri/{cakisma_raporu.csv,test_cikarilanlar.txt,sizinti_notu.md}` | — |
| S3 istatistikler | K1 → K3 | 5 Ara | ✅ `results/veri/{sinif_dagilimi.csv,goruntu_boyutlari.csv}` | — |
| S4 diş tahmini + son işlem (`son_islem` 4 Ara, `dis_tahmin` 12 Ara, ağırlık 15 Ara) | K2 → K3, K6 | 4 / 12 / 15 Ara | ✅ `son_islem` (#9), `dis_tahmin` (#11) `main`'de; ağırlık `dis_bulucu_final.pt` + `configs/esik_dis.yaml` donduruldu 12 Ara | — |
| S5 tanı tahmini (`tani_tahmin` 11 Ara, ağırlık 15 Ara) | K3 → K6 | 11 / 15 Ara | 🟦 `tani_tahmin` (#24) `main`'de; ağırlık `tani_bulucu_final.pt` donduruldu 12 Ara (MD5 `results/tani_bulucu/final_agirlik.md`) | — |
| S6 rapor JSON'u | K3 → K4, K5, K6 | 4 Ara (kod) | ✅ kod `main`'de (#4); örnek `results/tani_bulucu/ornek_rapor.json` | — |
| S7 pipeline | K6 → K4, K1, K3 | 13 Ara | ✅ `src/pipeline.py` `main`'de; gerçek ağırlıklarla çalıştı | K4 (1000 Tufts raporu), K1 (temiz kurulum, `docs/TEMIZ_KURULUM_TESTI.md`) |
| S8 Tufts yükleyici | K4 → K5, K6, K1 | 7 Ara | ✅ `main`'de (#6, #7); 1000 gerçek görüntüde rapor, 5 görüntüde gözle kontrol. `dentex_tani` `configs/kategori_esleme.yaml`'dan (yalnız periapikal; perikoronal yalnız `kesif=True` ile). K5'e not K4-D birleştirme isteğinde | — |
| S9 Tufts eşleşme CSV | K4 → K5, K1 | 18 Ara | ✅ `results/tufts/eslesme.csv` ve `duyarlilik.csv` dondurulmuş modelle (13 Ara, K4-E2); S9 sürüm 2 (D-22): isteğe bağlı `en_cok_ortusen` sütunu eklendi (13 Ara, mevcut raporlardan, model yeniden çalıştırılmadan; doğru 56 satırın 32'si True) | — |
| S10 dikkat haritaları (Tufts üzerinde) | K2 → K5, K1 (K1'in `eigencam_haritasi()` fonksiyonuyla; 14 Ara) | 18 Ara | ✅ 1000 harita, `<KOK>/outputs/dikkat_eigencam_tufts.zip` (tek arşiv: paylaşılan klasöre dosya dosya yazmak Colab'da her dosyada ayrı klasör açıyordu). Not: 5 örneğin 3'ünde tepe noktası kenarda (EigenCAM kenar etkisi) | — |
| S11 deney kaydı | herkes → K6 | sürekli | ⬜ | — |
| S12 analiz sonuçları | K5 → K6 | 20 Ara | ✅ `harita_benzerlik.csv` (K5-F3, 13 Ara); `goz_orani_gruplar.csv` (sürüm 2, `harita` sütunu, 12 satır) ve `testler.csv` (14 Ara; sona `plan_sapmasi` sütunu, bütün satırlarda boş; sözleşmeye eklendi: S12 sürüm 3, D-26, 2026-12-15) | — |

## 5. Ortak teknik kararlar

| # | Karar | Gerekçe | Kaynak / tarih |
|---|---|---|---|
| D-01 | İki dedektör (diş 32 sınıf, tanı 4 sınıf) + birleştirme; tek 128 sınıflı model yok | Çoğu numara×tanı sınıfına çok az örnek düşer | Proje belgesi s.4 |
| D-02 | YOLOv8s, `imgsz=1024`, `seed=42`, `fliplr=0.0` zorunlu, `degrees=5` | Yatay çevirme FDI etiketini bozar; panoramikler 2500–3000 px | s.5 |
| D-03 | Sınıf = (kadran−1)×8 + (diş−1); tek kaynak `src/common/fdi.py` | Herkes aynı fonksiyonu kullanır | s.4 |
| D-04 | Diş bulucu 634'lük numaralandırma setiyle (%90/%10); tanı bulucu resmi 705/50/250 | Sağlıklı diş numaraları sadece 634'lük sette | s.3, s.5 |
| D-05 | Çıkarımda `agnostic_nms=True`, sonra kural tabanlı son işlem; sonuçlar son işlemli/son işlemsiz iki satır | Aynı dişe iki numara sorunu | s.6, s.16 |
| D-06 | İki güven eşiği: AP için 0.001, rapor için val'de seçilen | Karışırsa skor ya da rapor bozulur | s.16 |
| D-07 | Tanı kutusu ↔ diş kutusu: en yüksek IoU; < 0.3 ise en yakın merkez + `dusuk_guven` | DENTEX tanı kutusu dişin tamamını çevreler, bu yüzden diş kutusuyla IoU anlamlıdır; düşük örtüşmede yedek yöntem gerekir | s.6 |
| D-08 | Test seti yalnızca nihai modelde, bir kez, K6 tarafından | Test sızıntısını önlemek | s.5, s.12 |
| D-09 | Tufts'ta "değiyor" kuralı; ana dış test ölçütü duyarlılık | DENTEX kutusu dişin tamamı, Tufts maskesi lezyon | s.7 |
| D-10 | Ana Aşama 2 ölçütü diş bazında göz oranı; dikkat haritaları ikincil | Dikkat aracı çalışmazsa ana analiz korunur | s.6 |
| D-11 | Ağırlıklar her dönem Drive'a; `resume=True` | Colab kesintileri | s.12 |
| D-12 | Deney kaydı kişi başına ayrı CSV, K6 birleştirir | Tek CSV'ye 6 kişi yazınca merge çakışması olur | Bu plan, 2026-12-01 |
| D-13 | Sızıntı kontrolüne MD5'e ek olarak algısal hash (pHash) | MD5 yeniden kaydedilmiş/yeniden boyutlanmış kopyaları yakalamaz | Bu plan, 2026-12-01 |
| D-14 | İstatistikte bootstrap ve testler **görüntü düzeyinde** kümelenmeyi hesaba katar (bkz. K5 planı) | Aynı röntgendeki dişler bağımsız değil | Bu plan, 2026-12-01 |
| D-15 | Merge için onay gerekmez; herkes kendi PR'ını testler geçince merge eder, ✅'yi kendisi koyar. Arayüz değişikliğinde kullanan kişiye haber verilir. | Ekip hızı; esneklik isteği | Ekip kararı, 2026-12-01 |
| D-16 | Proje sonu sunumunu K6 hazırlar, ekip birlikte sunar. Her kişi içeriğini (tablolar, 1–2 slaytlık özet, görseller) `rapor/bolumler/K<n>_sunum.md` ile **24 Aralık** (sunum 22 Aralık olduğu için 20 Aralık itibarıyla hemen)'ta K6'ya teslim eder. Sunum tarihi: 22 Aralık 2026 Salı, 09:30 (belli olunca K6 yer tutucuları doldurur). | Tek elden tutarlı tasarım ve akış; sahiplik kuralı bozulmadan teslim | Koordinatör kararı, 2026-12-01 |
| D-17 | Sunum, rapor ve slayt dosyalarına Tufts röntgeni, maskesi veya göz haritası içeren görsel konmaz; gerekiyorsa Drive'da kısıtlı paylaşımda kalır (`<KOK>/outputs/sunum/K<n>/`), kullanım lisans şartına göre ekip/danışmanla teyit edilir | Tufts lisansı: veri depoya, rapor eklerine, açık klasörlere girmez | Proje belgesi + Kural 8, 2026-12-01 |
| D-18 | K6 yükü sunum nedeniyle dengelendi: EigenCAM + katman seçimi K1'e (K6-E → K1-J); Tufts dikkat haritaları ve (ops.) Grad-CAM K2'ye (K6-G → K2-I, K6-H → K2-J); ana rapor birleştirme K3'e (K6-I2 → K3-I). K6 sayı izlenebilirliği ve teslim listesini tutar. | K1 H2–H3'te, K2 H3'te, K3 H3'te en boş; K6 H4'te sunumla dolu | Koordinatör kararı, 2026-12-01 |
| D-19 | Pipeline'ın çağırdığı iki çıkarım fonksiyonu sözleşmeye eklendi: `dis_tahmin()` (K2, S4) ve `tani_tahmin()` (K3, S5). `tani_tahmin()` önceki planlarda dosya olarak vardı, adım olarak yoktu | S7 çağırabilsin diye | Bu plan, 2026-12-01 |
| D-20 | Diş bulucu hiç diş bulmazsa S6'da `dis` ve `dis_kutusu` `null` olabilir (`dusuk_guven: true`); K4 bu bulguda `kutu_*` olarak tanı kutusunu yazar ve `dis_fdi`'yi boş bırakır; K5 `kaynak=model` + boş `dis_fdi` satırlarını diş bazlı hesaba almaz, sayısını raporlar | K3-A1'de zaten böyle; S6 örneği ve K4/K5 kodu bunu varsaymıyordu | Bu plan, 2026-12-01 |
| D-21 | S6 rapor dosya adı: `<görüntü adı, uzantısız>.json`; `goruntu` alanı uzantılı dosya adı. Mevcut davranışın yazıya dökülmesi; sözleşme sürümü değişmedi | K4'ün sorusu (`docs/BULGULAR.md` 2026-12-02); `rapor_yaz` zaten böyle yazıyor | K6, 2026-12-03 |
| D-22 | S9'a isteğe bağlı `en_cok_ortusen` sütunu eklendi (S9 sürüm 2) | Bir lezyon 2–3 diş kutusuna değebiliyor; aynı lezyon grupta birden fazla sayılmasın | K4 ve K5 önerisi, K6 onayı, 2026-12-13 |
| D-23 | S10'da dikkat haritaları tek arşivde: `<KOK>/outputs/dikkat_eigencam_tufts.zip` (S10 sürüm 2) | Teslim edilen biçim bu; harita biçimi değişmedi | K5 isteği, K2 teyidi, K6, 2026-12-13 |
| D-24 | S12 göz oranı grup tablosuna `harita` sütunu (S12 sürüm 2); üç harita tek dosyada | Sayılar tek dosyadan izlenebilsin | K5 önerisi, K6 onayı, 2026-12-13 |
| D-25 | H4 için kenar maskesi ve yumuşatma analizi (yalnızca keşif) kararlaştırılmıştı; **yapılmadı** (20 Ara): isteğe bağlıydı, 20 Aralık'a yetişmedi, K5 bıraktı. Sonuç üretilmedi, H4'ün kayıtlı sonucu değişmedi (`results/analiz/test_plani.md` §7) | Düşük benzerliğin kenar şeridinden kaynaklanıp kaynaklanmadığı sorusuna cevap vermek | K5 sorusu, K6 kararı, 2026-12-13 |
| D-26 | S12 `testler.csv`'ye isteğe bağlı son sütun `plan_sapmasi` (S12 sürüm 3) | Önceden kayıtlı test planı her sapmanın `testler.csv`'de ayrı bir sütunda yazılmasını istiyor; ilk 8 sütun değişmedi | K5 isteği, K6 onayı, 2026-12-15 |
| D-27 | S1 veri setlerinin kökü Colab diski: `/content/data/yolo/` (S1 sürüm 2) | Kod ve defterler veriyi zaten orada üretiyor; Drive'dan binlerce küçük dosya okumak yavaş. K1 yazılı onay verdi; K2/K3'ten itiraz kaydı yok | K6 kararı, 2026-12-18 |
| D-28 | DENTEX'ten türetilen etiketli görseller depoda kalır; yanlarında kaynak atfı ve CC BY-NC-SA 4.0 lisans notu bulunur. Ham veri, Tufts görselleri ve ağırlıklar yine depoya girmez | Raporun dayandığı örnekler depoda görülebilsin; K1 "kalsın" önerdi | K6 kararı, 2026-12-19 |

## 6. Veri seti ve model bilgileri

**DENTEX (MICCAI 2023)** — kaynak: proje belgesi s.2–3. İndirme: `huggingface_hub.snapshot_download` (`datasets.load_dataset` çalışmaz). Hugging Face sayfası: `ibrahimhamamci/DENTEX` (önceki konuşmadan; K1 ilk gün doğrular).

| Alt set | Görüntü (belgeye göre) | Ölçülen (K1 doldurur) |
|---|---|---|
| Kadran etiketli | 693 | indirilmedi (kullanılmıyor) |
| Diş numarası etiketli | 634 | 634 (571 train / 63 val) |
| Tam etiketli (kadran+numara+tanı) | 1005 (705/50/250) | 705 / 50 / 250 → sızıntı sonrası test **164**. Val zip'inde ek `val_0-checkpoint.png` = `val_0.png` kopyası, atlandı |
| Etiketsiz | 1571 | indirilmedi |
| Sınıf başına kutu sayısı (4 tanı) | **belgede yok** | train: çürük 2189, derin çürük 578, periapikal lezyon 158, gömülü diş 604 (en büyük/en küçük 13.9) → `results/veri/sinif_dagilimi.csv` |
| JSON alan adları (`category_id_1/2/3`?) | "gibi" — doğrulanmadı | `category_id_1/2/3` doğru, **0 tabanlı**. Test etiketleri farklı şemada (LabelMe, 8 sınıf, **derin çürük yok**) |
| 634 ↔ 250 test çakışması | bilinmiyor | **85 MD5 aynı** (+1 tanı eğitimiyle) → 86 testten çıkarıldı; val'in 18'i enum'da → `results/veri/sizinti_notu.md` |
| Görüntü çözünürlükleri | "2500–3000 px geniş" | genişlik 1976–3139 px (1553 görüntü) → `results/veri/goruntu_boyutlari.csv` |

Lisans: CC BY-NC-SA 4.0, atıf zorunlu. Boyut ≈ 11.8 GB.

**Tufts Dental Database** — 1000 görüntü, bölme yok, tamamı dış test. Erişim başvuruyla; belgeye göre ekipte erişim var. Veri depoya **konmaz**.

| Bilinmeyen (K4-A doldurur) | Durum |
|---|---|
| Göz haritası formatı (görüntü mü, fiksasyon listesi mi), çözünürlüğü | ✅ Hazır gri ısı haritası (JPEG); bakış noktası ve zaman bilgisi **yok**. 1000/1000 harita röntgenle aynı boyutta (1615 × 840), ölçekleme gerekmiyor. Üretim yöntemi belgelenmemiş → `docs/TUFTS_VERI_YAPISI.md` §3, §4, §10.2 (K4, 2026-12-01) |
| Öğrenci etiketleri / göz kayıtları var mı | ✅ Var: öğrenci maskesi, gri göz haritası ve açıklaması (1000'er). K5-G açılır. Öğrenci sayısı belgelenmemiş → §7, §10.4 |
| Diş maskelerinde FDI numarası var mı | ✅ Numara var, ama **Evrensel sistemde** (1–32, süt dişleri A–T), JSON'da; **FDI çevirisi gerekiyor**. Diş kutusu sırası `[y1, x1, y2, x2]` → §5, §10.1 |
| Anormallik kategorileri listesi ve DENTEX eşlemesi | ✅ Liste: konuma göre Periapical 217 · Non-Odontogenic 105 · Pericoronal 48 · Inter-Radicular 4 nesne, normal 660 görüntü. **Çürük ve derin çürük kategorisi yok.** Eşleme K4-C'de karara bağlandı (`docs/KATEGORI_ESLEME.md`): periapikal ana analiz; perikoronal ↔ gömülü diş yalnızca keşif (K6, 13 Ara: sonuç görüldükten sonra ana analize alınmaz). Danışmana soru bilgi amaçlı açık (BULGULAR 2026-12-01) → §6, §10.3 |
| Sesli düşünme metinlerinin formatı | ✅ Ayrı dosya yok; `expert.json` ve `student.json` içindeki `Description` alanı (düz metin), `External ID` ile eşleşir → §8 |

**Modeller:** Diş bulucu `dis_bulucu_final.pt` (K2) · Tanı bulucu `tani_bulucu_final.pt` (K3) · Dikkat: EigenCAM (tüm görüntü), Grad-CAM (ops., 30–50 tespit) (EigenCAM: K1, Tufts haritaları ve Grad-CAM: K2).

| Model | Son doğrulama skoru | Deney ID | Drive yolu |
|---|---|---|---|
| Diş bulucu | val mAP50 0.940 / mAP50-95 0.558 (63 görüntü); rapor eşiğinde F1 0.913 | `dis_v8s_1024` | `<KOK>/weights/dis_bulucu_final.pt` |
| Tanı bulucu | — | — | — |

## 7. Engeller kaydı

| Tarih | Kişi | Engel | Etkilediği paketler | Çözüm / sahibi | Durum |
|---|---|---|---|---|---|
| | | | | | |

## 8. Açık sorular ve belgedeki çelişkiler

1. **Yol haritası görseli "7 hafta" diyor**, metin 4 hafta (1–28 Aralık). Planlar metne (4 hafta) göre yapıldı.
2. **K2'nin ilk 3 gün K1'e dönüşümde yardım etmesi** "tek kodlama görevi = tek sahip" kuralına aykırı ve K2'yi bekletir. Yeni planda K2 bu sürede eğitim altyapısını ve son işlem kurallarını yazar; dönüşümün tek sahibi K1.
3. **"K2, K3, K6: nihai test"** ortak sahiplik içeriyordu. Yeni planda K2 ve K3 ağırlık+eşik dondurur, testi yalnızca K6 bir kez çalıştırır.
4. **Benzerlik ölçütleri** K6'dan K5'e taşındı (K6'nın yükü dengelendi; ölçütler K5'in istatistik işiyle aynı türden).
5. **Yarışma kıyası (K6-C4, 2026-12-03):** Kıyas doğrudan değil, "yaklaşık" diye raporlanacak. Açık test görüntülerinin adları resmi final konteynerindeki 250 adla uyumlu, ama açık test etiketleri farklı biçim ve sınıf listesinde ("derin çürük" yok) ve 86 görüntü sızıntı nedeniyle çıkarıldı (164 kaldı). Testte tanı düzeyinin nasıl raporlanacağı 16 Aralık'tan önce ekip kararı bekliyor. Ayrıntı: `src/eval/README.md`.
6. Önceki bir konuşmada hocanın önerdiği bir periapikal lezyon takviye veri seti (Hanoi) geçiyor; güncel proje belgesinde yok. Kapsamda değil; eklenecekse ekip kararıyla buraya yazılmalı.
7. ~~Sunum tarihi bilinmiyor~~ **Kapandı (20 Ara):** sunum 22 Aralık 2026 Salı, 09:30. İki prova 21 Aralık için önerildi (`sunum/prova_plani.md` §5). Süre sınırı hâlâ bilinmiyor.
8. **Tufts görseli içeren slaytlar:** Lisans, Tufts verisinin açık ortama çıkmasını yasaklıyor (Kural 8). Sunumda Tufts röntgeni/maskesi/göz haritası gösterilecekse izin ve paylaşım biçimi ekip/danışmanla teyit edilmeli; o zamana dek Tufts görselleri yalnızca Drive'da, kısıtlı erişimle tutulur.
9. **Çoklu sahipli `src/dikkat/` klasörü:** `eigencam.py` K1, `tufts_haritalari.py` ve `gradcam.py` K2'de. K2'nin kodu K1'in `eigencam_haritasi()` fonksiyonunu çağırır; imzası S10'da sabit.
10. **Tufts dış testinin kapsamı daraldı (K4 bulgusu, 2026-12-01):** Tufts'ta çürük ve derin çürük etiketi yok. K4'ün önerisi: ana dış test ölçütü periapikal lezyon duyarlılığı olsun (210 görüntüde 217 nesne); modelin çürük ve derin çürük tanıları yanlış alarm sayılmasın, "karşılaştırılacak etiket yok" notuyla ayrı raporlansın; raporda sınırlılık olarak yazılsın. **Ekip kararı bekliyor.** Ayrıntı: `docs/TUFTS_VERI_YAPISI.md` §6, §11.1.
11. **Perikoronal lezyon ↔ gömülü diş:** Eşleme yalnızca keşif analizi olarak sabitlendi (K4-C); ana dış teste girmiyor. Danışmana sorulacak: "Perikoronal lezyon etiketini gömülü diş tespitinin kanıtı olarak kullanabilir miyiz?" Ayrıntı: `docs/TUFTS_VERI_YAPISI.md` §10.3, §11.2.
