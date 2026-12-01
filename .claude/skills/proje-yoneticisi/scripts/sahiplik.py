#!/usr/bin/env python3
"""Dosya sahipliği kontrolü (docs/EKIP_KURALLARI.md tablosundan okur).

Kullanım:
  python .claude/skills/proje-yoneticisi/scripts/sahiplik.py --denetle               # tabloda çakışan desen var mı?
  python .claude/skills/proje-yoneticisi/scripts/sahiplik.py --dosya src/pipeline.py # bu dosyanın sahibi kim?
  python .claude/skills/proje-yoneticisi/scripts/sahiplik.py --kim K3 --degisenler   # git'te değişen dosyalarım başkasına mı ait?
  python .claude/skills/proje-yoneticisi/scripts/sahiplik.py --kim K3 --listele      # sahibi olduğum desenler

Çıkış kodu: sorun varsa 1, yoksa 0.
"""
from __future__ import annotations

import argparse
import itertools
import re
import subprocess
import sys
from pathlib import Path

BAS, SON = "<!-- SAHIPLIK-BASLANGIC -->", "<!-- SAHIPLIK-BITIS -->"
SATIR_RE = re.compile(r"^\|\s*`([^`]+)`\s*\|\s*(K[1-6]|ORTAK)\s*\|")


def kok_bul(p: Path) -> Path:
    for d in [p, *p.parents]:
        if (d / "docs" / "EKIP_KURALLARI.md").exists():
            return d
    sys.exit("docs/EKIP_KURALLARI.md bulunamadı.")


def tablo_oku(kok: Path) -> list[tuple[str, str]]:
    metin = (kok / "docs" / "EKIP_KURALLARI.md").read_text(encoding="utf-8")
    try:
        bolum = metin.split(BAS, 1)[1].split(SON, 1)[0]
    except IndexError:
        sys.exit("Sahiplik tablosu işaretleri bulunamadı.")
    return [(m.group(1), m.group(2)) for s in bolum.splitlines() if (m := SATIR_RE.match(s.strip()))]


def desen_regex(desen: str) -> re.Pattern:
    r, i = "", 0
    while i < len(desen):
        if desen.startswith("**", i):
            r += ".*"
            i += 2
        elif desen[i] == "*":
            r += "[^/]*"
            i += 1
        else:
            r += re.escape(desen[i])
            i += 1
    return re.compile("^" + r + "$")


def ornek_yol(desen: str) -> str:
    return desen.replace("**", "ornek/alt").replace("*", "ornek")


def sahip(yol: str, tablo) -> list[str]:
    return [s for d, s in tablo if desen_regex(d).match(yol)]


def denetle(tablo) -> int:
    sorun = 0
    gorulen: dict[str, str] = {}
    for d, s in tablo:
        if d in gorulen:
            print(f"ÇAKIŞMA: '{d}' iki kez tanımlı ({gorulen[d]}, {s})")
            sorun = 1
        gorulen[d] = s
    for (d1, s1), (d2, s2) in itertools.combinations(tablo, 2):
        if d1 == d2:
            continue
        if desen_regex(d1).match(ornek_yol(d2)) or desen_regex(d2).match(ornek_yol(d1)):
            print(f"ÇAKIŞMA: '{d1}' ({s1}) ile '{d2}' ({s2}) aynı dosyaları kapsayabilir")
            sorun = 1
    sayim: dict[str, int] = {}
    for _, s in tablo:
        sayim[s] = sayim.get(s, 0) + 1
    print(f"{len(tablo)} desen denetlendi. Kişi başına: " + ", ".join(f"{k}={v}" for k, v in sorted(sayim.items())))
    print("Sonuç: " + ("SORUN VAR" if sorun else "çakışma yok"))
    return sorun


def git_degisenler(kok: Path) -> list[str]:
    def calistir(*arg) -> list[str]:
        try:
            out = subprocess.run(["git", *arg], cwd=kok, capture_output=True, text=True, check=True).stdout
        except (subprocess.CalledProcessError, FileNotFoundError):
            return []
        return [x for x in out.splitlines() if x.strip()]

    yollar = set(calistir("diff", "--name-only", "main...HEAD"))
    for s in calistir("status", "--porcelain", "--untracked-files=all"):
        yollar.add(s[3:].split(" -> ")[-1].strip('"'))
    return sorted(yollar)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--denetle", action="store_true")
    ap.add_argument("--dosya")
    ap.add_argument("--kim", choices=[f"K{i}" for i in range(1, 7)])
    ap.add_argument("--degisenler", action="store_true")
    ap.add_argument("--listele", action="store_true")
    ap.add_argument("--kok", type=Path, default=Path.cwd())
    a = ap.parse_args()
    kok = kok_bul(a.kok.resolve())
    tablo = tablo_oku(kok)

    if a.denetle:
        sys.exit(denetle(tablo))
    if a.dosya:
        s = sahip(a.dosya, tablo)
        print(f"{a.dosya}: " + (", ".join(s) if s else "SAHİPSİZ (K6'ya bildir, tabloya eklensin)"))
        sys.exit(0 if len(s) == 1 else 1)
    if a.kim and a.listele:
        for d, s in tablo:
            if s == a.kim:
                print(d)
        return
    if a.kim and a.degisenler:
        sorun = 0
        for y in git_degisenler(kok):
            s = sahip(y, tablo)
            if s == [a.kim]:
                continue
            if s == ["ORTAK"]:
                print(f"DİKKAT  {y}: ortak dosya — yalnızca kendi {a.kim} satırlarını değiştirdiğinden emin ol")
            elif not s:
                print(f"SAHİPSİZ {y}: tabloda yok — K6'ya bildir")
                sorun = 1
            else:
                print(f"İHLAL   {y}: sahibi {', '.join(s)} — değişikliği geri al ve issue aç")
                sorun = 1
        print("Sonuç: " + ("sorun var" if sorun else "değişiklikler sahiplik kurallarına uygun"))
        sys.exit(sorun)
    ap.print_help()


if __name__ == "__main__":
    main()
