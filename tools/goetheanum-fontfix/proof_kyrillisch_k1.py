#!/usr/bin/env python3
# Probe K1 (6. 12. 2026): Kyrillisch in der Hausschrift, Schnitt Klar.
# Plan: docs/befunde/schriftsysteme-3.0-2026-11-26.md, Etappe K1.
# Befund: docs/befunde/kyrillisch-k1-2026-12-06.md
#
# Baut KEINE Schrift. Zeichnet ein Probeblatt als SVG (nur Pfade, keine
# Schriftabhängigkeit) und, wenn Playwright da ist, ein PNG daraus:
#   - Kyrillisch aus Hausbuchstaben (Komponenten, schwarz), in Klar 2.9;
#   - die neu zu zeichnenden Zeichen in der Form der Vorlage (blau):
#     Goetheanum Kyrillisch Regular (= Titillium Web [RUS], nur umbenannt);
#   - die Formfragen nebeneinander: Vorlage gegen Upright-Logik der Hausschrift;
#   - Probetexte Russisch und Ukrainisch, gemischt mit Latein.
# Satz ohne Kerning (nur Vorschübe). Idempotent: gleicher Eingang, gleiches
# SVG (zwei Läufe bytegleich). PNG nur zum Ansehen.
#
# Aufruf:  python3 tools/goetheanum-fontfix/proof_kyrillisch_k1.py [--png]
import os, sys, subprocess
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
HAUS = os.path.join(REPO, "assets/fonts/goetheanum/Fonts/Goetheanum-Schrift-v2.9-Klar.otf")
VORL = os.path.join(REPO, "assets/fonts/goetheanum/Begleitschriften/GoetheanumKyrillisch-Regular.ttf")
OUT = os.path.join(REPO, "docs/befunde/kyrillisch-k1-probe")

# Komponenten: kyrillisch -> lateinischer Hausbuchstabe (Plan, 22 Zeichen)
KOMP = {
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O",
    "Р": "P", "С": "C", "Т": "T", "Х": "X",
    "е": "e", "о": "o", "р": "p", "с": "c", "х": "x",
    "І": "I", "і": "i", "Ё": "Ë", "Ї": "Ï", "ё": "ë", "ї": "ï",
}
# Upright-Logik (Vorschlag K1): а und у wie die aufrechten a und y des Hauses
UPRIGHT = {"а": "a", "у": "y"}

INK, BLUE, MUTED, PAPER = "#23272b", "#0061a9", "#6b7177", "#ffffff"  # ds-ok Probeblatt

haus = TTFont(HAUS); vorl = TTFont(VORL)
hcm, vcm = haus.getBestCmap(), vorl.getBestCmap()
hgs, vgs = haus.getGlyphSet(), vorl.getGlyphSet()
ABC = "АБВГҐДЕЄЁЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"  # russisch + ukrainisch
ABC += ABC.lower()
CYR = sorted((chr(c) for c in vcm if 0x400 <= c < 0x530), key=ABC.index)


def quelle(ch, upright=True):
    """(Glyphensatz, Glyphenname, Farbe) für ein Zeichen."""
    if ch in KOMP:
        return hgs, hcm[ord(KOMP[ch])], INK
    if upright and ch in UPRIGHT:
        return hgs, hcm[ord(UPRIGHT[ch])], INK
    if ord(ch) in hcm and not (0x400 <= ord(ch) < 0x530):
        return hgs, hcm[ord(ch)], INK
    if ord(ch) in vcm:
        return vgs, vcm[ord(ch)], BLUE
    raise KeyError(ch)


def pfad(gs, name, x, y, s):
    pen = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
    gs[name].draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
    return pen.getCommands()


def zeile(text, x, y, size, farbe=None, upright=True, track=0):
    """Text als Pfade; gibt (svg, Breite) zurück. Farbe None = nach Herkunft."""
    s = size / 1000.0; teile = []; x0 = x
    for ch in text:
        gs, name, f = quelle(ch, upright)
        d = pfad(gs, name, x, y, s)
        if d:
            teile.append('<path fill="%s" d="%s"/>' % (farbe or f, d))
        x += gs[name].width * s + track
    return "\n".join(teile), x - x0


def baue():
    W = 1600; M = 80; y = 0; teile = []

    def setze(text, size, farbe=None, gap=1.5, x=M, upright=True, track=0):
        nonlocal y
        y += size * gap
        svg, w = zeile(text, x, y, size, farbe, upright, track)
        teile.append(svg)
        return w

    setze("Kyrillisch in der Hausschrift · Probe K1 · Klar", 40, INK, 1.6)
    setze("Schwarz: aus Hausbuchstaben. Blau: neu, Form nach Vorlage Titillium Web [RUS].", 22, MUTED, 1.7)

    # 1. Komponenten
    y += 30
    setze("Aus Hausbuchstaben (%d)" % (len(KOMP) + len(UPRIGHT)), 24, MUTED, 1.6)
    gross = "".join(c for c in CYR if c in KOMP and c.isupper())
    klein = "".join(c for c in CYR if (c in KOMP or c in UPRIGHT) and c.islower())
    setze("  ".join(gross), 72, None, 1.5)
    setze("  ".join(klein), 72, None, 1.4)

    # 2. Neu zu zeichnen
    neu = [c for c in CYR if c not in KOMP and c not in UPRIGHT]
    y += 30
    setze("Neu zu zeichnen (%d), Form nach Vorlage" % len(neu), 24, MUTED, 1.6)
    setze(" ".join(c for c in neu if c.isupper()), 64, None, 1.5)
    setze(" ".join(c for c in neu if c.islower()), 64, None, 1.4)

    # 3. Formfragen: Vorlage gegen Upright-Logik
    y += 40
    setze("Formfrage zu zwei Buchstaben: Vorlage oder Hausform", 24, MUTED, 1.6)
    y += 20; yy = y; x = M
    for ch, up in (("а", False), ("а", True), ("у", False), ("у", True)):
        y = yy
        w = setze(ch, 200, None, 1.0, x=x, upright=up)
        x += w + (60 if up is False else 160)
    y += 70; yy = y
    for i, (titel, up) in enumerate((("Vorlage (Textform)", False), ("Hausform (Upright), Vorschlag", True))):
        y = yy; x = M + i * 740
        setze(titel, 22, MUTED, 1.6, x=x)
        setze("а у · дата улица", 64, None, 1.5, x=x, upright=up)
        setze("Анна учит язык", 64, None, 1.4, x=x, upright=up)
    y += 10

    # 4. Probetexte
    y += 40
    setze("Russisch", 24, MUTED, 1.6)
    setze("Съешь же ещё этих мягких французских булок,", 44, None, 1.5)
    setze("да выпей чаю. Рудольф Штайнер, Goetheanum, Дорнах.", 44, None, 1.4)
    y += 20
    setze("Ukrainisch", 24, MUTED, 1.6)
    setze("Щастям б’єш жук їх глицю в фон й ґедзь пріч.", 44, None, 1.5)
    setze("Гетеанум у Дорнасі: їжак, ґанок, Європа, 2026.", 44, None, 1.4)
    y += 20
    setze("Neben Latein, gleiche Zeile", 24, MUTED, 1.6)
    setze("Hamburg Гамбург · Basel Базель · Kiew Київ · Zürich Цюрих", 44, None, 1.5)

    H = int(y + 80)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">\n'
           '<rect width="100%%" height="100%%" fill="%s"/>\n%s\n</svg>\n') % (W, H, W, H, PAPER, "\n".join(teile))
    return svg, W, H


def png(svg_path, w, h):
    js = """
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: %d, height: %d }, deviceScaleFactor: 1 });
  await p.setContent('<body style="margin:0">' + require('fs').readFileSync('%s', 'utf8') + '</body>');
  await p.waitForTimeout(500);
  await p.screenshot({ path: '%s' });
  await b.close();
})();""" % (w, h, svg_path, svg_path[:-4] + ".png")
    subprocess.run(["node", "-e", js], check=True,
                   env=dict(os.environ, NODE_PATH="/opt/node22/lib/node_modules"))


if __name__ == "__main__":
    svg, w, h = baue()
    with open(OUT + ".svg", "w", encoding="utf-8") as fh:
        fh.write(svg)
    print("SVG", OUT + ".svg", w, "x", h)
    if "--png" in sys.argv:
        png(OUT + ".svg", w, h)
        print("PNG", OUT + ".png")
