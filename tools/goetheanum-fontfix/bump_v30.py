#!/usr/bin/env python3
# Etappe V1 des Fahrplans 3.0 (Docs: docs/befunde/schriftsysteme-3.0-2026-11-26.md):
# Versionssprung auf 3.0. Setzt in allen ausgelieferten OTFs (Fonts, Variable)
# nameID 3 + 5 und head.fontRevision auf 3.0, benennt -v2.9 -> -v3.0 um und zieht
# die Webfonts (woff/woff2) neu aus den OTFs. Glyphen bleiben unberührt.
# Danach: webfont_adressen.py (alte Adressen v2.7/v2.8/v2.9 bedienen weiter,
# mit der neuen Fassung), build_office_ttf.py, build_beipackzettel.py, pack_release_zip.py.
# Idempotent: liegen schon v3.0-Dateien vor, ist der Lauf ein No-op.
import os, glob, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
from fontTools.ttLib import TTFont
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "assets/fonts/goetheanum"))
NEU = "3.0"
WF = {"woff": os.path.join(ROOT, "Webfonts/woff"), "woff2": os.path.join(ROOT, "Webfonts/woff2")}


def bump(path):
    ft = TTFont(path)
    for rec in ft["name"].names:
        s = rec.toUnicode()
        if rec.nameID == 3:
            rec.string = re.sub(r"^\d+(\.\d+)*;", NEU + ";", s)
        elif rec.nameID == 5:
            rec.string = "Version " + NEU
    ft["head"].fontRevision = float(NEU)
    out = path.replace("-v2.9", "-v3.0")
    ft.save(out)
    if out != path:
        os.remove(path)
    return out


def main():
    alt = sorted(glob.glob(os.path.join(ROOT, "Fonts", "*-v2.9*.otf")) +
                 glob.glob(os.path.join(ROOT, "Variable", "*-v2.9*.otf")))
    # v2.9-OTFs neben v3.0-Dateien sind die Kopien der alten Adressen
    # (webfont_adressen.py), kein Bau-Eingang: dann ist der Sprung getan.
    if not alt or glob.glob(os.path.join(ROOT, "Variable", "*-v3.0.otf")):
        print("schon auf 3.0 – nichts zu tun"); return
    neu = [bump(p) for p in alt]
    for flv, d in WF.items():
        for f in glob.glob(os.path.join(d, "*-v2.9*")):
            os.remove(f)
        for p in neu:
            base = os.path.splitext(os.path.basename(p))[0]
            if "Kursiv-Variabel" in base:      # hatte bisher keinen Webfont
                continue
            f = TTFont(p); f.flavor = flv
            f.save(os.path.join(d, "%s.%s" % (base, flv)))
    print("%d OTFs auf %s, Webfonts neu." % (len(neu), NEU))


if __name__ == "__main__":
    main()
