#!/usr/bin/env python3
# Probe K3 (7. 12. 2026): Kyrillisch in der Hausschrift, Strich-Null.
# Befund: docs/befunde/kyrillisch-k3-2026-12-07.md
#
# Setzt im Browser (Chromium, mit Kerning) aus den ausgelieferten Webfonts:
# je Schnitt Alphabet, Probetexte, Kerning gegen Satzzeichen; dazu die
# Strich-Null je Schnitt, einmal gesetzt (Non-Zero) und einmal als Pfad mit
# Gerade-Ungerade-Füllung, wie PDF-Renderer sie oft anwenden (vorher: Löcher).
#
# Ausgabe: docs/befunde/kyrillisch-k3-probe-1280.png und -375.png.
# Aufruf:  python3 tools/goetheanum-fontfix/proof_k3.py
import os, subprocess, sys, tempfile
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
WF = os.path.join(REPO, "assets/fonts/goetheanum/Webfonts/woff2")
OFFICE = os.path.join(REPO, "assets/fonts/goetheanum/Office")
OUT = os.path.join(REPO, "docs/befunde/kyrillisch-k3-probe")
SCHNITTE = [("Leise", 265), ("Ruhig", 350), ("Klar", 440), ("Deutlich", 580), ("Laut", 680)]
GROSS = "АБВГҐДЕЄЁЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
NB = " "


def null_svg(pfad, alt=None):
    """Strich-Null als Pfad mit fill-rule evenodd; alt = Datei aus git."""
    ft = TTFont(pfad); cm = ft.getBestCmap(); gs = ft.getGlyphSet()
    z = None
    for fr in ft["GSUB"].table.FeatureList.FeatureRecord:
        if fr.FeatureTag == "zero":
            L = ft["GSUB"].table.LookupList.Lookup[fr.Feature.LookupListIndex[0]]
            st = L.SubTable[0]; st = st.ExtSubTable if L.LookupType == 7 else st
            z = st.mapping[cm[0x30]]
    p = SVGPathPen(gs); gs[z].draw(p)
    return ('<svg viewBox="0 -760 640 1000" width="64" height="100"><path transform="scale(1,-1)" '
            'fill="currentColor" fill-rule="evenodd" d="%s"/></svg>' % p.getCommands())


def git_datei(rel, rev="6adc5d6"):
    blob = subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (rev, rel)], capture_output=True, check=True).stdout
    t = tempfile.NamedTemporaryFile(suffix=os.path.splitext(rel)[1], delete=False); t.write(blob); t.close()
    return t.name


def seite():
    ff = "".join(f"""@font-face{{font-family:G{w};src:url("file://{WF}/Goetheanum-Schrift-v2.9-{n}.woff2")}}"""
                 for n, w in SCHNITTE)
    teile = []
    for n, w in SCHNITTE:
        teile.append(f"""
<section style="font-family:G{w}">
  <p class="k">{n}</p>
  <p class="abc">{GROSS}</p>
  <p class="abc">{GROSS.lower()}</p>
  <p class="t">Съешь же ещё этих мягких французских булок, да{NB}выпей чаю.</p>
  <p class="t">Щастям б’єш жук їх глицю в{NB}фон й{NB}ґедзь пріч.</p>
  <p class="t">«Гетеанум», Г.{NB}Т., У., Р.{NB}С. — Goetheanum{NB}· Дорнах{NB}2026</p>
</section>""")
    nullen = []
    for n, w in SCHNITTE:
        neu = os.path.join(OFFICE, "GoetheanumSchrift%s.ttf" % n)
        alt = git_datei("assets/fonts/goetheanum/Office/GoetheanumSchrift%s.ttf" % n)
        nullen.append(f"""<figure><figcaption>{n}</figcaption>
  <span class="z" style="font-family:G{w}">0</span>{null_svg(alt)}{null_svg(neu)}</figure>""")
    return f"""<!doctype html><meta charset="utf-8"><style>
{ff}
body{{margin:24px;background:#fff;color:#111;font:16px/1.4 sans-serif}}
section{{margin:0 0 18px}}
.k{{font:600 14px/1 sans-serif;color:#555;margin:0 0 4px}}
.abc{{font-size:30px;margin:0;overflow-wrap:anywhere;font-kerning:normal}}
.t{{font-size:24px;margin:2px 0;font-kerning:normal}}
h2{{font:600 16px sans-serif;margin:24px 0 8px}}
.nullen{{display:flex;flex-wrap:wrap;gap:18px}}
figure{{margin:0;text-align:center}} figcaption{{font:13px sans-serif;color:#555}}
.z{{font-size:100px;line-height:100px;font-feature-settings:"zero";display:inline-block;width:64px}}
</style>
{"".join(teile)}
<h2>Strich-Null: gesetzt · vorher Gerade-Ungerade · nachher Gerade-Ungerade (Office-TTF)</h2>
<div class="nullen">{"".join(nullen)}</div>"""


def main():
    html = os.path.join(tempfile.mkdtemp(), "k3.html")
    open(html, "w").write(seite())
    js = """
const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const w of [1280, 375]) {
    const p = await b.newPage({viewport: {width: w, height: 800}});
    await p.goto('file://%s'); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({path: '%s-' + w + '.png', fullPage: true});
  }
  await b.close();
})();""" % (html, OUT)
    subprocess.run(["node", "-e", js], check=True)
    print("geschrieben: %s-1280.png, -375.png" % OUT)


if __name__ == "__main__":
    main()
