from __future__ import annotations
import json
from pathlib import Path


def incele(raw_klasor: Path, cikti_yolu: Path = Path("results/veri/json_yapisi.md")) -> str:
    """DENTEX JSON dosyalarının üst düzey anahtarlarını, örnek kayıtlarını ve kategori listelerini özetler."""
    satirlar = ["# DENTEX JSON Yapısı İncelemesi (K1-A3)\n"]

    for yol in sorted(raw_klasor.glob("*.json")):
        with open(yol, encoding="utf-8") as f:
            d = json.load(f)
        satirlar.append(f"## `{yol.name}`")
        satirlar.append(f"- **Üst düzey anahtarlar:** `{list(d.keys())}`")
        if d.get("images"):
            satirlar.append(f"- **`images[0]`:** `{d['images'][0]}`")
        if d.get("annotations"):
            satirlar.append(f"- **`annotations[0]`:** `{d['annotations'][0]}`")
        kats = {k: d[k] for k in d if k.startswith("categor")}
        satirlar.append("- **Kategori listeleri:**")
        for k, v in kats.items():
            satirlar.append(f"  - `{k}`: `{v}`")
        satirlar.append("")

    test_etiketleri = sorted((raw_klasor / "test_label").glob("*.json")) if (raw_klasor / "test_label").exists() else []
    if test_etiketleri:
        with open(test_etiketleri[0], encoding="utf-8") as f:
            td = json.load(f)
        satirlar.append(f"## Test Etiketleri (`test_label/*.json`, {len(test_etiketleri)} dosya)")
        satirlar.append(f"- **Örnek (`{test_etiketleri[0].name}`) anahtarlar:** `{list(td.keys())}`")
        if td.get("shapes"):
            satirlar.append(f"- **`shapes[0]`:** `{td['shapes'][0]}`")
        satirlar.append("")

    metin_out = "\n".join(satirlar)
    cikti_yolu.parent.mkdir(parents=True, exist_ok=True)
    cikti_yolu.write_text(metin_out, encoding="utf-8")
    return metin_out


if __name__ == "__main__":
    print(incele(Path("/content/data/raw")))
