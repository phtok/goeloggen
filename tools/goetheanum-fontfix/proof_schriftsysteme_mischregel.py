#!/usr/bin/env python3
# Probe Mischregel (8. 12. 2026): jede Mischung von Hausschrift und Noto (und
# den bestehenden Begleitern) in allen fünf Hausschnitten, im Browser.
# Vorlage: docs/befunde/schriftsysteme-weitere-2026-12-07.md § Die Regel
#
# Noto unverändert: je System und Hausschnitt die statische Google-Datei im
# Gewicht der Regel (css2, Teilstücke), nur die Stücke, die der Probetext
# braucht, in einen Arbeitsordner (nicht ins Repo). Gesetzt als @font-face
# mit dem Hausgewicht, size-adjust und den Overrides der Regel.
#   python3 proof_schriftsysteme_mischregel.py ARBEITSORDNER
# Ausgabe: docs/befunde/schriftsysteme-mischregel-probe-1280.png und -375.png
import os, re, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
F = os.path.join(REPO, "assets/fonts/goetheanum")
VAR = os.path.join(F, "Webfonts/woff2/Goetheanum-Variabel-v3.0.woff2")
ARAB = os.path.join(F, "Webfonts/woff2/GoetheanumArabisch-Variabel.woff2")
SOURCE = os.path.join(F, "Fallback/SourceSans3-Variable.ttf")
OUT = os.path.join(REPO, "docs/befunde/schriftsysteme-mischregel-probe")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
HAUS = [("Leise", 265), ("Ruhig", 350), ("Klar", 440), ("Deutlich", 580), ("Laut", 680)]
NB = " "

# Titel, lang, Quelle (Google-Familie oder Datei), Gewichte je Hausschnitt,
# size-adjust %, Mustersatz. Quelle None: nur Hausschrift (Kyrillisch).
SYSTEME = [
    ("Chinesisch vereinfacht · Noto Sans SC", "zh-Hans", "Noto Sans SC", (280, 335, 400, 530, 660), 100,
     f"歌德馆（Goetheanum）位于瑞士多纳赫。2026年农业大会：每天9点开始。"),
    ("Chinesisch traditionell · Noto Sans TC", "zh-Hant", "Noto Sans TC", (280, 335, 400, 530, 660), 100,
     f"歌德館（Goetheanum）位於瑞士多納赫。2026年農業大會：每天9點開始。"),
    ("Japanisch · Noto Sans JP", "ja", "Noto Sans JP", (280, 335, 400, 530, 660), 100,
     "ゲーテアヌム（Goetheanum）は、スイスのドルナッハにあります。2026年農業会議。"),
    ("Koreanisch · Noto Sans KR", "ko", "Noto Sans KR", (265, 330, 390, 510, 650), 100,
     f"괴테아눔(Goetheanum)은 스위스 도르나흐에 있습니다. 2026년 농업{NB}회의."),
    ("Hebräisch · Noto Sans Hebrew", "he", "Noto Sans Hebrew", (215, 295, 360, 475, 570), 93,
     f"הגתאנום (Goetheanum) בדורנאך שבשווייץ. כנס החקלאות 2026."),
    ("Georgisch · Noto Sans Georgian", "ka", "Noto Sans Georgian", (250, 322, 372, 495, 587), 93,
     "გოეთეანუმი (Goetheanum) დორნახში, შვეიცარიაში. 2026 წელი."),
    ("Armenisch · Noto Sans Armenian (nur Regel)", "hy", "Noto Sans Armenian", (255, 323, 373, 520, 633), 93,
     "Գյոթեանումը (Goetheanum) գտնվում է Դոռնախում։ 2026 թվական։"),
    ("Thai · Noto Sans Thai (nur Regel)", "th", "Noto Sans Thai", (255, 323, 373, 500, 595), 93,
     "เกอเธอานุม (Goetheanum) ที่เมืองดอร์นัค ประเทศสวิตเซอร์แลนด์ ปี 2026"),
    ("Hindi · Noto Sans Devanagari (nur Regel)", "hi", "Noto Sans Devanagari", (275, 343, 400, 545, 640), 97,
     f"गोएथेनम (Goetheanum) स्विट्ज़रलैंड के डोर्नाख़ में है। कृषि सम्मेलन 2026।"),
    ("Arabisch · Goetheanum Arabisch (Haus)", "ar", ARAB, None, 100,
     "غوتيانوم (Goetheanum) في دورناخ، سويسرا. مؤتمر الزراعة 2026."),
    ("Kyrillisch · in der Hausschrift", "ru", None, None, 100,
     f"Гётеанум (Goetheanum) в{NB}Дорнахе, Швейцария. Сельскохозяйственная конференция 2026."),
    ("Griechisch · Source Sans 3", "el", SOURCE, None, 103,
     f"Το Goetheanum στο Ντόρναχ της Ελβετίας. Γεωργικό συνέδριο 2026."),
]
RTL = {"he", "ar"}


def holen(url, ziel=None):
    daten = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA})).read()
    if ziel:
        with open(ziel, "wb") as f:
            f.write(daten)
    return daten


def bereiche(s):
    for teil in s.split(","):
        a, _, b = teil.strip()[2:].partition("-")
        yield int(a, 16), int(b or a, 16)


def face(fam, url, gewicht, ur, sa):
    over = f"ascent-override:{75*100/sa:.1f}%;descent-override:{25*100/sa:.1f}%;line-gap-override:0%"
    ur = f"unicode-range:{ur};" if ur else ""
    return (f'@font-face{{font-family:"{fam}";src:url("file://{url}");font-weight:{gewicht};'
            f'{ur}size-adjust:{sa}%;{over}}}')


def main():
    arbeit = sys.argv[1]
    os.makedirs(arbeit, exist_ok=True)
    css, menge = [], {}
    for _, lang, quelle, gewichte, sa, text in SYSTEME:
        fam = f"Mix {lang}"
        if quelle is None:
            continue
        if gewichte is None:  # Datei im Repo, variabel
            css.append(face(fam, quelle, "190 725" if quelle == ARAB else "200 900", "U+0370-03FF,U+0600-06FF,U+FB50-FDFF,U+FE70-FEFF", sa))
            continue
        q = quelle.replace(" ", "+") + ":wght@" + ";".join(map(str, sorted(set(gewichte))))
        roh = holen("https://fonts.googleapis.com/css2?family=" + q).decode()
        for block in re.findall(r"@font-face\s*{(.*?)}", roh, re.S):
            w = int(re.search(r"font-weight:\s*(\d+)", block).group(1))
            url = re.search(r"url\((.*?)\)", block).group(1)
            ur = re.search(r"unicode-range:\s*(.*?);", block).group(1)
            if not any(a <= ord(c) <= b for c in text for a, b in bereiche(ur)):
                continue
            # Grundlatein und Ziffern bleiben der Hausschrift
            if all(b < 0x0100 for a, b in bereiche(ur)):
                continue
            ziel = os.path.join(arbeit, f"{lang}-{w}-" + url.rsplit("/", 1)[1])
            if not os.path.exists(ziel):
                holen(url, ziel)
            menge[lang] = menge.get(lang, 0) + os.path.getsize(ziel)
            for (_, hw), nw in zip(HAUS, gewichte):
                if nw == w:
                    css.append(face(fam, ziel, hw, ur, sa))
    teile = []
    for titel, lang, quelle, gewichte, _, text in SYSTEME:
        d = ' dir="rtl"' if lang in RTL else ""
        zeilen = "".join(
            f'<p class="t" lang="{lang}"{d} style="font-weight:{hw}"><span class="l" dir="ltr">{name}</span>{text}</p>'
            for name, hw in HAUS)
        teile.append(f'<section style="font-family:Haus,\'Mix {lang}\'"><h2>{titel}</h2>{zeilen}</section>')
    html = f"""<!doctype html><html lang="de"><meta charset="utf-8"><style>
@font-face{{font-family:Haus;src:url("file://{VAR}");font-weight:190 725;
  ascent-override:75%;descent-override:25%;line-gap-override:0%}}
{chr(10).join(css)}
body{{margin:0;padding:24px 16px;background:#fff;color:#23272b;font-family:Haus;font-kerning:normal}}  /* ds-ok Probeblatt */
section{{border-top:1px solid #c8cbcf;padding:8px 0 12px}}  /* ds-ok */
h2{{margin:0 0 4px;font:580 16px Haus;color:#23272b;text-wrap:balance}}  /* ds-ok */
p{{margin:0}}
.l{{display:inline-block;width:5.2em;font:440 15px Haus;color:#5b6168}}  /* ds-ok */
.t{{font-size:22px;line-height:1.66;text-wrap:pretty;text-spacing-trim:normal}}
.t[dir=rtl] .l{{float:right;text-align:right}}
</style><body>{"".join(teile)}</body></html>"""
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
    for l, b in menge.items():
        print(f"{l}: {b/1024:.0f} KB für den Probesatz in fünf Schnitten")


if __name__ == "__main__":
    main()
