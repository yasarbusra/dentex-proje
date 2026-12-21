# Prova planı (taslak)

> **Sahibi:** K6. **Sunum tarihi:** 22 Aralık 2026 Salı, 09:30. Süreler **18 dakikalık sunum varsayımıdır**; süre sınırı belli olunca güncellenir.
> Slayt akışı ve stil: [README.md](README.md).

## 1. Konuşma sırası ve süreler

| Sıra | Slayt | Bölüm | Sunan | Süre | Bitişte saat |
|---|---|---|---|---|---|
| 1 | 1 | Kapak | K6 | 0,5 dk | 0:30 |
| 2 | 2 | Araştırma soruları | K6 | 1,5 dk | 2:00 |
| 3 | 3–4 | Veri | K1 | 2 dk | 4:00 |
| 4 | 5–7 | Diş bulucu, numaralandırma, eğitim eğrileri | K2 | 3 dk | 7:00 |
| 5 | 8–11 | Tanı, rapor eşiği, dental rapor, hata örnekleri | K3 | 4 dk | 11:00 |
| 6 | 12–13 | Tufts dış test | K4 | 2 dk | 13:00 |
| 7 | 14–15 | Göz analizi | K5 | 2 dk | 15:00 |
| 8 | 16 | Sonuç ve sınırlılıklar | K6 | 2,5 dk | 17:30 |
| 9 | 17 | Atıflar | K6 | 0,5 dk | 18:00 |

Soru-cevap süresi bu 18 dakikaya dahil değildir (varsayım).

Slayt 7, 9 ve 11 makaledeki yeni görsellerdir (Şekil 7, 9–10, 16). Süre sınırı 15 dakikaysa bu üçü yedeğe alınır (akışta gösterilmez, yalnızca soru gelirse açılır).

## 2. Geçiş cümleleri

Her kişi sözü bir cümleyle sıradakine bırakır. Cümleler öneridir.

| Kimden → kime | Cümle |
|---|---|
| K6 → K1 | "Bu soruları yanıtlamak için önce elimizdeki veriye bakalım." |
| K1 → K2 | "Veri hazır olunca ilk iş her dişi bulup numaralandırmak." |
| K2 → K3 | "Dişlerin yerini bildiğimize göre sırada tanı var." |
| K3 → K4 | "Peki model başka bir hastanenin verisinde de çalışıyor mu?" |
| K4 → K5 | "Son soru: model doğru sebeple mi biliyor?" |
| K5 → K6 | "Üç sorunun yanıtını ve sınırlarını toparlayalım." |

## 3. Olası sorular

Cevaplar provada netleşir; sayılar yalnızca CSV'den söylenir.

| Soru | Cevaplayan | Dayanak |
|---|---|---|
| Neden tek model yerine iki dedektör? | K2, K3 | `PROJECT_STATUS.md` D-01 |
| Eğitimde yatay çevirme neden kapalı? | K2 | D-02 |
| Test ve eğitim verisi arasında sızıntı var mıydı? | K1 | `results/veri/sizinti_notu.md` |
| Eşikler hangi veride seçildi? Test setine kaç kez bakıldı? | K6 | D-06, D-08 |
| Yarışma sonuçlarıyla kıyas neden "yaklaşık"? | K6 | `src/eval/README.md` |
| Tanı kutusu dişle nasıl eşleşiyor? Eşleşmezse ne oluyor? | K3 | D-07, D-20 |
| Tufts'ta neden her tanı sınıfı için sonuç yok? | K4 | `docs/TUFTS_VERI_YAPISI.md` §6 |
| Göz haritasından bakış sırası ya da süresi çıkarılabilir mi? | K5 | `docs/TUFTS_VERI_YAPISI.md` §3 |
| Aynı röntgendeki dişler istatistikte nasıl ele alındı? | K5 | D-14 |
| Bu sistem klinikte kullanılabilir mi? | K6 | Hayır: araştırma prototipi, klinik iddia yok |
| Neden `model.15` katmanı seçildi? CLAHE neden ana modele alınmadı? | K1 | `results/dikkat/katman_secimi.md`, `results/veri/clahe_karsilastirma.csv` |
| Son işlem skoru düşürüyorsa neden akışta? | K2 | `results/dis_bulucu/son_islem_etkisi.csv` |
| Derin çürük neden çürükle karışıyor? Birleştirilince ne oluyor? | K3 | `results/tani_bulucu/karisiklik_matrisi.csv`, `birlesik_skor.csv` |
| Eşik Tufts'ta düşürülseydi daha çok lezyon yakalanmaz mıydı? | K4 | D-06; test setinde ayar yapılmaz |
| Testte "küretaj" ve "derin çürük" nasıl ele alındı? | K6 | `src/eval/README.md`, `results/dentex_test/kosu_kaydi.md` |
| DENTEX → Tufts düşüşü hangi eşleşme ölçütüyle hesaplandı? | K4 | `rapor/bolumler/K4_tufts.md` §8.2 (iki veri setinde "değiyor" kuralı; 13 Ara) |
| Model dikkat haritası uzmanın bakışına neden benzemiyor? | K5 | `results/analiz/h4_benzerlik_testleri.csv`; EigenCAM sınıfa özgü değil |
| Dişler bağımsız değilken Mann–Whitney nasıl kullanıldı? | K5 | `results/analiz/test_plani.md`, D-14 |

Soru kime ait değilse K6 yanıtlayacak kişiyi söyler.

## 4. Teknik düzen

- **Ekranı paylaşan:** K6; slaytları da K6 ilerletir.
- **Yedek paylaşımcı:** belirlenecek. K1 önerilmişti; bağlantı ve performans sorunu riski nedeniyle başka birinin almasını istedi (17 Ara).
- **Dosyalar:** ortak Google Slaytlar dosyası; ayrıca `sunum/final/` altındaki `.pptx` ve PDF, paylaşımcıların bilgisayarında çevrimdışı hazır.
- **Bağlantı sorunu:** yerel PDF'ten devam edilir.
- **Demo:** planda yok. K3-F (isteğe bağlı) hazır olursa süresi ayrıca belirlenir.
- **Tufts görselleri:** yalnızca izin teyit edilirse gösterilir (`PROJECT_STATUS.md` §8 madde 8); depodaki yedek sürümde bulunmaz.

## 5. Provalar

| Prova | Zaman | Bakılacaklar |
|---|---|---|
| 1 | 21 Aralık Pazartesi (ilk yarı; öneri) | Süre ölçümü, akış, sayıların kaynağı, geçişler |
| 2 | 21 Aralık Pazartesi (akşam; öneri) | Son sürümle baştan sona, yedek plan denemesi, sorular |

Her provada doldurulur:

| Kişi | Hedef süre | Prova 1 | Prova 2 | Düzeltilecek |
|---|---|---|---|---|
| K1 | 2 dk | | | |
| K2 | 2 dk | | | |
| K3 | 2 dk | | | |
| K4 | 2 dk | | | |
| K5 | 2 dk | | | |
| K6 | 5 dk | | | |

**Süre aşılırsa:** önce slayt içindeki maddeler kısaltılır; sınırlılıklar slaytı çıkarılmaz.

## 6. Açık kalanlar

- Süre sınırı, soru-cevap süresi ve 21 Aralık prova saatleri.
- Yedek paylaşımcının belirlenmesi.
- Tufts görsellerinin gösterim izni.
