"""Ana raporu bölüm dosyalarından üretir (K3-I2). İçeriğe dokunmaz; yalnız yapıyı birleştirir.

    python -m src.report.ana_rapor            # rapor/ana_rapor.md yazılır

Yapılanlar: başlıklar ana rapor numarasına çevrilir (bölüm `##`, alt başlık `###`, onun altı `####`), bölüm içi
`§4.2` ve "(8.6)" göndermeleri yeni numaraya çevrilir (başka belgeye gösterenler, ör. `test_plani.md §7`, değişmez),
"Tablo X" / "Şekil X" sırayla numaralanır, her bölümün `### Sınırlılıklar` alt başlığı 9. bölümde toplanır, bölüm
sonlarındaki kaynak notları atılır (künyeler `K3_cerceve.md` Kaynaklar'da). Değişen göndermeler ekrana yazılır.
"""
import re
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
B = KOK / "rapor" / "bolumler"

# (bölüm no, ad, [(dosya, alınacak üst başlıklar: None = hepsi, "-Ad" = Ad dışındakiler)])
PLAN = [
    (2, "Veri: DENTEX, sızıntı kontrolü ve ön işleme",
     [("K1_veri.md", ["DENTEX Veri Seti ve Kapsam", "YOLO Dönüşümü ve Anatomik Doğrulama",
                      "İki Aşamalı Veri Sızıntısı Kontrolü", "Sınıf Dengesizliği ve Görüntü Çözünürlükleri",
                      "CLAHE Ön İşleme Deneyi"])]),
    (3, "Diş bulucu ve numaralandırma", [("K2_dis_bulucu.md", "-Dikkat haritaları (Tufts)")]),
    (4, "Tanı bulucu, birleştirme ve dental rapor", [("K3_tani_rapor.md", None)]),
    (5, "Altyapı, uçtan uca akış ve DENTEX değerlendirmesi", [("K6_altyapi_degerlendirme.md", None)]),
    (6, "Tufts Dental Database'de dış test", [("K4_tufts.md", None)]),
    (7, "Dikkat haritaları",
     [("K1_veri.md", ["EigenCAM Dikkat Haritası ve Katman Seçimi", "Tufts Hata Analizi Panelleri"]),
      ("K2_dis_bulucu.md", ["Dikkat haritaları (Tufts)"])]),
    (8, "Uzman göz analizi ve istatistik", [("K5_goz_analizi.md", None)]),
]
SINIRLILIK = [("K1_veri.md", "Veri ve dikkat haritaları (bölüm 2, 7)"),
              ("K2_dis_bulucu.md", "Diş bulucu (bölüm 3)"),
              ("K3_tani_rapor.md", "Tanı bulucu ve dental rapor (bölüm 4)"),
              ("K6_altyapi_degerlendirme.md", "Altyapı ve DENTEX değerlendirmesi (bölüm 5)"),
              ("K4_tufts.md", "Tufts dış testi (bölüm 6)"),
              ("K5_goz_analizi.md", "Uzman göz analizi (bölüm 8)")]
KAYNAK_BASLIK = re.compile(r"^#{2,3} .*[Kk]aynak")
NUMARA = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+")
# § ile düz numara da (§4), parantezde yalnız noktalı numara ((8.6)); "(7 görüntü)", "(1) madde" değişmez
# Bölüm sahiplerinin metninde ana rapor yapısına bağlı kalan göndermeler (her biri tam bir kez geçmeli)
DUZELTME = [
    ("yorumlanır (bölüm 5.3).", "yorumlanır (§5.5.3)."),
    ("(Sınırlılıklar madde 5 ve 9)", "(§9.5, madde 5 ve 9)"),
]
GONDERME = re.compile(r"(§ ?)(\d+(?:\.\d+)?)(?=[\s,;:)–\-.]|$)|(\()(\d+\.\d+)(?=[\s,;:)–\-]|$)")


def bloklar(metin: str):
    """Dosya -> (gövde [düzey, başlık, satırlar], giriş satırları, sınırlılık satırları).
    Başlık satırı, hemen altındaki '>' notları ve kaynak bloğu atılır."""
    satirlar = metin.replace("\r\n", "\n").split("\n")
    i = 1
    while i < len(satirlar) and (satirlar[i].startswith(">") or not satirlar[i].strip()):
        i += 1
    giris, govde, sinir, kip = [], [], [], "giris"
    for s in satirlar[i:]:
        m = re.match(r"^(#{2,4}) (.*)$", s)
        if m:
            if KAYNAK_BASLIK.match(s):
                kip = "kaynak"
            elif m.group(2).strip() == "Sınırlılıklar":
                kip = "sinir"
            else:
                kip = "govde"
                govde.append([len(m.group(1)), m.group(2).strip(), []])
            continue
        if kip == "giris":
            giris.append(s)
        elif kip == "govde":
            govde[-1][2].append(s)
        elif kip == "sinir":
            sinir.append(s)
    return govde, giris, sinir


def secim(govde, ust, filtre):
    """Üst düzey başlık adına göre süzer; alt başlıklar üst başlığını izler."""
    if filtre is None:
        return govde
    dislama = isinstance(filtre, str)
    adlar = {filtre[1:]} if dislama else set(filtre)
    out, al = [], False
    for d, baslik, sat in govde:
        if d == ust:
            al = (NUMARA.sub("", baslik) in adlar) != dislama
        if al:
            out.append([d, baslik, sat])
    return out


def gonderme_cevir(satirlar, harita, dosya, log):
    """Bölüm içi göndermeleri çevirir; satırda '.md' sonrası gelen § (başka belge) atlanır."""
    def cevir(m):
        on, num = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        once = m.string[max(0, m.start() - 30):m.start()]
        if num not in harita or re.search(r"plan|STATUS|\.md", once):  # başka belgeye gönderme
            return m.group(0)
        log.append(f"{dosya}: {m.group(0)} -> {on}{harita[num]}")
        return f"{on}{harita[num]}"
    return [s if s.startswith("#") or re.search(r"\.md\b[^§]{0,40}§", s) else GONDERME.sub(cevir, s)
            for s in satirlar]


def bolum_yaz(no, ad, parcalar, log):
    out = [f"## {no}. {ad}", ""]
    k = 0
    for dosya, giris, govde in parcalar:
        ust = min((d for d, _, _ in govde), default=3)
        harita, m, parca = {}, 0, []
        if any(g.strip() for g in giris):
            parca += [*giris, ""]
        for d, baslik, sat in govde:
            eski = NUMARA.match(baslik)
            temiz = NUMARA.sub("", baslik)
            if d == ust:
                k, m = k + 1, 0
                yeni = f"{no}.{k}"
                parca.append(f"### {yeni} {temiz}")
            else:
                m += 1
                yeni = f"{no}.{k}.{m}"
                parca.append(f"#### {yeni} {temiz}")
            if eski:
                harita[eski.group(1)] = yeni
            parca += sat
        out += gonderme_cevir(parca, harita, dosya, log)
    return out


def numarala(satirlar):
    t = s_ = 0
    out = []
    for s in satirlar:
        m = re.match(r"^\*\*Tablo (\d+)\.\*\*", s)  # K6 kendi numarasını yazmış ("**Tablo 1.**")
        while "Tablo X" in s:
            t += 1
            s = s.replace("Tablo X", f"Tablo {t}", 1)
        if m:
            t += 1
            s = s.replace(m.group(0), f"**Tablo {t}.**", 1)
        s = s.replace("![Şekil X]", "![Şekil]")  # görsel alt metni; numarayı altındaki başlık alır
        while "Şekil X" in s:
            s_ += 1
            s = s.replace("Şekil X", f"Şekil {s_}", 1)
        out.append(s)
    return out


def cerceve():
    parca, ad = {}, None
    for s in (B / "K3_cerceve.md").read_text(encoding="utf-8").replace("\r\n", "\n").split("\n"):
        if s.startswith("## "):
            ad = s[3:].strip()
            parca[ad] = []
        elif ad:
            parca[ad].append(s)
    return {k: "\n".join(v).strip() for k, v in parca.items()}


def uret(log=None) -> str:
    c = cerceve()
    log = [] if log is None else log
    out = [f"# {c['Başlık']}", "",
           "**Bu bir araştırma prototipidir. Raporda klinik tanı iddiası yoktur; model hiçbir koşulda hekimin yerine geçmez.**",
           "", "## Özet", "", c["Özet"], "", "## 1. Giriş ve amaç", "", c["1. Giriş ve amaç"], ""]
    okunan = {}
    for no, ad, kaynaklar in PLAN:
        parcalar = []
        for dosya, filtre in kaynaklar:
            if dosya not in okunan:
                okunan[dosya] = bloklar((B / dosya).read_text(encoding="utf-8"))
            govde, giris, _ = okunan[dosya]
            ust = min(d for d, _, _ in govde)
            giris_al = filtre is None or isinstance(filtre, str)
            parcalar.append((dosya, giris if giris_al else [], secim(govde, ust, filtre)))
        out += bolum_yaz(no, ad, parcalar, log) + [""]
    out += ["## 9. Sınırlılıklar", "", "Her bölümün kendi sınırlılıkları, bölüm sırasıyla:", ""]
    for k, (dosya, ad) in enumerate(SINIRLILIK, 1):
        out += [f"### 9.{k} {ad}", "", *okunan[dosya][2], ""]
    out += ["## 10. Sonuç", "", c["10. Sonuç"], "", "## Kaynaklar", "", c["Kaynaklar"], "",
            "## Ek A. Terim sözlüğü", "", c["Terim sözlüğü"], ""]
    metin = "\n".join(numarala(out))
    for eski, yeni in DUZELTME:
        if metin.count(eski) != 1:
            raise ValueError(f"düzeltme {metin.count(eski)} kez bulundu (bölüm değişmiş olabilir): {eski}")
        metin = metin.replace(eski, yeni)
    return re.sub(r"\n{3,}", "\n\n", metin).rstrip() + "\n"


def main():
    log = []
    hedef = KOK / "rapor" / "ana_rapor.md"
    hedef.write_text(uret(log), encoding="utf-8", newline="\n")
    for satir in log:
        print("[gönderme]", satir)
    print(f"[yazıldı] {hedef}")


if __name__ == "__main__":
    main()
