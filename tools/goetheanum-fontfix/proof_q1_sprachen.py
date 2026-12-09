#!/usr/bin/env python3
# Sprachenprobe Q1 (7. 12. 2026): DE EN FR RU UK AR in den ausgelieferten
# Webfonts 3.0. Plan: docs/befunde/schriftsysteme-3.0-2026-11-26.md, Etappe Q1.
# Befund: docs/befunde/qualitaet-q1-2026-12-07.md
#
# Setzt im Browser (Chromium, mit Kerning) je Sprache einen Satz in Leise,
# Klar, Laut und der Kursive, Arabisch aus Goetheanum Arabisch variabel. Die
# letzte Zeile zeigt die Lücken, die der Inhaber entscheidet (ʼ U+02BC, № U+2116):
# fehlt ein Zeichen, setzt Chromium es in der Ersatzschrift (DejaVu Sans).
#
# V2c (9. 12. 2026): dazu Vietnamesisch, Pinyin, Hawaiisch (ʻokina), Ewe/Fon.
# Ausgabe: docs/befunde/latein-v2c-sprachen-1280.png und -375.png
# (Q1-Stand: qualitaet-q1-sprachen-*.png bleibt unverändert liegen).
# Aufruf:  python3 tools/goetheanum-fontfix/proof_q1_sprachen.py
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
W = os.path.join(REPO, "assets/fonts/goetheanum/Webfonts/woff2")
VAR = os.path.join(W, "Goetheanum-Variabel-v3.0.woff2")
KURSIV = os.path.join(REPO, "assets/fonts/goetheanum/Variable/Goetheanum-Kursiv-Variabel-v3.0.otf")
ARAB = os.path.join(W, "GoetheanumArabisch-Variabel.woff2")
OUT = os.path.join(REPO, "docs/befunde/latein-v2c-sprachen")
NB, NN = " ", " "

PROBEN = [
    ("de", "Größere Schiffe überqueren die Brücke. GROẞE Maße, «Mäßigung» und ‹Öl›, 1919 – 2026."),
    ("en", f"The quick brown fox jumps over the lazy dog: “naïve” café, £{NB}3.50, 1st{NB}of{NB}May."),
    ("fr", f"«{NN}Œuvres complètes{NN}»{NN}: l’été où Ève reçut à{NB}Noël un cœur{NN}; ÇA, Ÿ, æ{NN}!"),
    ("ru", f"Съешь же ещё этих мягких французских булок, да{NB}выпей чаю. «Ёлка» —{NB}25{NB}₽."),
    ("vi", f"Tiếng Việt có sáu thanh: ma, mà, má, mả, mã, mạ. Người ở đâu? Ở Hà{NB}Nội, ngày đẹp trời. ẤẦẨẪẬ ƠỜỞỠỢ ƯỪỬỮỰ."),
    ("zh-Latn", f"Zhōngguó rén ài hē chá. Lǜsè de shù, nǚ’ér, lǘ, lüè. ǕǗǙǛ, Lǚ{NB}Nǚ."),
    ("haw", f"Hawaiʻi, ʻōlelo, ʻohana, Oʻahu, ʻĀina, Kāne{NB}Wahine."),
    ("ee", f"Ɖevi aɖe ɖe ŋku ɖe ɔ̃. Ɣe ɖe ʋu ƒe nu. Ɔdɔ ɛ̃, ɣɛ. ƑƔƲƆƉƐ{NB}2026."),
    ("uk", f"Чуєш їх, доцю, га? Кумедна ж{NB}ти, прощайся без ґольфів! Ґанок, Їжак, Єва —{NB}40{NB}₴."),
]
AR = "نص حكيم له سر قاطع وذو شأن عظيم مكتوب على ثوب أخضر ومغلف بجلد أزرق ١٢٣ 2026"
SCHNITTE = [("Leise", 265, "Probe"), ("Klar", 440, "Probe"), ("Laut", 680, "Probe"),
            ("Kursiv Klar", 440, "ProbeKursiv")]
LUECKEN = f"uk: пʼять, мʼята, обʼєкт{NB}· ru/uk: №{NB}5, №{NB}12"


def seite():
    teile = []
    for name, w, fam in SCHNITTE:
        zeilen = "".join(f'<p class="t" lang="{l}"><span class="l">{l}</span>{t}</p>' for l, t in PROBEN)
        teile.append(f'<section style="font-family:{fam};font-weight:{w}">'
                     f'<p class="k">{name}</p>{zeilen}</section>')
    for name, w in (("Arabisch Klar", 440), ("Arabisch Laut", 680)):
        teile.append(f'<section style="font-weight:{w}"><p class="k">{name}</p>'
                     f'<p class="t ar" lang="ar" dir="rtl">{AR}</p></section>')
    teile.append(f'<section><p class="k">Lücken (Entscheid Inhaber)</p>'
                 f'<p class="t" lang="uk">{LUECKEN}</p></section>')
    return f"""<!doctype html><html lang="de"><meta charset="utf-8">
<style>
@font-face {{ font-family: Probe; src: url("file://{VAR}"); font-weight: 190 725; }}
@font-face {{ font-family: ProbeKursiv; src: url("file://{KURSIV}"); font-weight: 190 725; }}
@font-face {{ font-family: ProbeArab; src: url("file://{ARAB}"); font-weight: 190 725; }}
@font-face {{ font-family: Ersatz; src: local("DejaVu Sans"); }}
body {{ margin: 0; padding: 24px 16px; background: #fff; color: #23272b;  /* ds-ok Probeblatt */
  font-family: Probe, Ersatz; font-kerning: normal; }}
section {{ border-top: 1px solid #c8cbcf; padding: 8px 0 16px; }}  /* ds-ok */
p {{ margin: 0; }}
.k {{ font: 440 16px Probe; color: #5b6168; }}  /* ds-ok */
.l {{ display: inline-block; width: 2.2em; font: 440 16px Probe; color: #5b6168; }}  /* ds-ok */
.t {{ font-size: 24px; line-height: 1.5; text-wrap: pretty; }}
.ar {{ font-family: ProbeArab; font-size: 30px; line-height: 1.7; }}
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
    bilder()
