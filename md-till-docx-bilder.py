# Markdown-rapport -> Word, med inbäddade bilder.
# Bildrader i Markdown: ![Bildtext](relativ/sökväg.jpg)  (relativt md-filen)
# Kör: python -I -X utf8 md-till-docx-bilder.py rapport.md rapport.docx
# YAML-huvudet blir etiketterade metadatarader under titeln. Citattecken: svensk form (bygg_rapport).
# *kursiv*, **fet** och ***fet kursiv*** inne i text blir riktig formatering, även nästlat (inline_format).
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / ".claude" / "skills" / "sammanfatta-media"))
import bygg_rapport as br
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
text = src.read_text(encoding="utf-8")
_, yaml, body = text.split("---", 2)
meta = []
for line in yaml.strip().splitlines():
    k, v = line.split(":", 1)
    meta.append((k.strip().capitalize() + ": ", v.strip().strip('"')))

def clean(s):
    s = re.sub(r"`([^`]*)`", r"\1", s)
    # *kursiv* och **fet** står kvar här och görs om till formatering av inline_format().
    s = re.sub(r"<(https?://[^>]+)>", r"\1", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1 (\2)", s)
    return s

MARKOR = re.compile(r"\*{1,3}")

def dela_markeringar(t):
    """Delar text med *, ** och *** i bitar: [(text, fet, kursiv), ...].

    Klarar nästling, t.ex. **fet med *kursiv* inuti** och ***fet kursiv***.
    En asterisk räknas bara som markering om den öppnar före ett icke-blanksteg
    eller stänger efter ett; annars står den kvar som tecken.
    """
    delar, fet, kursiv, pos, buf = [], False, False, 0, ""
    for m in MARKOR.finditer(t):
        n = len(m.group())
        fore = t[m.start() - 1] if m.start() > 0 else " "
        efter = t[m.end()] if m.end() < len(t) else " "
        vill_fet, vill_kursiv = n >= 2, n in (1, 3)
        stanger = (vill_fet and fet) or (vill_kursiv and kursiv)
        giltig = (not fore.isspace()) if stanger else (not efter.isspace())
        buf += t[pos:m.start()]
        pos = m.end()
        if not giltig:
            buf += m.group()
            continue
        if buf:
            delar.append((buf, fet, kursiv))
            buf = ""
        if vill_fet:
            fet = not fet
        if vill_kursiv:
            kursiv = not kursiv
    buf += t[pos:]
    if buf:
        delar.append((buf, fet, kursiv))
    return delar

def inline_format(doc):
    """Gör om **fet**, *kursiv* och ***fet kursiv*** inne i texten till formatering.

    Varje run som innehåller markeringar delas upp i flera runs. De nya är
    kopior av originalet, så typsnitt, storlek och befintlig fetstil följer med.
    """
    from copy import deepcopy
    from docx.text.run import Run
    paras = list(doc.paragraphs) + [p for t in doc.tables for r in t.rows
                                    for c in r.cells for p in c.paragraphs]
    for p in paras:
        for run in list(p.runs):
            t = run.text
            if "*" not in t:
                continue
            delar = dela_markeringar(t)
            if len(delar) == 1 and delar[0][0] == t:
                continue
            mall, forra = deepcopy(run._r), run._r
            for n, (text, fet, kursiv) in enumerate(delar):
                if n == 0:
                    r = run
                else:
                    ny = deepcopy(mall)
                    forra.addnext(ny)
                    forra = ny
                    r = Run(ny, p)
                r.text = text
                if fet:
                    r.bold = True
                if kursiv:
                    r.italic = True

def label_split(s):
    m = re.match(r"\*\*([^*]+)\*\*\s*(.*)", s)
    if m:
        return clean(m.group(1)) + " ", clean(m.group(2))
    return None

def add_image(doc, path, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Cm(15))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(clean(caption))
    r.italic = True
    r.font.size = Pt(9)
    br._apply_font(r)

doc = Document()
br._set_a4(doc); br._set_default_font(doc); br._style_headings(doc)
lines = body.strip().splitlines()
i = 0
saknas = 0
while i < len(lines):
    ln = lines[i]
    im = re.match(r"!\[([^\]]*)\]\(([^)]+)\)\s*$", ln.strip())
    if im:
        path = (src.parent / im.group(2)).resolve()
        if path.exists():
            add_image(doc, path, im.group(1))
        else:
            saknas += 1
            br.add_para(doc, f"[Bild saknas: {im.group(2)}]")
    elif ln.startswith("# "):
        br.add_heading(doc, clean(ln[2:]), 0)
        for k, v in meta:
            br.add_labeled_para(doc, k, v)
    elif ln.startswith("## "):
        br.add_heading(doc, clean(ln[3:]), 1)
    elif ln.startswith("### "):
        br.add_heading(doc, clean(ln[4:]), 2)
    elif ln.startswith("#### "):
        br.add_heading(doc, clean(ln[5:]), 3)
    elif ln.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            cells = [clean(c.strip()) for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                rows.append(cells)
            i += 1
        br.add_table(doc, rows[0], rows[1:])
        continue
    elif ln.startswith("> "):
        p = br.add_para(doc, clean(ln[2:]))
        try:
            p.paragraph_format.left_indent = Cm(1)
        except AttributeError:
            pass
    elif re.match(r"\s*- ", ln):
        t = re.sub(r"^\s*- ", "", ln); ls = label_split(t)
        (br.add_labeled_bullet(doc, *ls) if ls else br.add_bullet(doc, clean(t)))
    elif re.match(r"\s*\d+\. ", ln):
        num, t = re.match(r"\s*(\d+)\. (.*)", ln).groups(); ls = label_split(t)
        (br.add_labeled_para(doc, f"{num}. " + ls[0], ls[1]) if ls else br.add_para(doc, f"{num}. " + clean(t)))
    elif ln.strip():
        ls = label_split(ln)
        (br.add_labeled_para(doc, *ls) if ls else br.add_para(doc, clean(ln)))
    i += 1
inline_format(doc)
doc.save(str(dst))
d2 = Document(str(dst)); st = br.apply_smart_quotes(d2); d2.save(str(dst))
print("bilder i dokumentet:", len(d2.inline_shapes))
print("klar", dst, "| bilder som saknas:", saknas, "|", "obalanserade citattecken" if st["open"] else "citattecken ok")
