#!/usr/bin/env python3
# Probe Mischregel (8. 12. 2026): Noto CJK unverändert, als Teilstücke von
# Google in den gemessenen Gewichten, neben der Hausschrift.
# Vorlage: docs/befunde/schriftsysteme-weitere-2026-12-07.md § Mischregel
#
# Lädt je Sprache und Hausschnitt die Google-CSS (css2, wght = Noto-Gewicht
# gleichen Stamms), dazu nur die Teilstücke, die der Probetext braucht, in
# einen Arbeitsordner (nicht ins Repo), setzt sie als @font-face mit dem
# Hausgewicht und lässt Chromium setzen. Meldet die geladene Menge je Sprache.
#   python3 proof_schriftsysteme_mischregel.py ARBEITSORDNER
# Ausgabe: docs/befunde/schriftsysteme-mischregel-probe-1280.png und -375.png
import os, re, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
VAR = os.path.join(REPO, "assets/fonts/goetheanum/Webfonts/woff2/Goetheanum-Variabel-v3.0.woff2")
OUT = os.path.join(REPO, "docs/befunde/schriftsysteme-mischregel-probe")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
HAUS = [("Leise", 265), ("Ruhig", 350), ("Klar", 440), ("Deutlich", 580), ("Laut", 680)]

# lang, Google-Familie, Noto-Gewicht je Hausschnitt (gemessen), Mustersatz
SPRACHEN = [
    ("zh-Hans", "Noto Sans SC", (280, 335, 400, 530, 660),
     "歌德馆（Goetheanum）位于瑞士多纳赫，是人智学协会的中心。2026年农业大会：每天9点开始。"),
    ("zh-Hant", "Noto Sans TC", (280, 335, 400, 530, 660),
     "歌德館（Goetheanum）位於瑞士多納赫，是人智學協會的中心。2026年農業大會：每天9點開始。"),
    ("ja", "Noto Sans JP", (280, 335, 400, 530, 660),
     "ゲーテアヌム（Goetheanum）は、スイスのドルナッハにある普遍アントロポゾフィー協会の本部です。"),
    ("ko", "Noto Sans KR", (265, 330, 390, 510, 650),
     "괴테아눔(Goetheanum)은 스위스 도르나흐에 있는 일반인지학협회의 본부입니다. 2026년 농업 회의."),
]
# Zeichen gleicher Nummer, verschiedener Form je Sprache (Han-Vereinheitlichung)
GLEICH = "直 骨 角 誤 写"


def holen(url, ziel=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    daten = urllib.request.urlopen(req).read()
    if ziel:
        with open(ziel, "wb") as f:
            f.write(daten)
    return daten


def bereiche(s):
    for teil in s.split(","):
        a, _, b = teil.strip()[2:].partition("-")
        yield int(a, 16), int(b or a, 16)


def main():
    arbeit = sys.argv[1]
    os.makedirs(arbeit, exist_ok=True)
    css, menge = [], {}
    for lang, fam, gewichte, text in SPRACHEN:
        zeichen = set(text + GLEICH)
        q = fam.replace(" ", "+") + ":wght@" + ";".join(map(str, sorted(set(gewichte))))
        quelle = holen("https://fonts.googleapis.com/css2?family=" + q).decode()
        for block in re.findall(r"@font-face\s*{(.*?)}", quelle, re.S):
            w = int(re.search(r"font-weight:\s*(\d+)", block).group(1))
            url = re.search(r"url\((.*?)\)", block).group(1)
            ur = re.search(r"unicode-range:\s*(.*?);", block).group(1)
            if not any(a <= ord(c) <= b for c in zeichen for a, b in bereiche(ur)):
                continue
            ziel = os.path.join(arbeit, f"{lang}-{w}-" + url.rsplit("/", 1)[1])
            if not os.path.exists(ziel):
                holen(url, ziel)
            menge[lang] = menge.get(lang, 0) + os.path.getsize(ziel)
            for (_, hw), nw in zip(HAUS, gewichte):
                if nw == w:
                    css.append(f'@font-face{{font-family:"Mix {lang}";src:url("file://{ziel}");'
                               f'font-weight:{hw};unicode-range:{ur}}}')
    zeilen = []
    for name, hw in HAUS:
        z = "".join(f'<p class="t" lang="{l}" style="font-family:Haus,\'Mix {l}\'">'
                    f'<span class="l">{l}</span>{t}</p>' for l, _, _, t in SPRACHEN)
        zeilen.append(f'<section style="font-weight:{hw}"><p class="k">{name} {hw}</p>{z}</section>')
    z = "".join(f'<span lang="{l}" style="font-family:\'Mix {l}\'">'
                f'<span class="l">{l}</span>{GLEICH}</span>' for l, _, _, _ in SPRACHEN)
    zeilen.append(f'<section style="font-weight:440"><p class="k">Gleiche Zeichennummer, vier Formen: '
                  f'nur das lang-Attribut wählt richtig</p><p class="t g">{z}</p></section>')
    html = f"""<!doctype html><html lang="de"><meta charset="utf-8"><style>
@font-face{{font-family:Haus;src:url("file://{VAR}");font-weight:190 725;
  ascent-override:75%;descent-override:25%;line-gap-override:0%}}
{chr(10).join(css)}
body{{margin:0;padding:24px 16px;background:#fff;color:#23272b;font-family:Haus;font-kerning:normal}}  /* ds-ok Probeblatt */
section{{border-top:1px solid #c8cbcf;padding:8px 0 16px}}  /* ds-ok */
p{{margin:0}}
.k{{font:440 16px Haus;color:#5b6168}}  /* ds-ok */
.l{{display:inline-block;width:3.6em;font:440 16px Haus;color:#5b6168}}  /* ds-ok */
.t{{font-size:24px;line-height:1.66;text-wrap:pretty;text-spacing-trim:normal}}
.g span{{margin-right:1.5em;white-space:nowrap}}
</style><body>{"".join(zeilen)}</body></html>"""
    seite = os.path.join(arbeit, "probe.html")
    with open(seite, "w") as f:
        f.write(html)
    js = f"""const {{chromium}}=require('playwright');(async()=>{{
const b=await chromium.launch();
for (const w of [1280,375]) {{
 const p=await b.newPage({{viewport:{{width:w,height:800}},deviceScaleFactor:1}});
 await p.goto('file://{seite}'); await p.evaluate(()=>document.fonts.ready);
 await p.screenshot({{path:'{OUT}-'+w+'.png',fullPage:true}});
}}
await b.close();}})();"""
    subprocess.run(["node", "-e", js], check=True)
    for l, kb in menge.items():
        print(f"{l}: {kb/1024:.0f} KB für Probetext in fünf Schnitten")


if __name__ == "__main__":
    main()
