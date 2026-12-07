# Sunum içeriği teslim şablonu (K1–K5)

**Son teslim: 24 Aralık.** Geri bildirim 25 Aralık'ta verilir, düzeltmeler en geç 26 Aralık'ta gelir.

## Nasıl teslim edilir

1. Aşağıdaki "Doldurulacak bölüm"ü kendi dosyana kopyala: `rapor/bolumler/K<n>_sunum.md`. `sunum/` klasörüne yazma.
2. `< >` içindeki yerleri doldur. Geçerli olmayan satıra "yok" yaz, boş bırakma.
3. Kendi branch'inde PR aç ve birleştir.

| Kişi | Bölüm | Slaytlar |
|---|---|---|
| K1 | Veri | 3–4 |
| K2 | Diş bulucu ve numaralandırma | 5–6 |
| K3 | Tanı ve dental rapor | 7–8 |
| K4 | Tufts dış test | 9–10 |
| K5 | Göz analizi | 11–12 |

Slayt düzeni ve süreler: [README.md](README.md).

## Kurallar

- En çok **2 slayt**. Her slaytta **tek cümlelik ana mesaj** ve **en çok 3 madde**.
- Toplam **en çok 3 görsel**.
- Her sayının kaynağı bir CSV satırıdır: dosya yolunu ve hangi satır ile sütun olduğunu yaz. CSV'de olmayan sayı slayta girmez.
- Her sonuçta veri setini, bölmeyi (val / test) ve görüntü sayısını belirt.
- Tanı adları: `çürük`, `derin çürük`, `periapikal lezyon`, `gömülü diş`.
- Klinik iddia yazma; bu bir araştırma prototipidir.
- **Tufts (D-17):** Tufts röntgeni, maskesi ya da göz haritası içeren görsel depoya girmez. Bu görseli Drive'da `<KOK>/outputs/sunum/K<n>/` altına (kısıtlı paylaşım) koy ve buraya yalnızca yolunu yaz. Sayılar ve Tufts görseli içermeyen grafikler depoda olabilir.

---

## Doldurulacak bölüm

```markdown
# K<n> — <bölüm adı> · sunum içeriği

## Slayt 1: <başlık>
**Ana mesaj:** <tek cümle>
- <madde 1>
- <madde 2>
- <madde 3>

## Slayt 2: <başlık, yoksa bu bölümü sil>
**Ana mesaj:** <tek cümle>
- <madde 1>
- <madde 2>
- <madde 3>

## Sayılar ve kaynakları
| Slayttaki sayı | CSV yolu | Satır / sütun | Veri seti, bölme, görüntü sayısı |
|---|---|---|---|
| <ör. 0.00> | <results/.../dosya.csv> | <...> | <...> |

## Görseller (en çok 3)
| Dosya yolu (depo ya da Drive) | Ne gösteriyor | Hangi slayt | Tufts görseli içeriyor mu |
|---|---|---|---|
| <yol> | <...> | <1 / 2> | <evet / hayır> |

## Sınırlılık (tek cümle)
<bu bölümün sonucunu yorumlarken bilinmesi gereken>

## Atıf ve kaynak
<kullanılan veri seti, makale, araç; yoksa "yok">

## Gelmesi muhtemel soru
<soru> — cevaplayacak: <K<n>>
```
