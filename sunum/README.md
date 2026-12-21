# Proje sonu sunumu

> **Sahibi:** K6. Sunumu K6 hazırlar, ekip birlikte sunar. Sunum tarihi: **22 Aralık 2026 Salı, 09:30**.
> Ayrıntılı adımlar: [plans/K6.md](../plans/K6.md) (K6-J).

## Araç

**Google Slides.** Altı kişi aynı anda düzenleyip yorum yazabilir. [sablon/sunum_sablonu.pptx](sablon/sunum_sablonu.pptx) Drive'a yüklenir, Google Slaytlar ile açılır ve *Dosya → Google Slaytlar olarak kaydet* ile ortak dosyaya çevrilir. Depoya yalnız dışa aktarımlar konur: `taslak/` altına `.pptx`, `final/` altına `.pptx` ve PDF yedek. Dışa aktarmadan önce Tufts kuralı uygulanır.

## Akış ve slayt bütçesi

Sunum **22 Aralık 2026 Salı, 09:30**; süre sınırı **henüz belli değil**. Aşağıdaki süreler **18 dakika varsayımıdır** (makaledeki yeni görseller için slayt 7, 9 ve 11 eklenmeden önce 15 dakikaydı); sınır netleşince bu tablo ve konuşmacı notları güncellenir.

| Slayt | Bölüm | Sunan | Süre (varsayım) |
|---|---|---|---|
| 1 | Kapak | K6 | 0,5 dk |
| 2 | Araştırma soruları (S1–S3) | K6 | 1,5 dk |
| 3–4 | Veri | K1 | 2 dk |
| 5–7 | Diş bulucu, numaralandırma ve eğitim eğrileri | K2 | 3 dk |
| 8–11 | Tanı, rapor eşiği, dental rapor ve hata örnekleri | K3 | 4 dk |
| 12–13 | Tufts dış test | K4 | 2 dk |
| 14–15 | Göz analizi | K5 | 2 dk |
| 16 | Sonuç ve sınırlılıklar | K6 | 2,5 dk |
| 17 | Atıflar | K6 | 0,5 dk |

Kişi başına en çok 2 slayt kuralı K2 (3) ve K3 (4) için aşıldı; slayt 7, 9 ve 11 makaledeki Şekil 7, 9–10 ve 16'dır. Süre sınırı 15 dakikaysa K3 slayt 9'u ve 11'i, K2 slayt 7'yi yedeğe alır.

## Görsel stil

- 16:9. Yazı tipi **Arial**; başlık 30 pt kalın, gövde 20 pt (en az 18 pt), kaynak ve alt not 11 pt.
- Renkler: lacivert `#12263F` (başlık, kapak zemini), mavi `#1F6FB2` (üst şerit), koyu gri `#222222` (metin), gri `#6B7280` (alt not).
- Her sonuç slaytında tek cümlelik ana mesaj, en çok 3 madde ve `Kaynak:` satırında CSV yolu.
- "Araştırma prototipi; klinik kullanım için değildir." notu slaytlarda kalır.

## Grafik stili

- Tanı renkleri rapor görselleriyle aynıdır (`src/report/rapor.py`): çürük `#E67E22`, derin çürük `#C0392B`, periapikal lezyon `#8E44AD`, gömülü diş `#27AE60`.
- Renk tek başına anlam taşımaz: çubuk ve çizgiler doğrudan etiketlenir.
- Çubuk grafiklerde eksen sıfırdan başlar; güven aralığı varsa gösterilir; ondalık basamak sayısı grafik içinde sabittir.
- Grafikte veri seti, bölme (val / test) ve görüntü sayısı yazar. Yarışma kıyası "yaklaşık" diye etiketlenir.

## Kim ne teslim eder

Her kişi içeriğini **24 Aralık**'ta, kendi dosyasında teslim eder:

| Kişi | Dosya | Bölüm |
|---|---|---|
| K1 | `rapor/bolumler/K1_sunum.md` | Veri |
| K2 | `rapor/bolumler/K2_sunum.md` | Diş bulucu |
| K3 | `rapor/bolumler/K3_sunum.md` | Tanı ve dental rapor |
| K4 | `rapor/bolumler/K4_sunum.md` | Başka hastanede çalışıyor mu? (Tufts) |
| K5 | `rapor/bolumler/K5_sunum.md` | Doğru sebeple mi biliyor? (göz analizi) |

İçerik: sonuç tabloları (CSV yolları), 1–2 slaytlık özet (tek cümlelik ana mesaj + en çok 3 madde), en çok 3 görsel, atıf. Şablon: [sunum_icerik_sablonu.md](sunum_icerik_sablonu.md).

## Klasörler

- `sablon/` ana slayt şablonu · `taslak/` birleştirilmiş taslaklar · `final/` son sürüm + PDF yedek · `prova_plani.md` sıra, süreler, olası sorular.
- `gizli/` Git'e girmez (`.gitignore`): Tufts görseli içeren slaytlar burada, yalnızca yerelde ya da Drive'da kısıtlı paylaşımda durur.

## Tufts kuralı (D-17)

Tufts röntgeni, maskesi veya göz haritası içeren hiçbir görsel depoya girmez. Sunumda gösterilecekse izin teyidi gerekir (`PROJECT_STATUS.md` §8 madde 8); o zamana kadar bu görseller Drive'da `<KOK>/outputs/sunum/K<n>/` altında kalır.
