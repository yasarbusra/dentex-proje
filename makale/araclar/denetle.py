import re,glob
p='makale/makale_taslak.md'; s=open(p,encoding='utf-8').read()
govde,kay=s.split('## 6. Kaynaklar\n\n'); refs=kay.strip().split('\n\n')
ilk=[]
for n in re.findall(r'\[(\d+)\]',govde):
    if int(n) not in ilk: ilk.append(int(n))
print('atif ilk gorunme sirasi',ilk,'| liste',len(refs))
for tur in ('Tablo','Şekil'):
    bas=re.findall(r'\*\*%s (\d+)\.'%tur,govde)
    yok=[n for n in bas if not re.search(r'%s %s(?![\d.])|%s %s\'|%s \d+ ve Şekil %s|\(%s %s'%(tur,n,tur,n,tur,n,tur,n),govde)]
    print(tur,bas,'metinde atifsiz:',yok)
print('gorsel eksik:',[g for g in re.findall(r'!\[.*?\]\((.*?)\)',s) if not glob.glob('makale/'+g)])
kaynak=open('rapor/ana_rapor.md',encoding='utf-8').read()+''.join(open(f,encoding='utf-8').read() for f in glob.glob('results/**/*.csv',recursive=True)+glob.glob('results/**/*.md',recursive=True))
kaynak=kaynak.replace('.',',')
say=set(re.findall(r'(?<![\d,./])\d+,\d+(?![\d/])',govde))
print('raporda/sonuclarda bulunamayan ondaliklar:',sorted(x for x in say if x not in kaynak))
