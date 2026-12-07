#!/usr/bin/env python3
# Probe K3 (7. 12. 2026): Kyrillisch eingebaut, in allen sieben Schnitten.
# Plan: docs/befunde/schriftsysteme-3.0-2026-11-26.md, Etappe K3.
# Befund: docs/befunde/kyrillisch-k3-2026-12-07.md
#
# Setzt im Browser (Chromium, mit Kerning) aus der ausgelieferten Goetheanum
# Variabel (Webfont woff2) allein: je Schnitt Alphabet, Probetexte, Kerning
# gegen Latein, Ziffern und Satzzeichen, Doppelgänger. Dazu Messwerte
# (Stamm, x-Höhe, Versalhöhe) Kyrillisch gegen Latein an jedem Schnitt.
#
# Ausgabe: docs/befunde/kyrillisch-k3-probe-1280.png und -375.png.
# Aufruf:  python3 tools/goetheanum-fontfix/proof_kyrillisch_k3.py [--messen]
import os, subprocess, sys, tempfile
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.boundsPen import BoundsPen

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
HAUS = os.path.join(REPO, "assets/fonts/goetheanum/Variable/Goetheanum-Variabel-v2.9.otf")
WEB = os.path.join(REPO, "assets/fonts/goetheanum/Webfonts/woff2/Goetheanum-Variabel-v2.9.woff2")
OUT = os.path.join(REPO, "docs/befunde/kyrillisch-k3-probe")
SCHNITTE = [("Flüstern", 190), ("Leise", 265), ("Ruhig", 350), ("Klar", 440),
            ("Deutlich", 580), ("Laut", 680), ("Schreien", 725)]
GROSS = "АБВГҐДЕЄЁЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
NB = "\u00a0"


def gruppen(abc, n=13):
    """Alphabet in Dreizehnergruppen, Umbruch nur zwischen den Gruppen."""
    return "<wbr>".join(abc[i:i + n] for i in range(0, len(abc), n))


def messen():
    from build_kyrillisch_k2 import stamm
    print("Schnitt     Stamm n/н   x-Höhe x/х   Versal H/Н   Breite H/Н")
    for name, w in SCHNITTE:
        werte = []
        for pfad, z in ((HAUS, "nxHH"), (HAUS, "нхНН")):
            ft = instantiateVariableFont(TTFont(pfad), {"wght": w}); gs = ft.getGlyphSet(); cm = ft.getBestCmap()
            def hoehe(ch):
                bp = BoundsPen(gs); gs[cm[ord(ch)]].draw(bp); return bp.bounds[3]
            werte.append((stamm(gs, cm[ord(z[0])]), hoehe(z[1]), hoehe(z[2]), ft["hmtx"][cm[ord(z[3])]][0]))
        (a, b) = werte
        print("%-9s %5.1f/%5.1f   %4.0f/%4.0f    %4.0f/%4.0f    %4d/%4d" %
              (name, a[0], b[0], a[1], b[1], a[2], b[2], a[3], b[3]))


def seite():
    teile = []
    for name, w in SCHNITTE:
        teile.append(f"""
<section style="font-weight:{w}">
  <p class="k">{name} {w}</p>
  <p class="abc">{gruppen(GROSS)}</p>
  <p class="abc">{gruppen(GROSS.lower())}</p>
  <p class="t">Съешь же ещё этих мягких французских булок, да{NB}выпей чаю.</p>
  <p class="t">Щастям б’єш жук їх глицю в{NB}фон й{NB}ґедзь пріч.</p>
  <p class="t">Goetheanum{NB}Гетеанум{NB}· Dornach{NB}Дорнах{NB}· Basel{NB}Базель{NB}· Kiew{NB}Київ</p>
  <p class="p">«Тот» „Ура“ (Гёте) Р.{NB}Г.{NB}У. 1919{NB}г. ТВ-7 Г-н{NB}Ф. «Учитель»</p>
  <p class="p">То Та Те Ту Ул Гд Го Ру Ау АУ Ть Ry Те To Ta Te</p>
  <p class="p">Hн{NB}Нn Oо{NB}Ое Ap{NB}Ар Kк{NB}Кk Mм{NB}Мm Xx{NB}Хх</p>
</section>""")
    return f"""<!doctype html><html lang="ru"><meta charset="utf-8">
<style>
@font-face {{ font-family: Probe; src: url("file://{WEB}"); font-weight: 190 725; }}
body {{ margin: 0; padding: 24px 16px; background: #fff; color: #23272b;  /* ds-ok Probeblatt */
  font-family: Probe; font-kerning: normal; }}
section {{ border-top: 1px solid #c8cbcf; padding: 8px 0 18px; }}  /* ds-ok */
p {{ margin: 0; }}
.k {{ font-size: 16px; color: #5b6168; font-weight: 440; }}  /* ds-ok */
.abc {{ font-size: 38px; line-height: 1.25; text-wrap: balance; }}
.t {{ font-size: 22px; line-height: 1.45; text-wrap: pretty; }}
.p {{ font-size: 30px; line-height: 1.4; text-wrap: balance; }}
</style><body>{''.join(teile)}</body></html>"""


def bilder():
    with tempfile.TemporaryDirectory() as tmp:
        html = os.path.join(tmp, "probe.html")
        open(html, "w", encoding="utf-8").write(seite())
        js = """
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const w of [1280, 375]) {
    const p = await b.newPage({ viewport: { width: w, height: 800 }, deviceScaleFactor: 1 });
    await p.goto('file://%s'); await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300);
    await p.screenshot({ path: '%s-' + w + '.png', fullPage: true });
  }
  await b.close();
})();""" % (html, OUT)
        subprocess.run(["node", "-e", js], check=True,
                       env=dict(os.environ, NODE_PATH="/opt/node22/lib/node_modules"))
    print("PNG", OUT + "-1280.png", OUT + "-375.png")


if __name__ == "__main__":
    if "--messen" in sys.argv: messen()
    else: bilder()
