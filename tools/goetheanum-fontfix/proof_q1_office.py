#!/usr/bin/env python3
# Office-Probe Q1 (7. 12. 2026): die installierten Office-TTF in Word- und
# PowerPoint-Dateien, gesetzt und als PDF ausgegeben von LibreOffice (in der
# Sandbox gibt es kein Word/PowerPoint; Prüfliste für die echten Programme im
# Befund docs/befunde/qualitaet-q1-2026-12-07.md).
# Prüft: Trio (Fett = Laut, Kursiv = Leise), flache Familien, Arabisch RTL,
# Einbettung (pdffonts zeigt nur Hausschnitte, emb = yes).
#
# Vorher die Office-TTF installieren (Linux: ~/.local/share/fonts, fc-cache).
# Aufruf:  python3 tools/goetheanum-fontfix/proof_q1_office.py
# Ausgabe: docs/befunde/qualitaet-q1-office-word.png und -powerpoint.png
import os, subprocess, sys, tempfile
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pptx import Presentation
from pptx.util import Pt as PPt, Cm

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "docs/befunde/qualitaet-q1-office")
TMP = tempfile.mkdtemp()
out = os.path.join(TMP, "q1-office")
NN = " "
PROBEN = [
    ("DE", "Größere Schiffe überqueren die Brücke; GROẞE Maße, «Mäßigung» – ‹Öl›."),
    ("EN", "The quick brown fox jumps over the lazy dog: “naïve” café, 1/2 £ 3,50."),
    ("FR", f"«{NN}Œuvres{NN}» : l’été où Ève reçut à Noël un cœur ; ÇA, Ÿ, æ{NN}!"),
    ("RU", "Съешь же ещё этих мягких французских булок, да выпей чаю. «Ёлка» — 25 ₽."),
    ("UK", "Чуєш їх, доцю, га? Кумедна ж ти, прощайся без ґольфів! Ґанок, Їжак, Єва — 40 ₴."),
]
AR = "نص حكيم له سر قاطع وذو شأن عظيم مكتوب على ثوب أخضر ومغلف بجلد أزرق ١٢٣٤٥٦٧٨٩٠"
ZEILEN = [
    ("Goetheanum Schrift", False, False, "Klar"),
    ("Goetheanum Schrift", True, False, "Laut (Fett)"),
    ("Goetheanum Schrift", False, True, "Leise (Kursiv)"),
    ("Goetheanum Schrift Ruhig", False, False, "Ruhig"),
    ("Goetheanum Schrift Deutlich", False, False, "Deutlich"),
    ("Goetheanum Kursiv", False, False, "Goetheanum Kursiv"),
]


def font_all(run, name):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), name)


d = Document()
for fam, b, i, label in ZEILEN:
    h = d.add_paragraph().add_run(label)
    font_all(h, "Goetheanum Schrift"); h.font.size = Pt(9)
    for lang, txt in PROBEN:
        r = d.add_paragraph().add_run(f"{lang}  {txt}")
        font_all(r, fam); r.bold = b; r.italic = i; r.font.size = Pt(12)
for fam, b, label in [("Goetheanum Arabisch", False, "Arabisch Klar"),
                      ("Goetheanum Arabisch", True, "Arabisch Laut (Fett)")]:
    h = d.add_paragraph().add_run(label)
    font_all(h, "Goetheanum Schrift"); h.font.size = Pt(9)
    p = d.add_paragraph()
    ppr = p._p.get_or_add_pPr(); bidi = OxmlElement("w:bidi"); ppr.append(bidi)
    r = p.add_run(AR); font_all(r, fam); r.font.size = Pt(14)
    rpr = r._element.get_or_add_rPr()
    rtl = OxmlElement("w:rtl"); rpr.append(rtl)
    if b:
        bcs = OxmlElement("w:bCs"); rpr.append(bcs); r.bold = True
    sz = OxmlElement("w:szCs"); sz.set(qn("w:val"), "28"); rpr.append(sz)
d.save(out + ".docx")

prs = Presentation(); prs.slide_width = Cm(33.867); prs.slide_height = Cm(19.05)
s = prs.slides.add_slide(prs.slide_layouts[6])
tb = s.shapes.add_textbox(Cm(1.5), Cm(1), Cm(31), Cm(17)).text_frame
tb.word_wrap = True
first = True
for fam, b, i, label in ZEILEN[:3] + ZEILEN[4:5]:
    for lang, txt in PROBEN[3:5] + PROBEN[:1]:
        p = tb.paragraphs[0] if first else tb.add_paragraph(); first = False
        r = p.add_run(); r.text = f"{label}: {txt}"
        r.font.name = fam; r.font.bold = b; r.font.italic = i; r.font.size = PPt(15)
p = tb.add_paragraph(); r = p.add_run(); r.text = AR
r.font.name = "Goetheanum Arabisch"; r.font.size = PPt(18)
rpr = r._r.get_or_add_rPr()
for tag in ("a:cs",):
    el = rpr.makeelement(qn(tag), {"typeface": "Goetheanum Arabisch"}); rpr.append(el)
prs.save(out + ".pptx")
for ext, name in (("docx", "word"), ("pptx", "powerpoint")):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", TMP,
                    out + "." + ext], check=True, capture_output=True)
    pdf = os.path.join(TMP, "q1-office.pdf")
    print(subprocess.run(["pdffonts", pdf], capture_output=True, text=True).stdout)
    subprocess.run(["pdftoppm", "-r", "100", "-png", "-f", "1", "-l", "1", "-singlefile",
                    pdf, OUT + "-" + name], check=True)
    print("PNG", OUT + "-" + name + ".png")
