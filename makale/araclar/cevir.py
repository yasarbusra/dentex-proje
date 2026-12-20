import re, sys, os
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
src, out = sys.argv[1], sys.argv[2]
d = Document()
for s in d.sections:
    s.page_height, s.page_width = Cm(29.7), Cm(21)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.2)
for name, size in [('Normal', 11), ('Title', 16), ('Heading 1', 13), ('Heading 2', 11.5), ('Table Grid', 9.5)]:
    st = d.styles[name]; st.font.name = 'Times New Roman'; st.font.size = Pt(size)
    rf = st.element.get_or_add_rPr().get_or_add_rFonts()
    for a in ('ascii', 'hAnsi', 'cs', 'eastAsia'):
        rf.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}' + a, 'Times New Roman')
    for a in ('asciiTheme', 'hAnsiTheme', 'cstheme', 'eastAsiaTheme'):
        rf.attrib.pop('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}' + a, None)
def runs(p, text):
    for part in re.split(r'(\*\*.+?\*\*|\*[^*]+?\*)', text):
        if not part: continue
        if part.startswith('**'): p.add_run(part[2:-2]).bold = True
        elif part.startswith('*'): p.add_run(part[1:-1]).italic = True
        else: p.add_run(part)
lines = open(src, encoding='utf-8').read().split('\n'); i = 0
while i < len(lines):
    l = lines[i]
    if l.startswith('# '): d.add_heading(l[2:], 0).alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif l.startswith('## '): d.add_heading(l[3:], 1)
    elif l.startswith('### '): d.add_heading(l[4:], 2)
    elif l.startswith('|'):
        rows = []
        while i < len(lines) and lines[i].startswith('|'):
            if not lines[i].startswith('|---'): rows.append([c.strip() for c in lines[i].strip('|').split('|')])
            i += 1
        t = d.add_table(len(rows), len(rows[0])); t.style = 'Table Grid'
        for r, row in enumerate(rows):
            for c, v in enumerate(row):
                p = t.cell(r, c).paragraphs[0]; runs(p, v)
                if r == 0:
                    for x in p.runs: x.bold = True
        continue
    elif l.startswith('!['):
        path = os.path.join(os.path.dirname(src), re.search(r'\((.*)\)', l)[1])
        d.add_picture(path, width=Cm(14)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        d.paragraphs[-1].paragraph_format.keep_with_next = True
    elif l.startswith('- '): runs(d.add_paragraph(style='List Bullet'), l[2:])
    elif re.match(r'\d+\. ', l): runs(d.add_paragraph(style='List Number'), l.split(' ', 1)[1]) if not lines[0] == '' and 'Kaynaklar' not in '\n'.join(lines[:i]) else runs(d.add_paragraph(), l)
    elif l.strip():
        p = d.add_paragraph(); runs(p, l)
        if l.startswith('**Tablo'): p.paragraph_format.keep_with_next = True
        elif len(l) > 200: p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    i += 1
d.save(out)
