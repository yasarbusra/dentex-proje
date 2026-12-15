"""K3-F1 Gradio demosu: röntgen yükle -> src.pipeline.calistir -> rapor görseli + dental rapor (S6 JSON).

    python -m demo.app --dis <dis_bulucu.pt> --tani <tani_bulucu.pt> [--ornekler <klasör>]

Ağırlık verilmezse <PROJE_DRIVE_KOK>/weights/{dis,tani}_bulucu_final.pt kullanılır.
Yalnızca DENTEX/örnek görüntülerle kullanılır; Tufts görüntüsü demoda gösterilmez (D-17).
Araştırma prototipi: klinik tanı iddiası yok.
"""
import argparse
import json
import tempfile
from pathlib import Path

import gradio as gr

from src.common.yollar import drive_kok
from src.pipeline import UZANTILAR, calistir

UYARI = "Araştırma prototipidir; klinik tanı koymaz, hekimin yerine geçmez."


def rapor_uret(goruntu_yolu, dis_agirlik, tani_agirlik):
    if not goruntu_yolu:
        raise gr.Error("Önce bir röntgen yükleyin.")
    cikti = tempfile.mkdtemp(prefix="dentex_demo_")  # girdi klasöründen ayrı olmak zorunda (pipeline kuralı)
    json_yolu = Path(calistir([goruntu_yolu], cikti, dis_agirlik, tani_agirlik)[0])
    return str(json_yolu.with_suffix(".png")), json.loads(json_yolu.read_text(encoding="utf-8"))


def arayuz(dis_agirlik, tani_agirlik, ornekler=None):
    ornek_listesi = sorted(str(p) for p in Path(ornekler).iterdir()
                           if p.suffix.lower() in UZANTILAR)[:6] if ornekler else None
    return gr.Interface(
        fn=lambda yol: rapor_uret(yol, dis_agirlik, tani_agirlik),
        inputs=gr.Image(type="filepath", label="Panoramik röntgen (DENTEX)"),
        outputs=[gr.Image(label="Rapor görseli"), gr.JSON(label="Dental rapor (S6)")],
        examples=ornek_listesi,
        title="DENTEX: diş numaralandırma ve tanı",
        description=f"Diş bulucu + tanı bulucu + birleştirme. {UYARI}",
        flagging_mode="never",
    )


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dis", default=str(drive_kok() / "weights" / "dis_bulucu_final.pt"))
    ap.add_argument("--tani", default=str(drive_kok() / "weights" / "tani_bulucu_final.pt"))
    ap.add_argument("--ornekler", help="örnek DENTEX röntgenleri klasörü (Tufts değil)")
    ap.add_argument("--paylas", action="store_true", help="Gradio genel bağlantısı (Colab'da gerekir)")
    a = ap.parse_args(argv)
    for yol in (a.dis, a.tani):
        if not Path(yol).is_file():
            raise SystemExit(f"ağırlık yok: {yol}")
    arayuz(a.dis, a.tani, a.ornekler).launch(share=a.paylas)


if __name__ == "__main__":
    main()
