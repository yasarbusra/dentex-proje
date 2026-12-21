# Makaleye eklenen ek şekiller (veri örnekleri, eğri karşılaştırması, eşik taraması, hata örnekleri).
# Sayılar ve görüntüler results/ altındaki dosyalardan okunur; elle sayı yazılmaz.
# Çalıştırma (proje kökünden): python makale/araclar/gorseller.py
import csv
import glob
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
plt.rcParams.update({'font.family': 'Times New Roman', 'font.size': 11})
K, M = '#2f4b6e', '#c8782a'
oku = lambda p: list(csv.DictReader(open(p, encoding='utf-8')))
tr = lambda v, n=3: f'{v:.{n}f}'.replace('.', ',')
def kaydet(f, ad):
    f.savefig(f'makale/sekiller/{ad}.png', dpi=220, bbox_inches='tight'); plt.close(f)

# 1) Veri bölmesi
f, ax = plt.subplots(figsize=(7.5, 3.2))
satir = [('Diş bulucu\n(numaralandırma)', [('Eğitim', 571, K), ('Doğrulama', 63, M)]),
         ('Tanı bulucu\n(DENTEX)', [('Eğitim', 705, K), ('Doğrulama', 50, M), ('Test', 164, '#5b9a6b')]),
         ('Tufts\n(dış test, göz)', [('Dış test', 1000, '#8a9bb5')])]
goruldu = set()
for i, (ad, parcalar) in enumerate(satir[::-1]):
    sol = 0
    for et, n, renk in parcalar:
        ax.barh(i, n, left=sol, color=renk, label=None if et in goruldu else et); goruldu.add(et)
        ax.text(sol + n / 2, i, str(n), ha='center', va='center', color='white', fontsize=10)
        sol += n
ax.set_yticks(range(3), [s[0] for s in satir[::-1]]); ax.set_xlabel('Görüntü sayısı')
h, l = ax.get_legend_handles_labels(); o = [l.index(a) for a in ['Eğitim', 'Doğrulama', 'Test', 'Dış test']]
ax.legend([h[i] for i in o], [l[i] for i in o], frameon=False, ncol=4, loc='upper center', bbox_to_anchor=(.5, 1.18))
ax.spines[['top', 'right']].set_visible(False); kaydet(f, 'veri_bolme')

# 2) Veri örnekleri: etiketli numaralandırma örneği ve CLAHE ön işlemesi
f, axs = plt.subplots(2, 1, figsize=(7.5, 6.2), gridspec_kw={'height_ratios': [1, .62]})
axs[0].imshow(Image.open('results/veri/gorsel_kontrol/train_358.jpg')); axs[0].set_title('(a) FDI numaralı diş kutuları (eğitim, train_358)', fontsize=11)
axs[1].imshow(Image.open('results/veri/clahe_ornekler/clahe_ornek_1_val_45.png')); axs[1].set_title('(b) Özgün görüntü ve CLAHE (kırpma sınırı 2,0; 8 × 8 karo)', fontsize=11)
for a in axs: a.axis('off')
f.tight_layout(); kaydet(f, 'veri_ornekleri')

# 3) İki modelin eğitim eğrileri
dis, tani = oku('results/dis_bulucu/egitim_sonuclari.csv'), oku('results/tani_bulucu/egitim_sonuclari.csv')
paneller = [('train/box_loss', '(a) Eğitim kutu kaybı'), ('val/cls_loss', '(b) Doğrulama sınıf kaybı'),
            ('metrics/mAP50(B)', '(c) Doğrulama AP50'), ('metrics/mAP50-95(B)', '(d) Doğrulama AP50:95')]
f, axs = plt.subplots(2, 2, figsize=(8, 5.6))
for ax, (kol, ad) in zip(axs.flat, paneller):
    for veri, et, renk in [(dis, 'Diş bulucu', K), (tani, 'Tanı bulucu', M)]:
        ax.plot([int(r['epoch']) for r in veri], [float(r[kol]) for r in veri], color=renk, lw=1.6, label=et)
    ax.set_title(ad, fontsize=11); ax.set_xlabel('Dönem'); ax.spines[['top', 'right']].set_visible(False)
axs[0, 0].legend(frameon=False); f.tight_layout(); kaydet(f, 'egri_karsilastirma')

# 4) Tanı bulucu rapor eşiği taraması
t = oku('results/tani_bulucu/conf_rapor_secimi.csv')
f, ax = plt.subplots(figsize=(6.5, 3.6)); x = [float(r['conf_rapor']) for r in t]
for kol, ad, renk in [('kesinlik', 'Kesinlik', K), ('duyarlilik', 'Duyarlılık', M), ('f1', 'F1', '#5b9a6b')]:
    ax.plot(x, [float(r[kol]) for r in t], 'o-', color=renk, label=ad, ms=4)
ax.axvline(.35, color='gray', ls='--', lw=1); ax.text(.36, .05, 'seçilen eşik 0,35', color='gray', fontsize=10)
ax.set_xlabel('Rapor güven eşiği'); ax.set_ylim(0, 1); ax.legend(frameon=False); ax.spines[['top', 'right']].set_visible(False)
kaydet(f, 'esik_tani')

# 5) Hata örnekleri (DENTEX testi; yeşil = gerçek etiket, kırmızı = model)
tur = [('kacirilan', '(a) Kaçırılan bulgu'), ('yanlis_alarm', '(b) Yanlış alarm'), ('dogru_dis_yanlis_tani', '(c) Doğru diş, yanlış tanı'),
       ('dogru_tani_yanlis_numara', '(d) Doğru tanı, yanlış numara'), ('ikisi_yanlis', '(e) Tanı ve numara yanlış')]
f, axs = plt.subplots(2, 3, figsize=(8, 6.4))
for ax, (k, ad) in zip(axs.flat, tur):
    ax.imshow(Image.open(sorted(glob.glob(f'results/dentex_hata/ornekler_test/{k}_1_*.jpg'))[0])); ax.set_title(ad, fontsize=10.5)
for ax in axs.flat: ax.axis('off')
axs.flat[5].text(.05, .6, 'Yeşil kutu: gerçek etiket\nKırmızı kutu: model bulgusu\n(numara · tanı · güven)', fontsize=10.5, va='center', transform=axs.flat[5].transAxes)
f.tight_layout(); kaydet(f, 'hata_ornekleri')

# 6) Var olan iki görselin makaleye uygun kırpılmış hâli (altlık yazısı çıkarılır)
im = Image.open('results/dis_bulucu/dis_ap_haritasi.png'); im.crop((0, 0, im.width, int(im.height * .86))).save('makale/sekiller/dis_ap50_harita.png')
