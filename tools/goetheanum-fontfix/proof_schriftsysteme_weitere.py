#!/usr/bin/env python3
# Probe weitere Schriftsysteme (7. 12. 2026): Mustersätze in Noto neben der
# Hausschrift, im Browser. Befund: docs/befunde/schriftsysteme-weitere-2026-12-07.md
#
# Die Noto-Dateien liegen NICHT im Repo (nicht entschieden). Aufruf mit dem
# Ordner, in den sie aus github.com/google/fonts (ofl/notosans*) geladen wurden:
#   python3 proof_schriftsysteme_weitere.py ORDNER
# Braucht fontTools (venv). Je Hausschnitt wird jede Noto-Schrift auf den
# Probetext beschnitten und am gemessenen Gewicht gleichen Stamms festgesetzt
# (Tabelle ABGLEICH), so wie es eine Schwesterdatei mit avar täte.
# Ausgabe: docs/befunde/schriftsysteme-weitere-probe-1280.png und -375.png
import os, subprocess, sys, tempfile
from fontTools.ttLib import TTFont
from fontTools.subset import Subsetter, Options
from fontTools.varLib.instancer import instantiateVariableFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
VAR = os.path.join(REPO, "assets/fonts/goetheanum/Webfonts/woff2/Goetheanum-Variabel-v3.0.woff2")
OUT = os.path.join(REPO, "docs/befunde/schriftsysteme-weitere-probe")
NB = " "

# Sprache, Datei, Mustersatz, Noto-wght gleichen Stamms für Leise/Klar/Laut
# (gemessen, siehe Befund § Gewichte), size-adjust
PROBEN = [
    ("zh-Hans", "NotoSansSC[wght].ttf", "歌德馆（Goetheanum）位于瑞士多纳赫，是人智学协会的中心。2026年秋季大会。", (280, 400, 660), 100),
    ("zh-Hant", "NotoSansTC[wght].ttf", "歌德館（Goetheanum）位於瑞士多納赫，是人智學協會的中心。", (280, 400, 660), 100),
    ("ja", "NotoSansJP[wght].ttf", "ゲーテアヌム（Goetheanum）は、スイスのドルナッハにある普遍アントロポゾフィー協会の本部です。", (280, 400, 660), 100),
    ("ko", "NotoSansKR[wght].ttf", "괴테아눔(Goetheanum)은 스위스 도르나흐에 있는 일반인지학협회의 본부입니다.", (270, 390, 650), 100),
    ("he", "NotoSansHebrew[wdth,wght].ttf", "הגתאנום (Goetheanum) בדורנאך שבשווייץ הוא מרכז החברה האנתרופוסופית.", (215, 360, 570), 93),
    ("hi", "NotoSansDevanagari[wdth,wght].ttf", "गोएथेनम (Goetheanum) स्विट्ज़रलैंड के डोर्नाख़ में एंथ्रोपोसोफ़िकल सोसाइटी का केंद्र है।", (275, 400, 640), 97),
    ("th", "NotoSansThai[wdth,wght].ttf", "เกอเธอานุม (Goetheanum) ตั้งอยู่ที่เมืองดอร์นัค ประเทศสวิตเซอร์แลนด์", (255, 375, 595), 93),
    ("ka", "NotoSansGeorgian[wdth,wght].ttf", "გოეთეანუმი (Goetheanum) მდებარეობს დორნახში, შვეიცარიაში.", (250, 370, 590), 93),
    ("hy", "NotoSansArmenian[wdth,wght].ttf", "Գյոթեանումը (Goetheanum) գտնվում է Շվեյցարիայի Դոռնախ քաղաքում։", (255, 375, 635), 93),
]
VI = "Goetheanum ở Dornach, Thụy Sĩ, là trung tâm của Hội Nhân Trí Học."
SCHNITTE = [("Leise", 265), ("Klar", 440), ("Laut", 680)]


def schnitt(src, text, wght, ziel):
    f = TTFont(src)
    o = Options(); o.layout_features = ["*"]; o.name_IDs = ["*"]
    s = Subsetter(o); s.populate(text=text + "（）。，、 "); s.subset(f)
    loc = {"wght": wght}
    if any(a.axisTag == "wdth" for a in f["fvar"].axes):
        loc["wdth"] = 100
    instantiateVariableFont(f, loc, inplace=True)
    f.save(ziel)


def seite(ordner, tmp):
    css, teile = [], []
    for i, (lang, datei, text, gewichte, sa) in enumerate(PROBEN):
        for (name, hw), nw in zip(SCHNITTE, gewichte):
            ziel = os.path.join(tmp, f"{i}-{hw}.ttf")
            schnitt(os.path.join(ordner, datei), text, nw, ziel)
            # Sprach-Ausschnitt: alles ausser Grundlatein (wie unicode-range)
            css.append(f'@font-face{{font-family:P{i};src:url("file://{ziel}");font-weight:{hw};'
                       f'unicode-range:U+0100-FFFF;size-adjust:{sa}%;'
                       f'ascent-override:{75*100/sa:.1f}%;descent-override:{25*100/sa:.1f}%;line-gap-override:0%}}')
    for name, hw in SCHNITTE:
        zeilen = "".join(
            f'<p class="t" lang="{l}"{" dir=rtl" if l == "he" else ""} style="font-family:Haus,P{i}">'
            f'<span class="l" dir="ltr">{l}</span>{t}</p>'
            for i, (l, _, t, _, _) in enumerate(PROBEN))
        teile.append(f'<section style="font-weight:{hw}"><p class="k">{name} {hw}</p>{zeilen}</section>')
    teile.append(f'<section style="font-weight:440"><p class="k">Vietnamesisch heute: Hausschrift, Lücken aus der Ersatzschrift</p>'
                 f'<p class="t" lang="vi" style="font-family:Haus,Ersatz"><span class="l">vi</span>{VI}</p></section>')
    return f"""<!doctype html><html lang="de"><meta charset="utf-8">
<style>
@font-face{{font-family:Haus;src:url("file://{VAR}");font-weight:190 725;
  ascent-override:75%;descent-override:25%;line-gap-override:0%}}
@font-face{{font-family:Ersatz;src:local("DejaVu Sans")}}
{chr(10).join(css)}
body{{margin:0;padding:24px 16px;background:#fff;color:#23272b;font-family:Haus;font-kerning:normal}}  /* ds-ok Probeblatt */
section{{border-top:1px solid #c8cbcf;padding:8px 0 16px}}  /* ds-ok */
p{{margin:0}}
.k{{font:440 16px Haus;color:#5b6168}}  /* ds-ok */
.l{{display:inline-block;width:3.6em;font:440 16px Haus;color:#5b6168}}  /* ds-ok */
.t{{font-size:24px;line-height:1.66;text-wrap:pretty}}
</style><body>{"".join(teile)}</body></html>"""


def main():
    ordner = sys.argv[1]
    with tempfile.TemporaryDirectory() as tmp:
        html = os.path.join(tmp, "probe.html")
        with open(html, "w") as h:
            h.write(seite(ordner, tmp))
        js = f"""const {{chromium}}=require('playwright');(async()=>{{
const b=await chromium.launch();
for (const w of [1280,375]) {{
 const p=await b.newPage({{viewport:{{width:w,height:800}},deviceScaleFactor:1}});
 await p.goto('file://{html}'); await p.evaluate(()=>document.fonts.ready);
 await p.screenshot({{path:'{OUT}-'+w+'.png',fullPage:true}});
}}
await b.close();}})();"""
        subprocess.run(["node", "-e", js], check=True)
    print(OUT + "-1280.png", OUT + "-375.png")


if __name__ == "__main__":
    main()
