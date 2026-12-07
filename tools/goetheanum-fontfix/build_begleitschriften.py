#!/usr/bin/env python3
"""Begleitschriften für den Installer bauen (reproduzierbar, idempotent).

Erzeugt assets/fonts/goetheanum/Begleitschriften/:

- Source Sans 3, statisch, **unverändert** aus dem Adobe-Release 3.052R
  (Regular, It, Bold, BoldIt, Semibold, SemiboldIt). Entscheid Inhaber
  (31. 10. 2026): nicht umbenennen. Semibold ist bei Adobe schon eine eigene
  Office-Familie («Source Sans 3 Semibold», nameID 1), Regular/It/Bold/BoldIt
  bilden die Familie «Source Sans 3».
- Goetheanum Arabisch: eigener Bau in build_arabisch.py (variabel auf der
  Hausachse und fünf Office-Schnitte), hier nur aufgerufen.

Die Begleitschrift Goetheanum Kyrillisch (Titillium Web [RUS], umbenannt)
entfällt seit Fassung 2.97: Kyrillisch steckt in der Hausschrift
(build_kyrillisch_k3.py), die Installer räumen die alte Begleitschrift ab.

Ausführen (aus der Repo-Wurzel oder hier):
    pip install fonttools
    python3 tools/goetheanum-fontfix/build_begleitschriften.py
Das Adobe-ZIP wird geladen und per SHA-256 geprüft; mit --adobe-zip <Datei>
eine lokale Kopie nehmen.
"""
import argparse
import hashlib
import io
import os
import shutil
import sys
import urllib.request
import zipfile

from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_arabisch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
FONTS = os.path.join(REPO, "assets/fonts/goetheanum")
FALLBACK = os.path.join(FONTS, "Fallback")
ZIEL = os.path.join(FONTS, "Begleitschriften")

ADOBE_TAG = "3.052R"
ADOBE_URL = ("https://github.com/adobe-fonts/source-sans/releases/download/"
             "%s/TTF-source-sans-%s.zip" % (ADOBE_TAG, ADOBE_TAG))
ADOBE_SHA256 = "1b0dd1ec44b39f1dd98bbd153a1a3815f083639874ddee02c842bd601bad3d21"
ADOBE_LIZENZ_URL = ("https://raw.githubusercontent.com/adobe-fonts/source-sans/"
                    "%s/LICENSE.md" % ADOBE_TAG)
SOURCE_SANS = ["Regular", "It", "Bold", "BoldIt", "Semibold", "SemiboldIt"]


# Familie, Quelle, Herkunftstext
ABLEITUNGEN = {
    "Arabisch": {
        "quelle": "Cairo",
        "herkunft": build_arabisch.HERKUNFT,
    },
}


def lade(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def hole_source_sans(adobe_zip):
    daten = open(adobe_zip, "rb").read() if adobe_zip else lade(ADOBE_URL)
    if hashlib.sha256(daten).hexdigest() != ADOBE_SHA256:
        sys.exit("SHA-256 des Adobe-ZIP stimmt nicht – nichts geschrieben.")
    with zipfile.ZipFile(io.BytesIO(daten)) as z:
        for s in SOURCE_SANS:
            arc = "TTF/SourceSans3-%s.ttf" % s
            ziel = os.path.join(ZIEL, os.path.basename(arc))
            with open(ziel, "wb") as fh:
                fh.write(z.read(arc))
            print("kopiert:", os.path.relpath(ziel, REPO))
    lizenz = lade(ADOBE_LIZENZ_URL)
    with open(os.path.join(ZIEL, "LICENSE-SourceSans3.md"), "wb") as fh:
        fh.write(lizenz)


def schreibe_ofl():
    """OFL-Datei für Arabisch: Copyright der Quelle + Volltext."""
    ofl = open(os.path.join(FONTS, "OFL.txt"), encoding="utf-8").read()
    volltext = ofl[ofl.index("SIL OPEN FONT LICENSE Version 1.1"):]
    kopf = []
    for familie, datei in (("Arabisch", "Cairo-Variable.ttf"),):
        f = TTFont(os.path.join(FALLBACK, datei))
        kopf.append("Goetheanum %s – Original Version: %s\n%s\n\n%s\n"
                    % (familie, ABLEITUNGEN[familie]["quelle"],
                       f["name"].getDebugName(0),
                       ABLEITUNGEN[familie]["herkunft"]))
    text = ("Goetheanum Arabisch ist eine umbenannte Fassung (Modified Version)\n"
            "unter der SIL Open Font License 1.1. Das Original trägt keinen "
            "Reserved Font Name.\n\n"
            + "\n".join(kopf) + "\n" + "=" * 75 + "\n\n" + volltext)
    with open(os.path.join(ZIEL, "OFL-Arabisch.txt"), "w",
              encoding="utf-8") as fh:
        fh.write(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adobe-zip", help="lokale TTF-source-sans-%s.zip" % ADOBE_TAG)
    args = ap.parse_args()
    os.makedirs(ZIEL, exist_ok=True)
    hole_source_sans(args.adobe_zip)
    build_arabisch.main()
    schreibe_ofl()


if __name__ == "__main__":
    main()
