#!/usr/bin/env python3
"""Kişisel plan dosyalarındaki checkbox'lardan ilerleme hesaplar.

Kullanım:
  python .claude/skills/proje-yoneticisi/scripts/ilerleme.py --kim K3            # metin özeti
  python .claude/skills/proje-yoneticisi/scripts/ilerleme.py --kim K3 --json     # makine okunur
  python .claude/skills/proje-yoneticisi/scripts/ilerleme.py --kim K3 --yaz      # plan başlığındaki ilerleme bloğunu günceller
  python .claude/skills/proje-yoneticisi/scripts/ilerleme.py --hepsi             # yalnızca sayılar (ekip özeti)

Kurallar:
  - Adım satırı:  "- [ ] **K3-A1** açıklama"  veya  "- [x] **K3-A1** açıklama"
  - Adımın altındaki "Kanıt:" satırı "_" ise ve adım [x] ise "kanıtsız" uyarısı verilir.
  - Koşullu/ertelenen adım: [x] + "Kanıt: ⏭️ <neden>" (tamamlanmış sayılır, ayrıca listelenir).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

KISILER = [f"K{i}" for i in range(1, 7)]
ADIM_RE = re.compile(r"^\s*- \[( |x|X)\] \*\*(K[1-6]-[A-Z]\d+)\*\*\s*(.*)$")
KANIT_RE = re.compile(r"^\s*- Kanıt:\s*(.*)$")
BLOK_RE = re.compile(r"<!-- ILERLEME-BASLANGIC -->.*?<!-- ILERLEME-BITIS -->", re.S)


def kok_bul(baslangic: Path) -> Path:
    for p in [baslangic, *baslangic.parents]:
        if (p / "plans").is_dir() and (p / "PROJECT_STATUS.md").exists():
            return p
    sys.exit("Proje kökü bulunamadı (plans/ ve PROJECT_STATUS.md olan klasör).")


def adimlari_oku(plan: Path) -> list[dict]:
    satirlar = plan.read_text(encoding="utf-8").splitlines()
    adimlar: list[dict] = []
    for i, satir in enumerate(satirlar):
        m = ADIM_RE.match(satir)
        if not m:
            continue
        kanit = None
        for sonraki in satirlar[i + 1 : i + 15]:
            if ADIM_RE.match(sonraki) or sonraki.startswith("#"):
                break
            k = KANIT_RE.match(sonraki)
            if k:
                kanit = k.group(1).strip()
                break
        adimlar.append(
            {
                "id": m.group(2),
                "tamam": m.group(1).lower() == "x",
                "baslik": m.group(3).strip(),
                "kanit": kanit,
                "satir": i + 1,
            }
        )
    return adimlar


def ozet(kim: str, kok: Path) -> dict:
    plan = kok / "plans" / f"{kim}.md"
    if not plan.exists():
        sys.exit(f"{plan} yok.")
    adimlar = adimlari_oku(plan)
    toplam = len(adimlar)
    biten = [a for a in adimlar if a["tamam"]]
    kanitsiz = [a["id"] for a in biten if not a["kanit"] or a["kanit"] in {"_", ""} or a["kanit"].startswith("_(")]
    ertelenen = [a["id"] for a in biten if a["kanit"] and a["kanit"].startswith("⏭")]
    sirada = next((a for a in adimlar if not a["tamam"]), None)
    paketler: dict[str, list[int]] = {}
    for a in adimlar:
        paket = a["id"].rstrip("0123456789")
        paketler.setdefault(paket, [0, 0])
        paketler[paket][1] += 1
        paketler[paket][0] += int(a["tamam"])
    return {
        "kim": kim,
        "toplam": toplam,
        "biten": len(biten),
        "yuzde": round(100 * len(biten) / toplam) if toplam else 0,
        "kanitsiz_tamamlananlar": kanitsiz,
        "ertelenenler": ertelenen,
        "siradaki": {"id": sirada["id"], "baslik": sirada["baslik"]} if sirada else None,
        "paketler": {p: f"{b}/{t}" for p, (b, t) in paketler.items()},
    }


def blok_yaz(kim: str, kok: Path, o: dict) -> None:
    plan = kok / "plans" / f"{kim}.md"
    metin = plan.read_text(encoding="utf-8")
    sirada = f"{o['siradaki']['id']} {o['siradaki']['baslik']}" if o["siradaki"] else "Bütün adımlar tamam"
    yeni = (
        "<!-- ILERLEME-BASLANGIC -->\n"
        f"**İlerleme yüzdem:** %{o['yuzde']} ({o['biten']}/{o['toplam']}) · Son hesaplama: {dt.date.today().isoformat()}\n"
        f"**Sıradaki görevim:** {sirada}\n"
        "<!-- ILERLEME-BITIS -->"
    )
    if not BLOK_RE.search(metin):
        sys.exit(f"{plan} içinde ilerleme bloğu işaretleri yok.")
    plan.write_text(BLOK_RE.sub(yeni, metin, count=1), encoding="utf-8")


def metin_yazdir(o: dict) -> None:
    print(f"{o['kim']}: %{o['yuzde']} ({o['biten']}/{o['toplam']})")
    print("Paketler: " + ", ".join(f"{p} {v}" for p, v in o["paketler"].items()))
    if o["siradaki"]:
        print(f"Sıradaki: {o['siradaki']['id']} {o['siradaki']['baslik']}")
    if o["kanitsiz_tamamlananlar"]:
        print("UYARI kanıtsız [x]: " + ", ".join(o["kanitsiz_tamamlananlar"]))
    if o["ertelenenler"]:
        print("Ertelenen/koşullu: " + ", ".join(o["ertelenenler"]))


def main() -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--kim", choices=KISILER)
    g.add_argument("--hepsi", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--yaz", action="store_true", help="Yalnızca --kim ile: kendi planının ilerleme bloğunu günceller")
    ap.add_argument("--kok", type=Path, default=Path.cwd())
    a = ap.parse_args()
    kok = kok_bul(a.kok.resolve())

    if a.hepsi:
        if a.yaz:
            sys.exit("--yaz yalnızca --kim ile kullanılabilir (başkasının planı yazılmaz).")
        sonuc = [ozet(k, kok) for k in KISILER]
        if a.json:
            print(json.dumps(sonuc, ensure_ascii=False, indent=2))
        else:
            for o in sonuc:
                s = o["siradaki"]["id"] if o["siradaki"] else "-"
                print(f"{o['kim']}: %{o['yuzde']:>3} ({o['biten']}/{o['toplam']})  sıradaki: {s}")
        return

    o = ozet(a.kim, kok)
    if a.yaz:
        blok_yaz(a.kim, kok, o)
    if a.json:
        print(json.dumps(o, ensure_ascii=False, indent=2))
    else:
        metin_yazdir(o)


if __name__ == "__main__":
    main()
