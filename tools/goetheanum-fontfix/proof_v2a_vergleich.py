#!/usr/bin/env python3
# Vergleichsblatt V2a: Varianten zeilenweise, Noto Sans (blau) in derselben Zeile, gemeinsame Grundlinie.
#   python3 proof_v2a_vergleich.py SPEC.json   (text, rows [[label, {"440": otf, "680": otf}]], noto, out, size)
# Vergleich mit gemeinsamer Grundlinie: je Zeile eine Variante, daneben Noto (gleiche Zeile = gleiche Grundlinie)
import sys, json, subprocess
spec = json.load(open(sys.argv[1]))
noto = spec["noto"]; size = spec.get("size", 110)
css = [f'@font-face{{font-family:N;font-weight:100 900;size-adjust:93%;src:url("file://{noto}/noto-sans-{t}-wght-normal.woff2")}}' for t in ("latin", "latin-ext", "vietnamese")]
rows = ""
for i, (lab, fonts) in enumerate(spec["rows"]):
    cells = ""
    for w in ("440", "680"):
        css.append(f'@font-face{{font-family:r{i}w{w};src:url("file://{fonts[w]}")}}')
        cells += f'<td style="font-family:r{i}w{w}">{spec["text"]}</td><td class="n" style="font-family:N;font-weight:{w}">{spec["text"]}</td>'
    rows += f"<tr><th>{lab}</th>{cells}</tr>"
html = f'''<!doctype html><meta charset="utf-8"><style>{"".join(css)}
body{{margin:0;padding:16px;background:#fff;color:#23272b}} table{{border-collapse:collapse}}
th{{font:600 15px sans-serif;text-align:left;padding:4px 10px;color:#5b6168;max-width:9em;vertical-align:middle}}
td{{font-size:{size}px;line-height:1.5;padding:0 14px;border-bottom:1px solid #ddd;white-space:nowrap;vertical-align:baseline}}
td.n{{color:#2f6f9f;border-right:2px solid #ddd}}</style>
<table><tr><th></th><th>Klar</th><th>Noto 440</th><th>Laut</th><th>Noto 680</th></tr>{rows}</table>'''
open(spec["out"] + ".html", "w").write(html)
js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1600,height:500}}}});await p.goto('file://{spec['out']}.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:'{spec['out']}.png',fullPage:true}});await b.close();}})();"
subprocess.run(["node", "-e", js], check=True)
