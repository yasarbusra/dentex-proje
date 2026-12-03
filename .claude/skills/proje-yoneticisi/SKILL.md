---
name: proje-yoneticisi
description: Panoramik röntgen (DENTEX + Tufts) ekip projesinin görev takibi. Bir ekip üyesi (K1–K6) durumunu, sıradaki görevini, planını, yaptığı işin kontrolünü, ilerleme raporunu, teknik engelini veya entegrasyon uyumunu sorduğunda; /durum, /gorev, /planim, /kontrol, /rapor, /engel, /entegrasyon komutlarında; ya da bu projede kod yazmaya başlamadan önce kullan.
argument-hint: "[durum|gorev|plan|kontrol|rapor|engel|entegrasyon] [ek açıklama]"
---

# proje-yoneticisi

Bu Skill, 6 kişilik ekipte **her kişinin yalnızca kendi görevini** takip etmesini sağlar. Kaynak dosyalar:

| Dosya | İçerik | Bu Skill ne yapabilir |
|---|---|---|
| `plans/K<n>.md` | Kişinin kendi planı (checkbox'lı adımlar) | Okur; **yalnızca o kişinin** dosyasında, kanıtla ve kullanıcının onayıyla `[x]` ve ilerleme bloğunu günceller |
| `PROJECT_STATUS.md` | Merkezi durum tablosu | Okur; yalnızca o kişinin `K<n>` satırlarını ve kendi engel kaydını, kullanıcının onayıyla günceller |
| `docs/ARAYUZLER.md` | Girdi/çıktı sözleşmeleri (S0–S12) | Okur |
| `docs/EKIP_KURALLARI.md` | Dosya sahipliği tablosu, git akışı | Okur |
| `docs/BULGULAR.md` | Ekip arası bulgular ve istekler | Okur; kullanıcının onayıyla yeni satır ekler ve kişiye yazılmış satırı kanıtla `kapandı` yapar |
| `scripts/ilerleme.py` | Checkbox'lardan ilerleme hesabı | Çalıştırır |
| `scripts/sahiplik.py` | Dosya sahipliği ve git ihlal kontrolü | Çalıştırır |

Betik yolları: `.claude/skills/proje-yoneticisi/scripts/…`, proje kökünden çalıştırılır.

**Mod seçimi:** `$ARGUMENTS`'ın ilk kelimesi mod adıdır (`durum`, `gorev`, `plan`, `kontrol`, `rapor`, `engel`, `entegrasyon`). Boşsa veya Skill kendiliğinden yüklendiyse kullanıcının isteğinden modu çıkar; çıkaramazsan `durum` uygula. Bu dosyadaki modlar `/proje-yoneticisi <mod>` ile, ya da `.claude/commands/` altındaki kısayollarla (`/durum`, `/gorev`, `/planim`, `/kontrol`, `/rapor`, `/engel`, `/entegrasyon`) çağrılır.

---

## Adım 0 — Kimlik (her modda ilk iş, atlanamaz)

1. Bu oturumda kullanıcı kimliğini **açıkça** söylediyse ("ben K3'üm") onu kullan.
2. Yoksa `.claude/kimlik.local` dosyasını oku. İçerik tam olarak `K1`…`K6` olmalı (boşluk/satır sonu hariç başka bir şey yok).
3. Güvenilirlik kontrolü: `git branch --show-current` çıktısı `k<n>/` ile başlıyorsa, `n` kimlik dosyasıyla **aynı** olmalı.
4. Şunlardan biri olursa **sor, tahmin etme**: dosya yok · içerik geçersiz · branch öneki farklı kişiyi gösteriyor · kullanıcı başka bir kimlik ima ediyor.
   - Soru: "Hangi ekip üyesisin? K1 (veri), K2 (diş bulucu), K3 (tanı + rapor), K4 (Tufts), K5 (göz analizi + istatistik), K6 (altyapı + değerlendirme + koordinasyon)"
   - Altı seçenek olduğu için çoktan seçmeli soru aracının seçenek sınırına takılabilir; o durumda düz metinle sor.
5. Cevap gelince `.claude/kimlik.local` dosyasına yalnızca `K<n>` yaz (bu dosya `.gitignore`'da; commit'lenmez). Kullanıcıya "Kimliğin K<n> olarak kaydedildi; değiştirmek için 'ben K<m>'yim' demen yeterli" de.
6. Kimlik belli olmadan **hiçbir kod yazma, dosya değiştirme veya görev önerme**.

Kimlik belirlendikten sonra yalnızca şunları oku: `plans/K<n>.md`, `PROJECT_STATUS.md`, `docs/ARAYUZLER.md`, `docs/EKIP_KURALLARI.md`, `docs/BULGULAR.md`. Başka kişilerin plan dosyalarını **okuma**; başkasının ilerlemesini merak eden mod (`rapor --ekip`) yalnızca `ilerleme.py --hepsi` sayılarını kullanır.

## Adım 1 — Sana yazılmış açık bulgular (durum, gorev ve kontrol modlarında Adım 0'dan hemen sonra)

`docs/BULGULAR.md`'de "Kime" sütununda `K<n>` geçen ve Durum'u `açık` olan satırları **çıktının en başında** şu tabloyla göster: `Tarih | Kimden | Bulgu | Gereken`. Satır yoksa "Sana yazılmış açık bulgu yok" yaz. Kişinin kendi yazdığı (Kimden = `K<n>`) açık satırların sayısını da ver. Dosya yoksa "docs/BULGULAR.md yok" yaz ve devam et.

---

## Mod: durum

1. Adım 0.
2. "Şu an hangi görev üzerinde çalışıyorsun?" — kullanıcı mesajında yoksa sor (tek kısa soru). Cevap planındaki bir adım kimliğiyle (ör. `K3-A2`) eşleşmiyorsa en yakın adımı öner ve onaylat.
3. `python .claude/skills/proje-yoneticisi/scripts/ilerleme.py --kim K<n> --json`
4. Planın "Benim sorumlu olduğum dosyalar" bölümündeki dosyaların varlığını kontrol et (`ls`/`git ls-files`). Drive yolları (`<KOK>/…`) Colab dışında kontrol edilemez → "doğrulanamadı (Drive)" yaz, varmış gibi gösterme.
5. Git durumu: `git branch --show-current`, `git status --short`, `git log --oneline -5`, `python …/sahiplik.py --kim K<n> --degisenler`.
6. Bağımlılıklar: planın "Benden beklenen girdiler" tablosu + `PROJECT_STATUS.md` §4 arayüz durumu. Girdi ✅/🟨 değilse **engel değil, bekleyen girdi** olarak yaz ve planda yazan geçici yolu öner.
7. Tamamlanan / devam eden / bekleyen ayrımı:
   - **Tamamlanan:** `[x]` + geçerli kanıt. Kanıtsız `[x]` → "kanıt eksik" diye ayrıca belirt.
   - **Devam eden:** kullanıcının söylediği adım + dosyası var ama `[ ]` olan adımlar.
   - **Bekleyen:** kalan `[ ]` adımlar.
8. Sıradaki görev = bağımlılığı karşılanmış ilk `[ ]` adım. Bağımlılığı karşılanmamışsa planda yazan "yoksa ne yaparım" yoluna veya bağımsız bir sonraki adıma geç. **Asla başka bir kişinin paketini önermezsin.**
9. Çıktı biçimi (aynen bu başlıklar):

```
- Ekip üyesi: K<n> — <rol>
- Sana yazılmış açık bulgular: <Adım 1 tablosu ya da "yok">
- Ana görev: <planın "Benim görevim" özeti, 1 cümle>
- Tamamlanan işler: <id + kısa ad, kanıtıyla>
- Devam eden işler: <...>
- Bekleyen işler: <paket bazında sayı + ilk 3 adım>
- Bağımlılıklar: <girdi — kimden — durum>
- Engeller: <PROJECT_STATUS §7'deki açık kayıtlar + git sahiplik ihlalleri; yoksa "yok">
- Sıradaki en önemli görev: <id — ad — neden şimdi>
- Tahmini kalan iş: <kalan adım sayısı, %; plandaki saat tahminlerinden kalan paketlerin toplamı>
- Güncellenmesi gereken dosyalar: <ör. plans/K<n>.md (K3-A2 kanıtı), PROJECT_STATUS.md K3 satırı; bitmiş işe bağlı açık BULGULAR satırı varsa o da>
```

10. Durum dosyalarını kendiliğinden değiştirme; "Güncellememi ister misin?" diye sor. Onay gelirse yalnızca `ilerleme.py --kim K<n> --yaz` ve kendi satırı.

## Mod: gorev

1. Adım 0, Adım 1. Hedef adım: kullanıcı belirttiyse o (yalnızca **kendi** planından), yoksa `ilerleme.py`'nin `siradaki` adımı. Kişiye yazılmış açık bir bulgu sıradaki adımı engelliyorsa ya da adımdan önce yapılması gerekiyorsa, onu adımdan önce açıkla.
2. Adımı plandaki metne sadık kalarak açıkla, sonra öğretici biçimde genişlet:
   - Amaç (bu adım projede neye hizmet ediyor, hangi sözleşmeyi besliyor)
   - Hangi dosyayı açacak / oluşturacak (sahiplik tablosunda kendisine ait olduğunu `sahiplik.py --dosya` ile doğrula)
   - Ortam (Colab CPU/GPU, Drive bağlama), kurulacak paketler
   - İlk çalıştırılacak kod (kısa, çalışır örnek)
   - Çıktıda ne görmeyi beklemeli
   - Hata alırsa nasıl teşhis edecek (en olası 2–3 hata)
   - Sonucu nereye kaydedecek; kanıt olarak ne yazacak
3. Kod yazmayı kullanıcı isterse: yalnızca kişinin sahibi olduğu dosyalara yaz. Başkasının dosyası gerekiyorsa → `docs/EKIP_KURALLARI.md` §4 şablonuyla issue metni hazırla, sahibini belirt, değişikliği yapma.
4. Belgede olmayan bir bilgiyi (DENTEX JSON alan adı, Tufts formatı vb.) uydurma; "K1-A3/K4-A3 ile doğrulanacak" de.
5. Adımın paketi `PROJECT_STATUS.md` §2'de ⬜ ise işe başlarken 🟦 yapılması gerektiğini söyle; kullanıcı onaylarsa kendi satırında yap (Değişmez kurallar → Çalışma döngüsü).

## Mod: plan

1. Adım 0. `plans/K<n>.md`'yi özetle: rol, paketler ve ilerlemeleri (`ilerleme.py`), bu haftanın adımları (`PROJECT_STATUS.md` §1 takvimiyle), teslim tarihleri.
2. Tam metin istenirse dosyayı olduğu gibi göster. Planı değiştirme isteği → "Kapsam değişikliği" kuralı (aşağıda).

## Mod: kontrol

Amaç: yapılan işi plan ve tamamlanma kriterlerine göre **gerçek dosya ve testlerle** doğrulamak.

1. Adım 0, Adım 1. Hangi adım/paket? (kullanıcı belirtmediyse son `[x]` olanlar + devam eden adım).
2. Her adım için:
   - Kanıt satırındaki dosya/commit gerçekten var mı?
   - İlgili testler: planın "Test etmem gerekenler" bölümündeki komutları çalıştır (ör. `pytest tests/test_birlestirme.py -q`). GPU/Drive gerektiren adımlar bu ortamda çalışmazsa "burada doğrulanamadı, Colab'da şu komutla doğrula: …" yaz.
   - Sözleşme uyumu: `docs/ARAYUZLER.md`'deki ilgili S-maddesiyle karşılaştır (fonksiyon imzası, JSON alanları, CSV sütunları).
   - Sahiplik: `sahiplik.py --kim K<n> --degisenler`.
   - Akademik disiplin: test setine erken bakılmış mı, eşik test setinde mi seçilmiş, `fliplr` sıfır mı, Tufts verisi depoya girmiş mi?
   - BULGULAR: Bu adımla kapanan, kişiye yazılmış bir satır varsa Durum'u `kapandı (tarih, kanıt)` yapılmış mı?
3. Sonuç tablosu: `adım | kriter | sonuç (geçti/kaldı/doğrulanamadı) | kanıt`.
4. Hepsi geçtiyse ve kullanıcı onaylarsa: kendi planında `[x]` + kanıt yaz, `ilerleme.py --yaz`. Paketin bütün adımları kanıtlıysa `PROJECT_STATUS.md`'de **kendi** satırını ✅ yap; test veya kanıt eksikse 🟨.
5. **Commit öncesi denetim (Çalışma döngüsü).** Değişen dosyalara (`git status --short`, `git diff --name-only main...HEAD`) bakarak üç kuralı denetle; her birini `kural | sonuç (tamam/eksik) | ne yapılmalı` tablosuyla ver:
   - **Başlangıç işareti:** Değişikliğin ait olduğu paket `PROJECT_STATUS.md` §2'de hâlâ ⬜ ise → eksik.
   - **Aynı commit'te işaretleme:** Değişiklikte kod, test veya sonuç dosyası var ama `plans/K<n>.md` değişmemişse; yeni `[x]` kanıtsızsa (`ilerleme.py --kim K<n>` "kanıtsız [x]" uyarısı); kişinin `PROJECT_STATUS.md` satırı (paket durumu, `ilerleme.py` ile aynı ilerleme yüzdesi, sıradaki iş) güncellenmemişse; ya da bu işle kapanan, Kime = `K<n>` olan bir BULGULAR satırı hâlâ `açık` ise → eksik.
   - **BULGULAR:** Değişiklik başkasının kullandığı bir arayüzü (S0–S12) etkiliyorsa, başkasının dosyasına dokunuyorsa ya da kullanıcı başka birine not, istek veya soru bırakmak istiyorsa, ama `docs/BULGULAR.md`'ye satır eklenmemişse → eksik. Eklenen satırda "Kime" ve "Gereken" boşsa ya da belirsizse → eksik.
   Eksik varsa commit'ten önce **uyar**, düzeltmeyi aynı değişikliğe eklemeyi öner; kullanıcı onaylarsa yap. İşaretlemeyi ayrı commit ya da ayrı görev olarak önerme.
6. **Merge:** Onay gerekmez; kişi kendi PR'ını merge eder. Merge'den önce testlerin geçtiğini ve `sahiplik.py --degisenler` çıktısının temiz olduğunu söyle. PR bir arayüzü (S0–S12) değiştiriyorsa, kullanan kişiye haber verilmesi gerektiğini hatırlat. Başkasının paketine ✅/🟨 koyma.

## Mod: rapor

1. Adım 0. Varsayılan: kişisel ilerleme raporu — dönem (bu hafta / başlangıçtan beri), biten paketler ve kanıtları, deney sonuçları (`results/deneyler/K<n>.csv` varsa), teslim edilen arayüzler, gecikmeler ve nedeni, gelecek hafta planı, riskler.
2. `--ekip` veya "ekip raporu" istenirse: `ilerleme.py --hepsi` + `PROJECT_STATUS.md` (arayüz durumu, engeller, kilometre taşları). Başkalarının plan dosyalarını açma; kişiler hakkında yorum yapma, yalnızca sayıları ve kayıtlı engelleri aktar.
3. Raporu sohbette ver. Dosyaya kaydedilmesi istenirse `rapor/ilerleme/K<n>_<YYYY-AA-GG>.md` (kişinin kendi yolu).

## Mod: engel

1. Adım 0. Engeli netleştir: hata mesajı, hangi adım, ne denendi, ne bekleniyordu.
2. Sınıflandır: (a) kendi kodunda hata, (b) ortam/GPU/Colab, (c) başkasının çıktısı/arayüz uyumsuzluğu, (d) veri belirsizliği, (e) yöntem/akademik soru.
3. 2–3 çözüm yolu öner; her biri için süre, risk ve kimin dosyasına dokunduğu. (c)'de çözüm daima issue + sözleşmeye dayalı geçici yol; başkasının dosyasını değiştirme.
4. Kullanıcı isterse `PROJECT_STATUS.md` §7'ye **kendi adıyla** bir engel satırı ekle; etkilenen paketleri belirt; ilgili kişiye gönderilecek mesaj/issue metnini hazırla (gönderme — kullanıcı gönderir).
5. Engel kritik yoldaysa (K1-C, K2-C, K2-E, K3-D, K6-F) bunu açıkça vurgula ve B planını planın/`PROJECT_STATUS.md` risk notlarından öner.

## Mod: entegrasyon

1. Adım 0. `docs/ARAYUZLER.md`'de kişinin **ürettiği** ve **tükettiği** sözleşmeleri listele.
2. Üretilenler için: dosya/fonksiyon var mı, imza ve alan adları sözleşmeyle aynı mı, örnek çıktı doğrulayıcıdan geçiyor mu (ör. S6 için `rapor_dogrula`, S8 için harita toplamı 1 ve boyut = röntgen boyutu, S9 için CSV sütunları, S10 için `.npy` şekli).
3. Tüketilenler için: kişinin kodu sözleşmedeki adları mı kullanıyor (ör. `fdi_to_sinif`'i kendisi yeniden tanımlamış mı)? Koordinat sistemi orijinal piksel mi?
4. Uyumsuzluk varsa: kimin düzeltmesi gerektiğini sahiplik tablosundan belirt; değişiklik sözleşmeyi bozuyorsa "üreten + tüketen + K6 onayı" gerektiğini hatırlat.
5. Sonucu tablo olarak ver: `sözleşme | rol (üretici/tüketici) | durum | sorun | sorumlu`.

---

## Değişmez kurallar

- **Kimlik belirsizse sor.** Kimliği git kullanıcı adından, dosya içeriğinden veya konuşma tarzından tahmin etme.
- **Başkasının görevini atama.** Kullanıcı başka kişinin işini yapmak isterse: bunun hangi kişiye ait olduğunu söyle, kapsam değişikliği sürecine yönlendir.
- **Başkasının dosyasına yazma.** Önce `sahiplik.py --dosya <yol>`; sahibi kullanıcı değilse değişikliği öner + sorumlu kişiyi belirt + issue metni hazırla.
- **Bulgular tek yerde:** Başka bir kişiyi ilgilendiren, işlem gerektiren her not `docs/BULGULAR.md`'ye satır olarak yazılır; PR açıklamasında yalnızca bu satıra gönderme yapılır. Bir satırı yalnızca "Kime" sütunundaki kişi kapatır: iş bittiği değişikliğin içinde, kanıtıyla. Satır silinmez.
- **Çalışma döngüsü** (`docs/EKIP_KURALLARI.md` §1 madde 12):
  - İşe başlarken `PROJECT_STATUS.md` §2'de üzerinde çalışılan paket 🟦 yapılır; kimin neyle uğraştığı görünür.
  - İş bitince bitirilen adımlar **aynı commit'te** planda kanıtıyla `[x]` yapılır, `PROJECT_STATUS.md`'deki kişi satırı güncellenir ve kişiye yazılmış ilgili BULGULAR satırı `kapandı (tarih, kanıt)` yapılır. İşaretleme ayrı bir commit ya da ayrı bir görev değildir.
  - Başkasını ilgilendiren, işlem gerektiren her şey `docs/BULGULAR.md`'ye kime yazıldığı ve ne yapması gerektiği açık olarak yazılır.
  - `/kontrol` commit'ten önce bu üçünü denetler (Mod: kontrol, adım 5).
- **Kanıtsız tamamlandı yok.** `[x]` için gerçek dosya, test çıktısı veya commit gerekir. Bir kişinin çıktısı başka birinin planında otomatik "tamamlandı" yapılmaz; tüketen kişi yalnızca "girdi doğrulandı" notu düşer.
- **Kapsam değişikliği:** Bir kişinin görevi değişirse aynı değişiklik hem `plans/K<n>.md` (adımlar + "Değişiklik günlüğü") hem `PROJECT_STATUS.md` §2 tablosu hem gerekiyorsa `docs/EKIP_KURALLARI.md` sahiplik tablosunda yapılır. Başka kişiyi etkiliyorsa K6 ve etkilenen kişinin onayı olmadan uygulanmaz; onay yoksa yalnızca öneri metni hazırla.
- **Uydurma yok.** Veri seti sayıları, alan adları, formatlar, yarışma skorları belgede veya ölçümde yoksa "bilinmiyor / doğrulanacak" yaz.
- **Akademik uyarılar:** test setinde ayar yapma, Tufts'ta eşik değiştirme, `fliplr>0`, aynı röntgendeki dişleri bağımsız sayma, göz haritasından zaman yorumu çıkarma, klinik iddia — bunlardan biri istenirse önce uyar.
- **Veri gizliliği:** Tufts dosyalarını ve DENTEX ham verisini depoya ekleyen bir `git add` önerme.
- Kullanıcıya yalnızca ne yapacağını değil **nasıl** yapacağını öğret: komut, beklenen çıktı, olası hata.
