# CLAUDE.md — Panoramik Röntgen Ekip Projesi

Bu depo 6 kişilik (K1–K6) bir ekip projesidir. Claude Code bu depoda çalışırken:

1. **Kod yazmadan veya dosya değiştirmeden önce** kullanıcının kim olduğunu ve hangi görev üzerinde çalıştığını `proje-yoneticisi` Skill'inin "Adım 0 — Kimlik" kuralıyla belirle. Kimlik belirsizse sor; tahmin etme.
2. Kişinin yalnızca kendi planını (`plans/K<n>.md`), `PROJECT_STATUS.md`, `docs/ARAYUZLER.md` ve `docs/EKIP_KURALLARI.md`'yi temel al.
3. Dosya sahipliğine uy: `python .claude/skills/proje-yoneticisi/scripts/sahiplik.py --dosya <yol>`. Sahibi kullanıcı değilse değişiklik yapma; öneri + issue metni hazırla.
4. Arayüzleri (`docs/ARAYUZLER.md`) bozma. Fonksiyon adları, JSON alanları, CSV sütunları sabittir.
5. Veri (DENTEX ham, Tufts'un tamamı) ve ağırlıklar (`*.pt`) depoya girmez.
6. Test setinde ayar yapma; Tufts sonuçlarına bakarak eşik değiştirme; `fliplr` daima 0.
7. Bitti denen her iş gerçek dosya/test çıktısıyla doğrulanır.
8. **Çalışma döngüsü** (`docs/EKIP_KURALLARI.md` §1 madde 12):
   - **İşe başlarken:** `PROJECT_STATUS.md` §2'de üzerinde çalışılan paketi 🟦 yap; kimin neyle uğraştığı görünsün.
   - **İş bitince:** Bitirilen adımları **aynı commit'te** `plans/K<n>.md`'de kanıtıyla `[x]` yap, `PROJECT_STATUS.md`'deki kendi satırını güncelle ve kişiye yazılmış ilgili `docs/BULGULAR.md` satırını `kapandı (tarih, kanıt)` yap. İşaretleme ayrı bir commit ya da ayrı bir görev değildir; ayrıca önerme.
   - **Başkasını ilgilendiren**, işlem gerektiren her şey (bulgu, istek, soru, haber verme) `docs/BULGULAR.md`'ye satır olarak yazılır; kime yazıldığı ("Kime") ve ne yapması gerektiği ("Gereken") açık olur.
   - Commit'ten önce `/kontrol` bu üçünü denetler ve eksikleri söyler.

Komutlar: `/durum`, `/gorev`, `/planim`, `/kontrol`, `/rapor`, `/engel`, `/entegrasyon` (veya `/proje-yoneticisi <mod>`).
