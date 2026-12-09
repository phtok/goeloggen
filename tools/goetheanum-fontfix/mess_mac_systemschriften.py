#!/usr/bin/env python3
"""Stammbreite der Mac-Systemschriften, gemessen wie § Gewichte in
docs/befunde/schriftsysteme-weitere-2026-12-07.md: Schnittlinie quer durch
das Referenzzeichen, Nonzero-Füllung, auf 1000 Einheiten/em umgerechnet.

Läuft am Mac (die Dateien liegen nur dort). Braucht nur fontTools:
  python3 -m venv .venv && .venv/bin/pip install fonttools
  .venv/bin/python mess_mac_systemschriften.py            # Tabelle
  .venv/bin/python mess_mac_systemschriften.py --selbsttest DATEI.otf   # Haus-l, Klar = 81

Ausgabe: je Schriftsystem jede gefundene Schrift und jeder Schnitt mit Stamm,
dazu der nächste Schnitt zu Klar 81, Deutlich 107, Laut 126 (Haus-l bei y 250).
"""
import sys, os, glob
from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.recordingPen import DecomposingRecordingPen

HAUS = {"Klar": 81, "Deutlich": 107, "Laut": 126}
# System: (Zeichen, Schnitthöhe als Anteil der Glyphenhöhe, welches Intervall, Familien-Filter)
SYSTEME = {
    "Chinesisch":  ("十", 0.20, "mitte", ("PingFang SC", "PingFang TC")),
    "Japanisch":   ("十", 0.20, "mitte", ("Hiragino Sans",)),
    "Koreanisch":  ("이", 0.50, "rechts", ("Apple SD Gothic Neo",)),
    "Hebräisch":   ("ו", 0.50, "links", None),   # None: jede Schrift mit dem Zeichen
    "Georgisch":   ("ი", 0.50, "links", None),
}
ORTE = ["/System/Library/Fonts", "/Library/Fonts", os.path.expanduser("~/Library/Fonts"),
        "/System/Library/AssetsV2"]

def flach(cmds, n=24):
    """Kontur als Polygone (Kurven abgetastet)."""
    polys, cur, p0 = [], [], None
    for op, args in cmds:
        if op == "moveTo":
            if cur: polys.append(cur)
            cur = [args[0]]; p0 = args[0]
        elif op == "lineTo":
            cur.append(args[0])
        elif op in ("qCurveTo", "curveTo"):
            a = cur[-1]
            if op == "curveTo":
                b, c, d = args
                for i in range(1, n + 1):
                    t = i / n; u = 1 - t
                    cur.append((u**3*a[0]+3*u*u*t*b[0]+3*u*t*t*c[0]+t**3*d[0],
                                u**3*a[1]+3*u*u*t*b[1]+3*u*t*t*c[1]+t**3*d[1]))
            else:  # TrueType: implizite Mittelpunkte
                pts = list(args)
                if pts[-1] is None: pts = pts[:-1]
                ctrl, end = pts[:-1], pts[-1]
                segs, s = [], a
                for i, q in enumerate(ctrl):
                    e = end if i == len(ctrl) - 1 else ((q[0]+ctrl[i+1][0])/2, (q[1]+ctrl[i+1][1])/2)
                    segs.append((s, q, e)); s = e
                for s, q, e in segs:
                    for i in range(1, n + 1):
                        t = i / n; u = 1 - t
                        cur.append((u*u*s[0]+2*u*t*q[0]+t*t*e[0], u*u*s[1]+2*u*t*q[1]+t*t*e[1]))
        elif op in ("closePath", "endPath"):
            if cur: polys.append(cur); cur = []
    if cur: polys.append(cur)
    return polys

def intervalle(polys, y):
    """Nonzero-Intervalle entlang der Waagrechten y."""
    xs = []
    for p in polys:
        for i in range(len(p)):
            (x1, y1), (x2, y2) = p[i], p[(i + 1) % len(p)]
            if y1 == y2: continue
            if (y1 <= y < y2) or (y2 <= y < y1):
                x = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                xs.append((x, 1 if y2 > y1 else -1))
    xs.sort()
    out, w, start = [], 0, None
    for x, d in xs:
        alt = w; w += d
        if alt == 0 and w != 0: start = x
        elif alt != 0 and w == 0: out.append((start, x))
    return out

def stamm(font, ch, anteil, wahl, y_fest=None):
    cmap = font.getBestCmap() or {}
    gn = cmap.get(ord(ch))
    if not gn: return None
    gs = font.getGlyphSet()
    pen = DecomposingRecordingPen(gs); gs[gn].draw(pen)
    polys = flach(pen.value)
    if not polys: return None
    ys = [pt[1] for p in polys for pt in p]; xs = [pt[0] for p in polys for pt in p]
    y = y_fest if y_fest is not None else min(ys) + anteil * (max(ys) - min(ys))
    iv = intervalle(polys, y + 0.5)
    if not iv: return None
    if wahl == "links": a, b = iv[0]
    elif wahl == "rechts": a, b = iv[-1]
    else:
        mx = (min(xs) + max(xs)) / 2
        a, b = min(iv, key=lambda ab: abs((ab[0] + ab[1]) / 2 - mx))
    return (b - a) * 1000 / font["head"].unitsPerEm

def namen(font):
    n = font["name"]
    fam = n.getDebugName(16) or n.getDebugName(1) or "?"
    sty = n.getDebugName(17) or n.getDebugName(2) or "?"
    return fam, sty

def gesichter(pfad):
    try:
        if pfad.lower().endswith((".ttc", ".otc")):
            return list(TTCollection(pfad, lazy=True).fonts)
        return [TTFont(pfad, lazy=True)]
    except Exception:
        return []

def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--selbsttest":
        f = TTFont(sys.argv[2])
        print(f"Haus-l bei y 250: {stamm(f, 'l', 0, 'links', y_fest=250):.1f}  (Klar erwartet 81)")
        return
    dateien = sorted({p for o in ORTE for p in glob.glob(o + "/**/*", recursive=True)
                      if p.lower().endswith((".ttf", ".otf", ".ttc", ".otc"))})
    funde = {s: [] for s in SYSTEME}
    for p in dateien:
        for f in gesichter(p):
            try:
                fam, sty = namen(f)
                for s, (ch, anteil, wahl, filt) in SYSTEME.items():
                    if filt and not any(fam.startswith(x) for x in filt): continue
                    w = stamm(f, ch, anteil, wahl)
                    if w: funde[s].append((fam, sty, w, p))
            except Exception as e:
                print(f"  übersprungen {p}: {e}", file=sys.stderr)
    for s, rows in funde.items():
        ch = SYSTEME[s][0]
        print(f"\n## {s} ({ch})")
        if not rows: print("  nichts gefunden"); continue
        seen = set()
        for fam, sty, w, p in sorted(rows, key=lambda r: (r[0], r[2])):
            if (fam, sty) in seen: continue
            seen.add((fam, sty))
            print(f"  {fam:32} {sty:16} {w:6.1f}   {p}")
        famlist = sorted({r[0] for r in rows})
        for fam in famlist:
            fr = [r for r in rows if r[0] == fam]
            if len(fr) < 2: continue
            wahl = ", ".join(f"{h} → {min(fr, key=lambda r: abs(r[2]-v))[1]}" for h, v in HAUS.items())
            print(f"  nächster Schnitt {fam}: {wahl}")

if __name__ == "__main__":
    main()
