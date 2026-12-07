#!/usr/bin/env python3
# Probe K4 (7. 12. 2026): Kyrillisch in der Hauskursive, sieben Schnitte.
# Plan: docs/befunde/schriftsysteme-3.0-2026-11-26.md, Etappe K4.
# Befund: docs/befunde/kyrillisch-k4-2026-12-07.md
#
# Dieselbe Seite wie die Probe K3 (proof_kyrillisch_k3.py), gesetzt aus der
# ausgelieferten Goetheanum Kursiv Variabel (eine Kursiv-Variable als Webfont
# gibt es nicht; Chromium liest das CFF2-OTF direkt).
#
# Ausgabe: docs/befunde/kyrillisch-k4-probe-1280.png und -375.png.
# Aufruf:  python3 tools/goetheanum-fontfix/proof_kyrillisch_k4.py [--messen]
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import proof_kyrillisch_k3 as P

P.HAUS = P.WEB = os.path.join(P.REPO, "assets/fonts/goetheanum/Variable/Goetheanum-Kursiv-Variabel-v2.9.otf")
P.OUT = os.path.join(P.REPO, "docs/befunde/kyrillisch-k4-probe")

if __name__ == "__main__":
    if "--messen" in sys.argv: P.messen()
    else: P.bilder()
