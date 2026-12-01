import pytest

from src.common.sabitler import TANI_ADLARI
from src.data.donustur import coco_to_yolo, dis_sinifi, poligon_kutu, tani_eslemesi, yari_kontrolu


def test_coco_to_yolo_plan_ornegi():
    assert coco_to_yolo([100, 50, 200, 100], 1000, 500) == pytest.approx((0.2, 0.2, 0.2, 0.2))


def test_dis_sinifi_0_tabanli():
    # DENTEX: kadran 3, diş 6 -> c1=2, c2=5 -> FDI 36 -> sınıf 21
    assert dis_sinifi({"category_id_1": 2, "category_id_2": 5}) == 21


def test_tani_ada_gore_eslenir():
    coco = {"categories_3": [{"id": 0, "name": "Impacted"}, {"id": 1, "name": "Caries"},
                             {"id": 2, "name": "Periapical Lesion"}, {"id": 3, "name": "Deep Caries"}]}
    es = tani_eslemesi(coco)
    assert [TANI_ADLARI[es[i]] for i in range(4)] == ["gömülü diş", "çürük", "periapikal lezyon", "derin çürük"]


def test_bilinmeyen_tani_hata():
    with pytest.raises(KeyError):
        tani_eslemesi({"categories_3": [{"id": 0, "name": "Cyst"}]})


def test_poligon_kutu():
    assert poligon_kutu([[1, 2], [5, 9], [3, 4]]) == (1, 2, 4, 7)


def test_yari_kontrolu():
    coco = {"images": [{"id": 1, "width": 100}],
            "annotations": [{"image_id": 1, "category_id_1": 0, "bbox": [10, 0, 10, 10]},
                            {"image_id": 1, "category_id_1": 0, "bbox": [80, 0, 10, 10]}]}
    assert yari_kontrolu(coco) == {1: 0.5}  # ikinci kutu kadran 1 ama sağ yarıda
