#!/usr/bin/env python3
# Schreibt die Liste «Weitere Schriftsysteme» in schriften-installieren.html
# aus zips.json (zwischen den Marken ZIPS-ANFANG / ZIPS-ENDE).
#   python3 tools/schrift-zips/seite.py            schreiben
#   python3 tools/schrift-zips/seite.py --pruefen  nur vergleichen (Workflow)
import json, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
SEITE = os.path.join(HIER, "..", "..", "schriften-installieren.html")
BASIS = "https://github.com/phtok/goeloggen/releases/download/schrift-zips/"
A, E = "<!-- ZIPS-ANFANG -->", "<!-- ZIPS-ENDE -->"

conf = json.load(open(os.path.join(HIER, "zips.json"), encoding="utf-8"))
zeilen = []
for z in conf["systeme"]:
    n = len(z["dateien"]) if z["quelle"] == "haus" else len(z["schnitte"])
    zeilen.append(
        '      <li id="%s"><span class="sys">%s</span>'
        '<span class="meta">%s, %d&nbsp;Schriften</span>'
        '<a href="%s%s" download>Laden</a></li>' % (z["id"], z["name"], z["schrift"], n, BASIS, z["zip"]))
neu = "%s\n%s\n      %s" % (A, "\n".join(zeilen), E)

s = open(SEITE, encoding="utf-8").read()
a, e = s.index(A), s.index(E) + len(E)
alt = s[a:e]
if "--pruefen" in sys.argv:
    if alt != neu:
        sys.exit("schriften-installieren.html passt nicht zu zips.json: python3 tools/schrift-zips/seite.py")
    print("Liste stimmt")
else:
    open(SEITE, "w", encoding="utf-8").write(s[:a] + neu + s[e:])
    print("Liste geschrieben:", len(zeilen), "Systeme")
