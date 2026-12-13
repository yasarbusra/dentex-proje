"""Test etiketleri (LabelMe klasörü) -> değerlendirmenin beklediği COCO biçimi (K6-F).

Etiket okuma K3'ün `gt_test_oku`'su, sınıf eşlemesi K1'in `TEST_TANI`'sıdır: yalnız çürük, periapikal lezyon ve
gömülü diş alınır. Testte "derin çürük" yoktur; "küretaj", "kanal" vb. kutular dışarıda kalır, bu dişlerdeki
tahminler yanlış alarm sayılır. Sızıntı nedeniyle çıkarılan görüntüler (`test_cikarilanlar.txt`) alınmaz.
"""
from pathlib import Path

from src.data.donustur import DENTEX_TANI
from src.report.hata_dentex import gt_test_oku

CIKARILANLAR = "results/veri/test_cikarilanlar.txt"


def haric_listesi(yol) -> set[str]:
    """S2: satır başına bir dosya adı; liste boşsa dosyada "yok" yazar."""
    satirlar = {s.strip() for s in Path(yol).read_text(encoding="utf-8").splitlines()}
    return satirlar - {"", "yok"}


def test_gt(klasor, cikarilanlar: set[str]) -> dict:
    """gt_oku ve tahmine_cevir ile aynı yapıda sözlük. Geçersiz diş numaralı kutunun kadran/numara id'si -1 olur:
    tanı düzeyinde sayılır, kadran ve numara düzeyinde sayılmaz."""
    haric = {Path(a).stem for a in cikarilanlar}
    etiketler = {ad: e for ad, e in gt_test_oku(klasor).items() if ad not in haric}
    if not etiketler:
        raise ValueError(f"{klasor}: değerlendirilecek test etiketi yok")
    kategori_adlari = list(DENTEX_TANI)
    tani_id = {DENTEX_TANI[ad]: i for i, ad in enumerate(kategori_adlari)}
    goruntuler, kutular = [], []
    for no, (ad, e) in enumerate(sorted(etiketler.items()), 1):
        goruntuler.append({"id": no, "file_name": f"{ad}.png", "width": e["genislik"], "height": e["yukseklik"]})
        for k in e["kutular"]:
            x1, y1, x2, y2 = k["kutu"]
            kadran, dis = divmod(k["fdi"], 10)
            gecerli = 1 <= kadran <= 4 and 1 <= dis <= 8
            kutular.append({"id": len(kutular) + 1, "image_id": no, "bbox": [x1, y1, x2 - x1, y2 - y1],
                            "area": (x2 - x1) * (y2 - y1), "iscrowd": 0,
                            "category_id_1": kadran - 1 if gecerli else -1,
                            "category_id_2": dis - 1 if gecerli else -1,
                            "category_id_3": tani_id[k["tani"]]})
    return {"images": goruntuler, "annotations": kutular,
            "categories_1": [{"id": i, "name": str(i + 1)} for i in range(4)],
            "categories_2": [{"id": i, "name": str(i + 1)} for i in range(8)],
            "categories_3": [{"id": i, "name": ad} for i, ad in enumerate(kategori_adlari)]}
