# Makale şemaları ve grafikleri. Sayılar results/ altındaki CSV'lerden okunur.
import csv
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({'font.family': 'Times New Roman', 'font.size': 12})
K, M, AC = '#2f4b6e', '#c8782a', '#eef1f6'
oku = lambda p: list(csv.DictReader(open(p, encoding='utf-8')))
tr = lambda v, n=3: f'{v:.{n}f}'.replace('.', ',')
def kaydet(f, ad):
    f.savefig(f'makale/sekiller/{ad}.png', dpi=220, bbox_inches='tight'); plt.close(f)
def cubuk(ax, etiket, seriler, fmt=tr):
    g = 0.8 / len(seriler)
    for i, (ad, v, renk) in enumerate(seriler):
        x = [j + (i - (len(seriler) - 1) / 2) * g for j in range(len(etiket))]
        ax.bar_label(ax.bar(x, v, g, label=ad, color=renk), labels=[fmt(a) for a in v], fontsize=9, padding=2)
    ax.set_xticks(range(len(etiket)), etiket); ax.spines[['top', 'right']].set_visible(False)

# Çalışma şeması
f, ax = plt.subplots(figsize=(8.4, 6)); ax.set_xlim(0, 12); ax.set_ylim(0, 10); ax.axis('off')
def kutu(x, y, w, m):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - .65), w, 1.3, boxstyle='round,pad=0.05', fc=AC, ec=K, lw=1.5))
    ax.text(x, y, m, ha='center', va='center', fontsize=11)
def ok(a, b): ax.annotate('', b, a, arrowprops=dict(arrowstyle='->', color=K, lw=1.5))
kutu(6, 9.2, 6, 'DENTEX eğitim ve doğrulama verisi\n(dönüştürme, bölme, sızıntı kontrolü)')
kutu(6, 7.2, 6, 'Model eğitimi\nDiş bulucu + tanı bulucu (YOLOv8s)')
kutu(6, 5.2, 6, 'Doğrulama setinde model ve eşik seçimi\n(testten önce dondurma)')
kutu(2, 2.8, 3.5, 'DENTEX testi\n164 görüntü\nAP, duyarlılık, hata türleri')
kutu(6, 2.8, 3.5, 'Tufts dış testi\n1000 görüntü\nlezyon, numara')
kutu(10, 2.8, 3.5, 'Uzman göz analizi\n(Tufts)\ngöz oranı, EigenCAM')
kutu(6, .8, 8, 'İstatistiksel değerlendirme ve hipotezler (H1–H4)')
for a, b in [((6, 8.5), (6, 7.9)), ((6, 6.5), (6, 5.9)), ((4.5, 4.5), (2, 3.5)), ((6, 4.5), (6, 3.5)), ((7.5, 4.5), (10, 3.5)),
             ((2, 2.1), (3.5, 1.5)), ((6, 2.1), (6, 1.5)), ((10, 2.1), (8.5, 1.5))]: ok(a, b)
kaydet(f, 'calisma_semasi')

# DENTEX AP50, doğrulama ve test
d = {(r['kosu'], r['duzey']): float(r['AP50']) for r in oku('results/dentex_hata/numara_dusus.csv')}
duz = ['Quadrant', 'Enumeration', 'Diagnosis', 'Aggregates']
f, ax = plt.subplots(figsize=(7.5, 3.8))
cubuk(ax, ['Kadran', 'Numara', 'Tanı', 'Ortalama'],
      [('Doğrulama (50)', [d['val_resmi', x] for x in duz], K), ('Test (164)', [d['test_resmi', x] for x in duz], M)])
ax.set_ylabel('AP50'); ax.set_ylim(0, .75); ax.legend(frameon=False); kaydet(f, 'dentex_ap50')

# Sınıf duyarlılığı (K6 provası ve nihai test)
f, ax = plt.subplots(figsize=(7.5, 3.8))
cubuk(ax, ['Çürük', 'Periapikal lezyon', 'Gömülü diş'],
      [('Doğrulama', [44 / 101, 4 / 9, 36 / 40], K), ('Test', [152 / 479, 10 / 53, 150 / 168], M)])
ax.set_ylabel('Duyarlılık (IoU ≥ 0,5)'); ax.set_ylim(0, 1.05); ax.legend(frameon=False); kaydet(f, 'sinif_duyarlilik')

# Periapikal lezyon duyarlılığı, %95 güven aralığı
ad = ['DENTEX test\n(değiyor)', 'Tufts\n(değiyor)', 'Tufts\n(katı ölçüt)']
v, alt, ust = [.226, .212, .138], [.135, .163, .099], [.355, .271, .190]
f, ax = plt.subplots(figsize=(6, 3.6))
ax.errorbar(range(3), v, yerr=[[a - b for a, b in zip(v, alt)], [b - a for a, b in zip(v, ust)]], fmt='o', color=K, capsize=6, ms=8)
for i in range(3): ax.text(i + .08, v[i], tr(v[i]), va='center', fontsize=10)
ax.set_xticks(range(3), ad); ax.set_xlim(-.4, 2.5); ax.set_ylim(0, .42); ax.set_ylabel('Duyarlılık')
ax.spines[['top', 'right']].set_visible(False); kaydet(f, 'lezyon_duyarlilik')

# Harita benzerliği
f, axs = plt.subplots(1, 3, figsize=(8.4, 3.2))
for ax, baslik, v in zip(axs, ['CC (yüksek iyi)', 'SIM (yüksek iyi)', 'KL (düşük iyi)'],
                         [[-.030, .462, .311], [.252, .508, .445], [7.11, .80, 1.00]]):
    ax.bar_label(ax.bar(['Model', 'Ortalama', 'Merkez'], v, color=[M, K, '#8a9bb5']),
                 labels=[tr(a, 2) for a in v], fontsize=9, padding=2)
    ax.set_title(baslik, fontsize=12); ax.margins(y=.15); ax.axhline(0, color='black', lw=.6)
    ax.tick_params(axis='x', labelsize=10); ax.spines[['top', 'right']].set_visible(False)
f.tight_layout(); kaydet(f, 'benzerlik')

# Tanı bulucu: sınıf başına bulunan / başka tanı / kaçırılan (doğrulama)
km = {r['gercek']: r for r in oku('results/tani_bulucu/karisiklik_matrisi.csv')}
sinif = ['çürük', 'derin çürük', 'periapikal lezyon', 'gömülü diş']
f, ax = plt.subplots(figsize=(7.5, 3.2)); sol = [0] * 4
for ad, renk, deger in [('Doğru tanı', K, lambda s: int(km[s][s])),
                        ('Başka tanı', '#8a9bb5', lambda s: sum(int(km[s][t]) for t in sinif if t != s)),
                        ('Kaçırılan', M, lambda s: int(km[s]['arka plan']))]:
    n = [deger(s) for s in sinif]
    top = [sum(int(km[s][t]) for t in sinif + ['arka plan']) for s in sinif]
    pay = [a / b for a, b in zip(n, top)]
    ax.bar_label(ax.barh(sinif, pay, left=sol, color=renk, label=ad), labels=[a if a / b > .04 else '' for a, b in zip(n, top)],
                 label_type='center', color='white', fontsize=10)
    sol = [a + b for a, b in zip(sol, pay)]
ax.invert_yaxis(); ax.set_xlabel('Gerçek kutuların payı'); ax.legend(ncol=3, frameon=False, loc='lower center', bbox_to_anchor=(.5, 1))
ax.spines[['top', 'right']].set_visible(False); kaydet(f, 'sinif_bulunma')

# Tufts numara hataları ve gruplara göre doğruluk
h = [r for r in oku('results/dis_bulucu/tufts_numara_hata_turleri.csv') if r['grup'] == 'yanlis_numara_turu']
g = {}
for r in oku('results/tufts/numara_dogrulugu.csv'): g.setdefault(r['goruntu'], []).append(r)
def dogruluk(satirlar):
    m = [x for x in satirlar if x['dogru'] != '']
    return sum(x['dogru'] in ('1', 'True') for x in m) / len(m)
tum = [x for v in g.values() for x in v]
gr = [('Son işlem değiştirmedi', dogruluk([x for x in tum if x['duzeltildi'] in ('0', 'False')])),
      ('Son işlem değiştirdi', dogruluk([x for x in tum if x['duzeltildi'] in ('1', 'True')])),
      ('28 ve üzeri diş etiketli', dogruluk([x for v in g.values() if len(v) >= 28 for x in v])),
      ('28\'den az diş etiketli', dogruluk([x for v in g.values() if len(v) < 28 for x in v]))]
f, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.2))
a1.bar_label(a1.barh([r['deger'].replace(' (', '\n(') for r in h], [int(r['sayi']) for r in h], color=K),
             labels=[r['sayi'] for r in h], fontsize=9, padding=2)
a1.set_title('(a) Yanlış numara türleri', fontsize=12); a1.set_xlim(0, 2200)
a2.bar_label(a2.barh([a for a, _ in gr], [b for _, b in gr], color=K), labels=[f'%{tr(100 * b, 1)}' for _, b in gr], fontsize=9, padding=2)
a2.set_title('(b) Numara doğruluğu', fontsize=12); a2.set_xlim(0, 1.18)
for a in (a1, a2): a.invert_yaxis(); a.spines[['top', 'right']].set_visible(False); a.tick_params(labelsize=9)
f.tight_layout(); kaydet(f, 'numara_hatalari')

# Göz oranı medyanları ve %95 güven aralığı
q = oku('results/analiz/goz_orani_gruplar.csv')
grup = ['dogru', 'yanlis_alarm', 'kacirilan', 'saglikli_rastgele']
f, ax = plt.subplots(figsize=(7.5, 3.6))
for i, (harita, ad, renk) in enumerate([('uzman', 'Uzman', K), ('ortalama', 'Ortalama harita', M), ('merkez', 'Merkez haritası', '#8a9bb5')]):
    r = [next(x for x in q if x['grup'] == z and x['harita'].startswith(harita)) for z in grup]
    v = [float(x['medyan']) for x in r]
    ax.errorbar([j + (i - 1) * .18 for j in range(4)], v, fmt='o', color=renk, label=ad, capsize=3,
                yerr=[[a - float(x['ci95_alt']) for a, x in zip(v, r)], [float(x['ci95_ust']) - a for a, x in zip(v, r)]])
ax.axhline(1, ls='--', color='grey', lw=1); ax.set_xticks(range(4), ['Doğru', 'Yanlış alarm', 'Kaçırılan', 'Rastgele sağlıklı'])
ax.set_ylabel('Medyan göz oranı'); ax.set_ylim(0, 12); ax.legend(frameon=False); ax.spines[['top', 'right']].set_visible(False)
kaydet(f, 'goz_orani_ga')
