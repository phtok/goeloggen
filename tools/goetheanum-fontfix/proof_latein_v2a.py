#!/usr/bin/env python3
# Probe V2a (8. 12. 2026): Haken, Horn, Vietnamesisch, Pinyin, Westafrika.
# Plan: docs/befunde/latein-erweiterung-2026-12-08.md § Plan V2, Etappe V2a.
# Befund: docs/befunde/latein-v2a-2026-12-08.md
#
# Baut mit entwurf_latein_v2a.py je Schnitt eine Probeschrift (aufrecht und
# Kursive) und setzt im Browser (Chromium, mit Kerning):
#   -formen.png         die 95 neuen Zeichen gross, Flüstern Klar Laut Schreien,
#                       je Zeile darunter Noto Sans (blau) als Referenz
#   -1280.png, -375.png Sätze in allen sieben Schnitten, aufrecht und kursiv
# Aufruf: python3 tools/goetheanum-fontfix/proof_latein_v2a.py
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import entwurf_latein_v2a as E

REPO = E.REPO
OUT = os.path.join(REPO, "docs/befunde/latein-v2a-probe")
NB = " "
NEU_K = "ảấầẩẫậắằẳẵặẻếềểễệỉỏốồổỗộơớờởỡợủưứừửữựỵỷǖǘǚǜɔɖɣʋ"
NEU_G = "ẢẤẦẨẪẬẮẰẲẴẶẺẾỀỂỄỆỈỎỐỒỔỖỘƠỚỜỞỠỢỦƯỨỪỬỮỰỴỶǕǗǙǛƆƉƑƔƲ"
SAETZE = [
    ("vi", "Trăm năm trong cõi người ta, chữ tài chữ mệnh khéo là ghét nhau."),
    ("vi", f"Goetheanum ở Dornach, Thụy{NB}Sĩ: Hội nghị Nông nghiệp năm{NB}2026 bắt đầu lúc 9{NB}giờ."),
    ("vi", f"VIỆT NAM · HỒ{NB}CHÍ{NB}MINH · ĐÀ{NB}NẴNG · HUẾ · CẦN{NB}THƠ · NGƯỜI · CỬA"),
    ("zh-Latn", "Gēdé guǎn wèiyú Ruìshì Duōnàhè; lǜsè nóngyè dàhuì, nǚ, Lǚ, lǘ, lǚ, lǖ."),
    ("ee", f"Ɔdɔ, ɖeka, ɣe, ʋu: Agbledede ƒe takpekpe le Goetheanum, 2026."),
    ("ee", f"ƆDƆ · ƉEKA · ƔE · ƲU · ƑE · Ɣeɖuƒe"),
]


def gruppen(abc, n=11):
    return "<wbr>".join(abc[i:i + n] for i in range(0, len(abc), n))


def schriften(tmp):
    css, namen = [], {}
    for name, w in E.SCHNITTE:
        for pfad, kursiv in ((E.VAR, False), (E.KUR, True)):
            aus, n = E.probeschrift(pfad, w, kursiv, tmp)
            fam = "V2a%s%d" % ("K" if kursiv else "", w)
            css.append(f'@font-face{{font-family:{fam};src:url("file://{aus}")}}')
            namen[(w, kursiv)] = fam
            print("%-9s %-8s %2d neu" % (name, "kursiv" if kursiv else "aufrecht", n))
    noto = os.path.join(HERE, "sources/noto")
    for stil in ("normal", "italic"):
        for teil in ("latin", "latin-ext", "vietnamese"):
            css.append(f'@font-face{{font-family:Noto;font-style:{stil};font-weight:100 900;size-adjust:93%;'
                       f'src:url("file://{noto}/noto-sans-{teil}-wght-{stil}.woff2")}}')
    return "\n".join(css), namen


STIL = """
body{margin:0;padding:24px 16px;background:#fff;color:#23272b;font-kerning:normal}  /* ds-ok Probeblatt */
section{border-top:1px solid #c8cbcf;padding:8px 0 14px}  /* ds-ok */
.k{margin:0 0 4px;font:580 16px V2a580;color:#5b6168}  /* ds-ok */
p{margin:0}
.t{font-size:26px;line-height:1.66;text-wrap:pretty}
.g{font-size:64px;line-height:1.5;letter-spacing:.02em;word-break:break-all}
.n{color:#2f6f9f}  /* ds-ok Noto-Referenz blau */
"""


def seite(css, namen, gross):
    teile = []
    if gross:
        for name, w in E.SCHNITTE:
            if name not in ("Flüstern", "Klar", "Laut", "Schreien"):
                continue
            for kursiv in (False, True):
                fam = namen[(w, kursiv)]
                noto = f'font-family:Noto;font-weight:{w};font-style:{"italic" if kursiv else "normal"}'
                teile.append(f'<section><p class="k">{name} {w}{" Kursiv" if kursiv else ""}</p>'
                             f'<p class="g" style="font-family:{fam}">{gruppen(NEU_K)}</p>'
                             f'<p class="g n" style="{noto}">{gruppen(NEU_K)}</p>'
                             f'<p class="g" style="font-family:{fam}">{gruppen(NEU_G)}</p>'
                             f'<p class="g n" style="{noto}">{gruppen(NEU_G)}</p></section>')
    else:
        for name, w in E.SCHNITTE:
            for kursiv in (False, True):
                fam = namen[(w, kursiv)]
                saetze = "".join(f'<p class="t" lang="{l}">{t}</p>' for l, t in SAETZE)
                teile.append(f'<section style="font-family:{fam}"><p class="k">{name} {w}{" Kursiv" if kursiv else ""}</p>{saetze}</section>')
    return f'<!doctype html><html lang="de"><meta charset="utf-8"><style>{css}{STIL}</style><body>{"".join(teile)}</body></html>'


def main():
    with tempfile.TemporaryDirectory() as tmp:
        css, namen = schriften(tmp)
        laeufe = []
        for art, breiten in (("formen", [1280]), ("satz", [1280, 375])):
            pfad = os.path.join(tmp, art + ".html")
            open(pfad, "w").write(seite(css, namen, art == "formen"))
            for b in breiten:
                ziel = OUT + ("-formen" if art == "formen" else "-%d" % b) + ".png"
                laeufe.append((pfad, b, ziel))
        js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
        for pfad, w, ziel in laeufe:
            js += (f"{{const p=await b.newPage({{viewport:{{width:{w},height:800}},deviceScaleFactor:1}});"
                   f"await p.goto('file://{pfad}');await p.evaluate(()=>document.fonts.ready);"
                   f"await p.screenshot({{path:'{ziel}',fullPage:true}});}}")
        js += "await b.close();})();"
        subprocess.run(["node", "-e", js], check=True)
        for _, _, ziel in laeufe:
            print(os.path.relpath(ziel, REPO))


if __name__ == "__main__":
    main()
