#!/usr/bin/env python3
"""Probe V2b: die eingebauten Zeichen aus den ausgelieferten Dateien, je Zeile
darunter Noto Sans (blau) auf gleicher Grundlinie und x-Höhe.

  python3 proof_latein_v2b.py ZIEL     → ZIEL/latein-v2b-{formen,stapel,saetze-1280,saetze-375}.png

Formen: Variable bei 190 440 680 725, Kursive bei 440; Kapitälchen (smcp);
Stapel: Versalien mit zwei Akzenten aus den statischen Schnitten, rote Linie
auf winAscent (darüber schneidet Word unter Windows ab).
"""
import os, sys, subprocess, unicodedata as ud
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
F = os.path.join(REPO, "assets/fonts/goetheanum")
NOTO = os.path.join(HERE, "sources/noto")
import entwurf_latein_v2a as E

NEU = "".join(chr(u) for u in E.VIET + E.PINYIN + E.AFRIKA)
KLEIN = "".join(c for c in NEU if c.islower())
STAPEL = "ẤẦẨẪẬẮẰẲẴẶẾỀỂỄỆỐỒỔỖỘỚỜỞỠỢỨỪỬỮỰǕǗǙǛ"
SAETZE = [
    ("Vietnamesisch", "Tiếng Việt có sáu thanh: ma, mà, má, mả, mã, mạ. Người ở đâu? Ở Hà Nội, những ngày đẹp trời."),
    ("Pinyin", "Zhōngguó rén ài hē chá. Lǜsè de shù, nǚ’ér, lǘ, lüè."),
    ("Ewe, Fon", "Ɖevi aɖe ɖe ŋku ɖe ɔ̃. Ɣe ɖe ʋu ƒe nu. Ɔ Ɖ Ɛ Ƒ Ɣ Ʋ"),
    ("Hawaiisch", "Hawaiʻi, ʻōlelo, ʻohana, Oʻahu"),
]

CSS = [f'@font-face{{font-family:V;font-weight:190 725;src:url("file://{F}/Variable/Goetheanum-Variabel-v3.0.otf")}}',
       f'@font-face{{font-family:K;font-weight:190 725;font-style:italic;src:url("file://{F}/Variable/Goetheanum-Kursiv-Variabel-v3.0.otf")}}']
CSS += [f'@font-face{{font-family:N;font-weight:100 900;size-adjust:93%;src:url("file://{NOTO}/noto-sans-{t}-wght-normal.woff2")}}'
        for t in ("latin", "latin-ext", "vietnamese")]
CSS += [f'@font-face{{font-family:N;font-style:italic;font-weight:100 900;size-adjust:93%;src:url("file://{NOTO}/noto-sans-{t}-wght-italic.woff2")}}'
        for t in ("latin", "latin-ext", "vietnamese")]
for c in ("Leise", "Klar", "Laut"):
    CSS.append(f'@font-face{{font-family:S{c};src:url("file://{F}/Fonts/Goetheanum-Schrift-v3.0-{c}.otf")}}')
STIL = """body{margin:0;padding:16px;background:#fff;color:#23272b;font:15px sans-serif}
h2{font:600 15px sans-serif;color:#5b6168;margin:18px 0 4px}
.z{white-space:nowrap;line-height:1.25}.n{color:#2f6f9f}
.l{font:600 13px sans-serif;color:#5b6168;margin-top:8px}
.s{position:relative;display:inline-block}
.wa{position:absolute;left:0;right:0;border-top:1px solid #c0392b}
p{margin:4px 0 10px;max-width:100%}"""


def seite(body, name, breite, ziel):
    html = f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><style>{"".join(CSS)}{STIL}</style>{body}'
    pfad = os.path.join(ziel, name)
    open(pfad + ".html", "w").write(html)
    js = (f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();"
          f"const p=await b.newPage({{viewport:{{width:{breite},height:600}}}});await p.goto('file://{pfad}.html');"
          f"await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:'{pfad}.png',fullPage:true}});await b.close();}})();")
    subprocess.run(["node", "-e", js], check=True)
    return pfad + ".png"


def formen(ziel):
    teile = []
    gruppen = [NEU[i:i + 24] for i in range(0, len(NEU), 24)]
    for w, kursiv in ((190, False), (440, False), (680, False), (725, False), (440, True)):
        st = "italic" if kursiv else "normal"
        teile.append(f'<div class="l">{"Kursiv " if kursiv else ""}{w}</div>')
        for g in gruppen:
            teile.append(f'<div class="z" style="font:{st} {w} 54px {"K" if kursiv else "V"}">{g}</div>'
                         f'<div class="z n" style="font:{st} {w} 54px N">{g}</div>')
    teile.append('<div class="l">Kapitälchen (smcp), Klar und Laut</div>')
    for w in (440, 680):
        teile.append(f'<div class="z" style="font:{w} 54px V;font-variant-caps:small-caps">{KLEIN[:24]}</div>'
                     f'<div class="z" style="font:{w} 54px V;font-variant-caps:small-caps">{KLEIN[24:]}</div>')
    return seite("<h2>Latein V2b: eingebaute Zeichen, darunter Noto Sans</h2>" + "".join(teile), "latein-v2b-formen", 1600, ziel)


def stapel(ziel):
    from fontTools.ttLib import TTFont
    teile = ["<h2>Versal-Stapel in den statischen Schnitten, rote Linie: winAscent</h2>"]
    gr = 120
    for c in ("Leise", "Klar", "Laut"):
        ft = TTFont(f"{F}/Fonts/Goetheanum-Schrift-v3.0-{c}.otf")
        wa = ft["OS/2"].usWinAscent; asc = ft["hhea"].ascent; upm = ft["head"].unitsPerEm
        # Zeile so hoch wie winAscent + winDescent, Grundlinie bei winAscent
        h = (wa + ft["OS/2"].usWinDescent) / upm
        a, d = ft["OS/2"].sTypoAscender / upm, -ft["OS/2"].sTypoDescender / upm
        grund = (h - a - d) / 2 + a                 # Grundlinie unter der Zeilenoberkante (em)
        teile.append(f'<div class="l">{c}</div><div class="s" style="font:{gr}px S{c};line-height:{h}">'
                     f'<span class="z">{STAPEL}</span><div class="wa" style="top:{(grund - wa / upm) * gr:.1f}px"></div></div>')
    return seite("".join(teile), "latein-v2b-stapel", 2600, ziel)


def saetze(ziel):
    out = []
    for breite in (1280, 375):
        gr = 28 if breite > 400 else 20
        teile = []
        for lab, t in SAETZE:
            teile.append(f'<div class="l">{lab}</div>')
            for w, kursiv in ((440, False), (680, False), (440, True)):
                st = "italic" if kursiv else "normal"
                teile.append(f'<p style="font:{st} {w} {gr}px/1.5 {"K" if kursiv else "V"};text-wrap:pretty">{t}</p>')
        out.append(seite("".join(teile), f"latein-v2b-saetze-{breite}", breite, ziel))
    return out


if __name__ == "__main__":
    ziel = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    os.makedirs(ziel, exist_ok=True)
    for p in [formen(ziel), stapel(ziel)] + saetze(ziel):
        print(p)
