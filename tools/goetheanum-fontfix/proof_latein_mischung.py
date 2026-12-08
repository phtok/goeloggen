#!/usr/bin/env python3
# Probe (8. 12. 2026): lateinische Sprachen mit Zeichen, die der Hausschrift
# fehlen. Zeile 1 je Sprache: Hausschrift, fehlende Zeichen aus Noto Sans
# (Mischung im Wort, farbig markiert). Zeile 2: ganzer Satz in Source Sans 3.
# Befund: docs/befunde/latein-erweiterung-2026-12-08.md
#   python3 proof_latein_mischung.py PFAD/NotoSans[wdth,wght].ttf
# Ausgabe: docs/befunde/latein-erweiterung-probe-1280.png und -375.png
import os, subprocess, sys, tempfile
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
F = os.path.join(REPO, "assets/fonts/goetheanum")
VAR = os.path.join(F, "Variable/Goetheanum-Variabel-v3.0.otf")
SOURCE = os.path.join(F, "Fallback/SourceSans3-Variable.ttf")
OUT = os.path.join(REPO, "docs/befunde/latein-erweiterung-probe")
PROBEN = [
    ("Vietnamesisch", "vi", "Goetheanum ở Dornach, Thụy Sĩ, là trung tâm của Hội Nhân Trí Học. Hội nghị Nông nghiệp năm 2026 bắt đầu lúc 9 giờ."),
    ("Pinyin", "zh-Latn", "Gēdé guǎn (Goetheanum) wèiyú Ruìshì Duōnàhè; lǜsè nóngyè dàhuì, nǚ, Lǚ."),
    ("Ewe, Akan", "ee", "Ɔdɔ, ɖeka, ɣe, ʋu: Agbledede ƒe takpekpe le Goetheanum, 2026."),
    ("Māori, Hawaiisch", "haw", "Te Whare Wānanga o Goetheanum; ʻōlelo Hawaiʻi, ʻĀina."),
]


def main():
    noto = sys.argv[1]
    cm = TTFont(VAR).getBestCmap()
    teile = []
    for name, lang, text in PROBEN:
        markiert = "".join(f'<span class="m">{c}</span>' if ord(c) not in cm else c for c in text)
        fehlt = len({c for c in text if ord(c) not in cm})
        for titel, w in (("Klar", 440), ("Laut", 680)):
            teile.append(
                f'<section style="font-weight:{w}"><h2>{name} · {titel} · {fehlt} Zeichen fehlen der Hausschrift</h2>'
                f'<p class="t" lang="{lang}" style="font-family:Haus,Noto"><span class="l">gemischt</span>{markiert}</p>'
                f'<p class="t" lang="{lang}" style="font-family:Source"><span class="l">Source</span>{text}</p></section>')
    html = f"""<!doctype html><html lang="de"><meta charset="utf-8"><style>
@font-face{{font-family:Haus;src:url("file://{VAR}");font-weight:190 725}}
@font-face{{font-family:Noto;src:url("file://{noto}");font-weight:100 900;size-adjust:93%}}
@font-face{{font-family:Source;src:url("file://{SOURCE}");font-weight:200 900;size-adjust:103%}}
body{{margin:0;padding:24px 16px;background:#fff;color:#23272b;font-family:Haus;font-kerning:normal}}  /* ds-ok Probeblatt */
section{{border-top:1px solid #c8cbcf;padding:8px 0 12px}}  /* ds-ok */
h2{{margin:0 0 4px;font:580 16px Haus;text-wrap:balance}}
p{{margin:0}}
.l{{display:inline-block;width:5.4em;font:440 15px Haus;color:#5b6168}}  /* ds-ok */
.t{{font-size:24px;line-height:1.66;text-wrap:pretty}}
.m{{color:#b3261e}}  /* ds-ok Markierung im Probeblatt */
</style><body>{"".join(teile)}</body></html>"""
    with tempfile.TemporaryDirectory() as tmp:
        seite = os.path.join(tmp, "p.html")
        open(seite, "w").write(html)
        js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();
for (const w of [1280,375]) {{const p=await b.newPage({{viewport:{{width:w,height:800}},deviceScaleFactor:1}});
await p.goto('file://{seite}');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({{path:'{OUT}-'+w+'.png',fullPage:true}});}}await b.close();}})();"""
        subprocess.run(["node", "-e", js], check=True)


if __name__ == "__main__":
    main()
