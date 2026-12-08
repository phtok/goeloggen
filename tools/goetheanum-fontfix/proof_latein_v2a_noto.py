#!/usr/bin/env python3
# Vergleich V2a gegen Noto Sans (8. 12. 2026): jedes neue Zeichen als Paar,
# oben Hausschrift-Entwurf, unten Noto Sans, gleiche x-Höhe.
# Abschnitte: Klar aufrecht, Klar kursiv, Laut aufrecht (Noto 440 / 680).
# Befund: docs/befunde/latein-v2a-2026-12-08.md
#   python3 proof_latein_v2a_noto.py ORDNER   # ORDNER: @fontsource-variable/noto-sans/files
# Ausgabe: docs/befunde/latein-v2a-noto-1280.png und -375.png
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import entwurf_latein_v2a as E
from proof_latein_v2a import NEU_K, NEU_G

OUT = os.path.join(E.REPO, "docs/befunde/latein-v2a-noto")
ABSCHNITTE = [("Klar 440", 440, False), ("Klar 440 Kursiv", 440, True), ("Laut 680", 680, False)]


def main():
    noto = sys.argv[1]
    with tempfile.TemporaryDirectory() as tmp:
        css = []
        for _, w, k in ABSCHNITTE:
            aus, _ = E.probeschrift(E.KUR if k else E.VAR, w, k, tmp)
            css.append(f'@font-face{{font-family:H{w}{"k" if k else ""};src:url("file://{aus}")}}')
        for stil in ("normal", "italic"):
            for teil in ("latin-ext", "vietnamese"):
                css.append(f'@font-face{{font-family:Noto;font-style:{stil};font-weight:100 900;size-adjust:93%;'
                           f'src:url("file://{noto}/noto-sans-{teil}-wght-{stil}.woff2")}}')
        teile = []
        for titel, w, k in ABSCHNITTE:
            fam = f'H{w}{"k" if k else ""}'
            stil = "italic" if k else "normal"
            karten = "".join(
                f'<div class="z"><span style="font-family:{fam}">{c}</span>'
                f'<span style="font-family:Noto;font-weight:{w};font-style:{stil}">{c}</span></div>'
                for c in NEU_K + NEU_G)
            teile.append(f'<section><h2>{titel}</h2><div class="r">{karten}</div></section>')
        html = f"""<!doctype html><html lang="vi"><meta charset="utf-8"><style>{"".join(css)}
body{{margin:0;padding:24px 16px;background:#fff;color:#23272b;font-family:H440}}  /* ds-ok Probeblatt */
h2{{margin:0 0 8px;font:580 18px H440;text-wrap:balance}}
p{{margin:0 0 16px;font:440 16px H440;color:#5b6168}}  /* ds-ok */
section{{border-top:1px solid #c8cbcf;padding:12px 0 20px}}  /* ds-ok */
.r{{display:grid;grid-template-columns:repeat(auto-fill,minmax(64px,1fr));gap:6px}}
.z{{display:flex;flex-direction:column;align-items:center;background:#f3f4f5;padding:6px 0 2px}}  /* ds-ok */
.z span{{font-size:48px;line-height:1.45}}
.z span+span{{color:#2f6f9f}}  /* ds-ok Noto blau */
</style><body><p>Je Feld oben Goetheanum (Entwurf V2a), unten blau Noto Sans.</p>{"".join(teile)}</body></html>"""
        seite = os.path.join(tmp, "v.html"); open(seite, "w").write(html)
        js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
        for b in (1280, 375):
            js += (f"{{const p=await b.newPage({{viewport:{{width:{b},height:800}},deviceScaleFactor:1}});"
                   f"await p.goto('file://{seite}');await p.evaluate(()=>document.fonts.ready);"
                   f"await p.screenshot({{path:'{OUT}-{b}.png',fullPage:true}});}}")
        js += "await b.close();})();"
        subprocess.run(["node", "-e", js], check=True)
        print(OUT + "-1280.png", OUT + "-375.png")


if __name__ == "__main__":
    main()
