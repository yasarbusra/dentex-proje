# DENTEX JSON Yapısı İncelemesi (K1-A3)

## `train_quadrant_enumeration.json`
- **Üst düzey anahtarlar:** `['images', 'annotations', 'categories_1', 'categories_2']`
- **`images[0]`:** `{'height': 1316, 'width': 2710, 'id': 1, 'file_name': 'train_283.png'}`
- **`annotations[0]`:** `{'iscrowd': 0, 'image_id': 1, 'bbox': [1283.3333333333333, 459.25925925925924, 100.0, 262.03703703703707], 'segmentation': [[1366, 459, 1383, 662, 1380, 716, 1295, 721, 1288, 659, 1283, 464]], 'id': 1, 'area': 22904, 'category_id_1': 0, 'category_id_2': 0}`
- **Kategori listeleri:**
  - `categories_1`: `[{'id': 0, 'name': 1, 'supercategory': 1}, {'id': 1, 'name': 2, 'supercategory': 2}, {'id': 2, 'name': 3, 'supercategory': 3}, {'id': 3, 'name': 4, 'supercategory': 4}]`
  - `categories_2`: `[{'id': 0, 'name': '1', 'supercategory': '1'}, {'id': 1, 'name': '2', 'supercategory': '2'}, {'id': 2, 'name': '3', 'supercategory': '3'}, {'id': 3, 'name': '4', 'supercategory': '4'}, {'id': 4, 'name': '5', 'supercategory': '5'}, {'id': 5, 'name': '6', 'supercategory': '6'}, {'id': 6, 'name': '7', 'supercategory': '7'}, {'id': 7, 'name': '8', 'supercategory': '8'}]`

## `train_quadrant_enumeration_disease.json`
- **Üst düzey anahtarlar:** `['images', 'annotations', 'categories_1', 'categories_2', 'categories_3']`
- **`images[0]`:** `{'height': 1316, 'width': 2744, 'id': 1, 'file_name': 'train_673.png'}`
- **`annotations[0]`:** `{'iscrowd': 0, 'image_id': 1, 'bbox': [542.0, 698.0, 220.0, 271.0], 'segmentation': [[621, 703, 573, 744, 542, 885, 580, 945, 650, 969, 711, 883, 762, 807, 748, 741, 649, 698]], 'id': 1, 'area': 39683, 'category_id_1': 3, 'category_id_2': 7, 'category_id_3': 0}`
- **Kategori listeleri:**
  - `categories_1`: `[{'id': 0, 'name': '1', 'supercategory': '1'}, {'id': 1, 'name': '2', 'supercategory': '2'}, {'id': 2, 'name': '3', 'supercategory': '3'}, {'id': 3, 'name': '4', 'supercategory': '4'}]`
  - `categories_2`: `[{'id': 0, 'name': '1', 'supercategory': '1'}, {'id': 1, 'name': '2', 'supercategory': '2'}, {'id': 2, 'name': '3', 'supercategory': '3'}, {'id': 3, 'name': '4', 'supercategory': '4'}, {'id': 4, 'name': '5', 'supercategory': '5'}, {'id': 5, 'name': '6', 'supercategory': '6'}, {'id': 6, 'name': '7', 'supercategory': '7'}, {'id': 7, 'name': '8', 'supercategory': '8'}]`
  - `categories_3`: `[{'id': 0, 'name': 'Impacted', 'supercategory': 'Impacted'}, {'id': 1, 'name': 'Caries', 'supercategory': 'Caries'}, {'id': 2, 'name': 'Periapical Lesion', 'supercategory': 'Periapical Lesion'}, {'id': 3, 'name': 'Deep Caries', 'supercategory': 'Deep Caries'}]`

## `validation_triple.json`
- **Üst düzey anahtarlar:** `['images', 'annotations', 'categories_1', 'categories_2', 'categories_3']`
- **`images[0]`:** `{'height': 1316, 'width': 2892, 'id': 1, 'file_name': 'val_15.png'}`
- **`annotations[0]`:** `{'iscrowd': 0, 'image_id': 1, 'bbox': [657.0, 606.0, 242.0, 204.0], 'segmentation': [[793, 618, 740, 636, 673, 686, 657, 712, 657, 764, 682, 794, 739, 810, 819, 794, 879, 787, 896, 755, 899, 704, 891, 651, 872, 625, 842, 606]], 'id': 1, 'area': 37377, 'category_id_1': 3, 'category_id_2': 7, 'category_id_3': 0}`
- **Kategori listeleri:**
  - `categories_1`: `[{'id': 0, 'name': '1', 'supercategory': '1'}, {'id': 1, 'name': '2', 'supercategory': '2'}, {'id': 2, 'name': '3', 'supercategory': '3'}, {'id': 3, 'name': '4', 'supercategory': '4'}]`
  - `categories_2`: `[{'id': 0, 'name': '1', 'supercategory': '1'}, {'id': 1, 'name': '2', 'supercategory': '2'}, {'id': 2, 'name': '3', 'supercategory': '3'}, {'id': 3, 'name': '4', 'supercategory': '4'}, {'id': 4, 'name': '5', 'supercategory': '5'}, {'id': 5, 'name': '6', 'supercategory': '6'}, {'id': 6, 'name': '7', 'supercategory': '7'}, {'id': 7, 'name': '8', 'supercategory': '8'}]`
  - `categories_3`: `[{'id': 0, 'name': 'Impacted', 'supercategory': 'Impacted'}, {'id': 1, 'name': 'Caries', 'supercategory': 'Caries'}, {'id': 2, 'name': 'Periapical Lesion', 'supercategory': 'Periapical Lesion'}, {'id': 3, 'name': 'Deep Caries', 'supercategory': 'Deep Caries'}]`

## Test Etiketleri (`test_label/*.json`, 250 dosya)
- **Örnek (`test_0.json`) anahtarlar:** `['version', 'flags', 'shapes', 'imagePath', 'imageData', 'imageHeight', 'imageWidth']`
- **`shapes[0]`:** `{'label': '3-kanal-36', 'points': [[1837.0, 849.0], [1859.0, 886.0], [1878.0, 955.0], [1895.0, 1026.0], [1893.0, 1099.0], [1865.0, 1106.0], [1815.0, 1116.0], [1767.0, 1025.0], [1753.0, 951.0], [1712.0, 892.0], [1728.0, 858.0], [1785.0, 847.0]], 'group_id': None, 'shape_type': 'polygon', 'flags': {}}`
