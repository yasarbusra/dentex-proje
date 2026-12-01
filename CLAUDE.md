# CLAUDE.md — Panoramik Röntgen Ekip Projesi

Bu depo 6 kişilik (K1–K6) bir ekip projesidir. Claude Code bu depoda çalışırken:

1. **Kod yazmadan veya dosya değiştirmeden önce** kullanıcının kim olduğunu ve hangi görev üzerinde çalıştığını `proje-yoneticisi` Skill'inin "Adım 0 — Kimlik" kuralıyla belirle. Kimlik belirsizse sor; tahmin etme.
2. Kişinin yalnızca kendi planını (`plans/K<n>.md`), `PROJECT_STATUS.md`, `docs/ARAYUZLER.md` ve `docs/EKIP_KURALLARI.md`'yi temel al.
3. Dosya sahipliğine uy: `python .claude/skills/proje-yoneticisi/scripts/sahiplik.py --dosya <yol>`. Sahibi kullanıcı değilse değişiklik yapma; öneri + issue metni hazırla.
4. Arayüzleri (`docs/ARAYUZLER.md`) bozma. Fonksiyon adları, JSON alanları, CSV sütunları sabittir.
5. Veri (DENTEX ham, Tufts'un tamamı) ve ağırlıklar (`*.pt`) depoya girmez.
6. Test setinde ayar yapma; Tufts sonuçlarına bakarak eşik değiştirme; `fliplr` daima 0.
7. Bitti denen her iş gerçek dosya/test çıktısıyla doğrulanır.

Komutlar: `/durum`, `/gorev`, `/planim`, `/kontrol`, `/rapor`, `/engel`, `/entegrasyon` (veya `/proje-yoneticisi <mod>`).
