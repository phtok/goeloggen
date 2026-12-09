#!/usr/bin/env python3
"""Latein V2a: Haken, Horn, Vietnamesisch, Pinyin, Westafrika — Entwurf zur Abnahme.

Plan: docs/befunde/latein-erweiterung-2026-12-08.md § Plan V2, Etappe V2a.
Befund: docs/befunde/latein-v2a-2026-12-08.md

Kein Einbau. Aus der ausgelieferten Goetheanum Variabel und Kursiv Variabel
(3.0) entsteht je Schnitt eine Probeschrift (statisch, CFF) mit den 95
fehlenden Zeichen; die ausgelieferten Dateien bleiben unberührt.

Die Formen sind parametrisch: jede neue Zeichnung wird aus den Massen des
Schnitts gebaut, an dem sie steht (Stamm, Akzentstrich, x-Höhe, Versalhöhe,
Lage der Hausakzente). Dieselbe Rechnung an den sechs Master-Orten liefert in
V2b die Master; die Punktstruktur hängt nicht vom Gewicht ab, ausser beim
Vereinigen der Überlappungen (pathops), das V2b für die Variable weglässt.

 1 Haken oben ◌̉: ein Fragezeichen ohne Punkt, eckig gerundet wie ? und ʔ
   des Hauses, Strich = Akzentstrich (gemessen am Makron). Klein so hoch wie
   der Akut über a; Versal flacher, so hoch wie der Versal-Akut.
 2 Horn ◌̛: kurzer Strich aus der rechten Schulter (o) bzw. dem rechten Stamm
   (u) nach rechts, dann aufwärts über die x-Höhe; Strich wie der Akzent,
   etwas kräftiger (1,2 ×). Versal: Geometrie ×1,15.
 3 Doppelakzente nach vietnamesischer Satzregel: Akut, Gravis, Haken rechts
   neben dem Zirkumflex (Fuss auf halber Zirkumflexhöhe), Tilde darüber;
   über dem Breve alle darüber. Pinyin ǖǘǚǜ: Strich, Akut, Hatschek, Gravis
   über dem Trema. Die Akzente sind die des Hauses (aus á à ã ā ǎ und den
   Versalformen geschnitten), nur der Haken ist neu.
 4 Westafrika: ɔ Ɔ = c C gespiegelt; Ɖ = Đ; ɖ = d mit Haken unten rechts,
   Ƒ = F mit Unterlängenhaken links (beide wie die Unterlänge von ƒ, eckig
   gerundet); ɣ Ɣ = ein Zug, die Arme von v V kreuzen
   in die Schlaufe unter der Grundlinie; ʋ Ʋ = Schale wie
   u U, rechter Arm oben nach innen gebogen.
 5 Kursive: jede Rechnung im aufgerichteten Raum (x − y·tan 12°), danach
   wieder geneigt; die Hausakzente der Kursive bleiben, wie sie sind.

    python3 entwurf_latein_v2a.py [ZIEL]     # ZIEL: Ordner für die Probeschriften
"""
import math
import os
import sys
import unicodedata as ud

from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.fontBuilder import FontBuilder
from fontTools.varLib.instancer import instantiateVariableFont
import pathops
from fontTools.pens.basePen import decomposeQuadraticSegment, BasePen

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
VAR = os.path.join(REPO, "assets/fonts/goetheanum/Variable/Goetheanum-Variabel-v3.0.otf")
KUR = os.path.join(REPO, "assets/fonts/goetheanum/Variable/Goetheanum-Kursiv-Variabel-v3.0.otf")
SCHNITTE = [("Flüstern", 190), ("Leise", 265), ("Ruhig", 350), ("Klar", 440),
            ("Deutlich", 580), ("Laut", 680), ("Schreien", 725)]

VIET = [c for c in range(0x1EA0, 0x1EFA)] + [0x1A0, 0x1A1, 0x1AF, 0x1B0]
PINYIN = list(range(0x1D5, 0x1DD))
AFRIKA = [0x254, 0x256, 0x263, 0x28B, 0x186, 0x189, 0x191, 0x194, 0x1B2]
HOOK, HORN = 0x309, 0x31B
ABOVE = {0x300, 0x301, 0x302, 0x303, 0x304, 0x306, 0x308, 0x30C, 0x309}
KAPPA = 0.62          # Henkellänge der eckigen Rundung des Hauses (?, u, ƒ)


# ── Konturen ────────────────────────────────────────────────────────────────
# Kontur = Liste von Segmenten; ("L", p) oder ("C", p1, p2, p3); Start = cont[0][1]

def konturen(gs, name):
    rp = RecordingPen(); gs[name].draw(rp)
    out, cur = [], None
    for op, pts in rp.value:
        if op == "moveTo":
            cur = [("M", pts[0])]
        elif op == "lineTo":
            cur.append(("L", pts[0]))
        elif op == "curveTo":
            cur.append(("C",) + tuple(pts))
        elif op in ("closePath", "endPath"):
            out.append(cur); cur = None
    return out


def abb(cs, f):
    return [[(s[0],) + tuple(f(p) for p in s[1:]) for s in c] for c in cs]


def schieb(cs, dx, dy):
    return abb(cs, lambda p: (p[0] + dx, p[1] + dy))


def kasten(cs):
    xs = [p[0] for c in cs for s in c for p in s[1:]]
    ys = [p[1] for c in cs for s in c for p in s[1:]]
    if not xs:
        return None
    # Kontrollpunkte genügen hier: die Hauskonturen haben Extrempunkte
    return (min(xs), min(ys), max(xs), max(ys))


def zeichne(cs, pen):
    for c in cs:
        pen.moveTo(c[0][1])
        for s in c[1:]:
            (pen.lineTo if s[0] == "L" else pen.curveTo)(*s[1:])
        pen.closePath()


def bezier(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1])


def polygone(cs, n=24):
    out = []
    for c in cs:
        pts = [c[0][1]]
        for s in c[1:]:
            if s[0] == "L":
                pts.append(s[1])
            else:
                p0 = pts[-1]
                pts += [bezier(p0, s[1], s[2], s[3], i / n) for i in range(1, n + 1)]
        out.append(pts)
    return out


def flaeche(c):
    pts = polygone([c], 8)[0]
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2


def schnitte(cs, y):
    """x-Werte, an denen die Waagrechte y die Kontur schneidet."""
    xs = []
    for pts in polygone(cs):
        for a, b in zip(pts, pts[1:] + pts[:1]):
            if (a[1] <= y < b[1]) or (b[1] <= y < a[1]):          # halboffen: Punkte genau auf y zählen einmal
                xs.append(a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
    return sorted(xs)


def senkrecht(cs, x):
    return schnitte(abb(cs, lambda p: (p[1], p[0])), x)


def abstand(a, b):
    pa = [p for c in polygone(a, 8) for p in c]; pb = [p for c in polygone(b, 8) for p in c]
    return min(math.dist(p, q) for p in pa for q in pb)


def kappen(cs, ymax=None, ymin=None):
    """Konturen waagrecht abschneiden (flache Enden wie die Hausenden)."""
    pp = pathops.Path(); zeichne(cs, pp.getPen())
    r = pathops.Path(); pen = r.getPen()
    y0, y1 = (ymin if ymin is not None else -5000), (ymax if ymax is not None else 5000)
    pen.moveTo((-5000, y0)); pen.lineTo((5000, y0)); pen.lineTo((5000, y1)); pen.lineTo((-5000, y1)); pen.closePath()
    pp = pathops.op(pp, r, pathops.PathOp.INTERSECTION, fix_winding=True)
    return _lesen(pp)


def kuerzen(form, f):
    """Akut/Gravis (ein Viereck) auf f seiner Länge kürzen, Strichstärke bleibt."""
    if len(form) != 1 or len(form[0]) != 4 or any(s[0] not in "ML" for s in form[0]):
        return form
    pts = [s[1] for s in form[0]]
    order = sorted(range(4), key=lambda i: pts[i][0])
    nah, fern = order[:2], order[2:]
    mn = [sum(pts[i][j] for i in nah) / 2 for j in (0, 1)]
    mf = [sum(pts[i][j] for i in fern) / 2 for j in (0, 1)]
    d = ((mf[0] - mn[0]) * (1 - f), (mf[1] - mn[1]) * (1 - f))
    neu = [(p[0] - d[0], p[1] - d[1]) if i in fern else p for i, p in enumerate(pts)]
    c = [("M", neu[0])] + [("L", q) for q in neu[1:]]
    k = kasten([c])
    return schieb([c], -k[0], -k[1])


def spannen(cs, f):
    """Henkel jedes Bogens um f verlängern: rund (1,0) bis eckig wie das Haus (1,4)."""
    if f == 1.0:
        return cs
    neu = []
    for c in cs:
        k = [c[0]]
        for sg in c[1:]:
            if sg[0] == "C":
                p0 = k[-1][-1]; p3 = sg[3]
                k.append(("C", (p0[0] + (sg[1][0] - p0[0]) * f, p0[1] + (sg[1][1] - p0[1]) * f),
                          (p3[0] + (sg[2][0] - p3[0]) * f, p3[1] + (sg[2][1] - p3[1]) * f), p3))
            else:
                k.append(sg)
        neu.append(k)
    return neu


def keil(form, f):
    """Viereck-Akzent zum unteren Ende verjüngen: die zwei unteren Endpunkte rücken
    auf f ihres Abstands zusammen (wie der Akut von Noto)."""
    if len(form) != 1 or len(form[0]) != 4:
        return form
    pts = [s[1] for s in form[0]]
    order = sorted(range(4), key=lambda i: pts[i][0])
    a, b = order[:2], order[2:]
    ya = sum(pts[i][1] for i in a); yb = sum(pts[i][1] for i in b)
    unten = a if ya < yb else b
    m = [sum(pts[i][j] for i in unten) / 2 for j in (0, 1)]
    neu = [((p[0] - m[0]) * f + m[0], (p[1] - m[1]) * f + m[1]) if i in unten else p for i, p in enumerate(pts)]
    return [[("M", neu[0])] + [("L", q) for q in neu[1:]]]


def vereinigen(cs):
    pp = pathops.Path(); pen = pp.getPen()
    zeichne(cs, pen)
    pp.simplify(fix_winding=True, keep_starting_points=False)
    return _lesen(pp)


def _lesen(pp):
    rp = RecordingPen(); pp.draw(rp)
    out, cur = [], None
    for op, pts in rp.value:
        if op == "moveTo":
            cur = [("M", pts[0])]
        elif op == "lineTo":
            cur.append(("L", pts[0]))
        elif op == "curveTo":
            cur.append(("C",) + tuple(pts))
        elif op == "qCurveTo":                     # Kegelschnitt-Näherung von pathops: exakt kubisch
            p0 = cur[-1][-1]
            for q1, q2 in decomposeQuadraticSegment(pts):
                cur.append(("C", (p0[0] + 2 / 3 * (q1[0] - p0[0]), p0[1] + 2 / 3 * (q1[1] - p0[1])),
                            (q2[0] + 2 / 3 * (q1[0] - q2[0]), q2[1] + 2 / 3 * (q1[1] - q2[1])), q2))
                p0 = q2
        elif op in ("closePath", "endPath"):
            out.append(cur)
    # PostScript: aussen gegen den Uhrzeigersinn
    if out and flaeche(max(out, key=lambda c: abs(flaeche(c)))) < 0:
        out = [umkehren(c) for c in out]
    return out


def umkehren(c):
    start = c[0][1]
    pts, segs = [start], []
    for s in c[1:]:
        segs.append(s); pts.append(s[-1])
    out = [("M", pts[-1])]
    for i in range(len(segs) - 1, -1, -1):
        s, ziel = segs[i], pts[i]
        out.append(("L", ziel) if s[0] == "L" else ("C", s[2], s[1], ziel))
    return out


# ── Strich: Mittellinie mit Breite → Kontur (Tiller-Hanson) ────────────────

def _norm(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
    return (-dy / l, dx / l)


def _teile(p0, p1, p2, p3, t=0.5):
    a = [(p0[i] + (p1[i] - p0[i]) * t) for i in range(2)]
    b = [(p1[i] + (p2[i] - p1[i]) * t) for i in range(2)]
    c = [(p2[i] + (p3[i] - p2[i]) * t) for i in range(2)]
    d = [(a[i] + (b[i] - a[i]) * t) for i in range(2)]
    e = [(b[i] + (c[i] - b[i]) * t) for i in range(2)]
    m = [(d[i] + (e[i] - d[i]) * t) for i in range(2)]
    return (p0, tuple(a), tuple(d), tuple(m)), (tuple(m), tuple(e), tuple(c), p3)


def _versetz(seg, d):
    """Kubisches Segment um d nach links versetzen (Kontrollpolygon); d auch (d0, d1)."""
    d0, d1 = d if isinstance(d, tuple) else (d, d)
    dd = [d0 + (d1 - d0) * i / 3 for i in range(4)]
    pts = list(seg)
    # entartete Henkel ersetzen
    if math.dist(pts[0], pts[1]) < 1e-6: pts[1] = bezier(*seg, 0.01)
    if math.dist(pts[3], pts[2]) < 1e-6: pts[2] = bezier(*seg, 0.99)
    lines = []
    for i, (a, b) in enumerate(((pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[3]))):
        n = _norm(a, b); da, db = dd[i], dd[i + 1]
        lines.append(((a[0] + n[0] * da, a[1] + n[1] * da), (b[0] + n[0] * db, b[1] + n[1] * db)))
    def schnitt(l1, l2):
        (x1, y1), (x2, y2) = l1; (x3, y3), (x4, y4) = l2
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-9:
            return l1[1]
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    return (lines[0][0], schnitt(lines[0], lines[1]), schnitt(lines[1], lines[2]), lines[2][1])


def strich(pfad, w, teile=2):
    """pfad: [p0, ("L", p) | ("C", c1, c2, p), ...] → geschlossene Kontur, stumpfe Enden.
    w: Strichstärke, oder Liste je Knoten (verjüngter Strich)."""
    ws = list(w) if isinstance(w, (list, tuple)) else [w] * len(pfad)
    segs, cur = [], pfad[0]
    for i, s in enumerate(pfad[1:]):
        wa, wb = ws[i], ws[i + 1]
        if s[0] == "L":
            segs.append(("L", cur, s[1], wa, wb)); cur = s[1]
        else:
            stueck = [((cur, s[1], s[2], s[3]), 0.0, 1.0)]
            for _ in range(teile - 1):
                stueck = [(h, t0 + (t1 - t0) * j / 2, t0 + (t1 - t0) * (j + 1) / 2)
                          for x, t0, t1 in stueck for j, h in enumerate(_teile(*x))]
            segs += [("C",) + x + (wa + (wb - wa) * t0, wa + (wb - wa) * t1) for x, t0, t1 in stueck]
            cur = s[3]
    def seite(segs):
        out = []
        for s in segs:
            if s[0] == "L":
                n = _norm(s[1], s[2]); da, db = s[3] / 2, s[4] / 2
                out.append(("L", (s[1][0] + n[0] * da, s[1][1] + n[1] * da), (s[2][0] + n[0] * db, s[2][1] + n[1] * db)))
            else:
                out.append(("C",) + _versetz(s[1:5], (s[5] / 2, s[6] / 2)))
        return out
    links = seite(segs)
    rechts = seite([("L", s[2], s[1], s[4], s[3]) if s[0] == "L" else ("C", s[4], s[3], s[2], s[1], s[6], s[5])
                    for s in reversed(segs)])
    kontur = [("M", links[0][1])]
    for s in links + rechts:
        kontur.append(("L", s[1]))            # Anschluss (Ende oder Fuge)
        kontur.append(("L", s[2]) if s[0] == "L" else ("C", s[2], s[3], s[4]))
    # doppelte Punkte entfernen
    sauber = [kontur[0]]
    for s in kontur[1:]:
        if s[0] == "L" and math.dist(s[1], sauber[-1][-1]) < 0.5:
            continue
        sauber.append(s)
    if math.dist(sauber[-1][-1], sauber[0][1]) < 0.5:
        sauber.pop()
    return [sauber if flaeche(sauber) > 0 else umkehren(sauber)]   # aussen gegen den Uhrzeigersinn


def ecke(a, b, c, k=KAPPA):
    """Eckige Rundung von a über die Ecke b nach c (nur Henkel): ("C", h1, h2, c)."""
    return ("C", (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k),
            (c[0] + (b[0] - c[0]) * k, c[1] + (b[1] - c[1]) * k), c)


# ── Noto Sans als Vorlage (OFL, sources/noto/) ──────────────────────────────

NOTO = {False: os.path.join(HERE, "sources/noto/noto-sans-latin-ext-wght-normal.woff2"),
        True: os.path.join(HERE, "sources/noto/noto-sans-latin-ext-wght-italic.woff2")}
NOTO_VI = {False: os.path.join(HERE, "sources/noto/noto-sans-vietnamese-wght-normal.woff2"),
           True: os.path.join(HERE, "sources/noto/noto-sans-vietnamese-wght-italic.woff2")}
NOTO_LA = {False: os.path.join(HERE, "sources/noto/noto-sans-latin-wght-normal.woff2"),
           True: os.path.join(HERE, "sources/noto/noto-sans-latin-wght-italic.woff2")}
HORN_FORM = "noto"       # "noto": Horn aus Noto Sans geschnitten; "strich": eigener Entwurf
NOTO_XH, NOTO_CH = 536, 714
# Armstärke ɣ (waagrecht, auf 450) je Noto-Gewicht, auf x-Höhe 500 gerechnet
NOTO_ARM = [(300, 57), (400, 86), (500, 103), (600, 121), (700, 142), (800, 160)]
UNTERLAENGE = None        # None: Noto massstäblich; sonst Boden in Einheiten (z. B. −234 = g)
SEITENAKZENT = "keil"     # Akut/Gravis neben dem Zirkumflex: "kurz" (gekürzt), "klein" (verkleinert), "keil" (gekürzt, zum Fuss verjüngt wie Noto)
HAKEN_ECKIG = 1.0        # Noto unverändert (Inhaber 9. 12.: «nicht spannen»)
UPSILON_ECKIG = 1.0      # ʋ Ʋ: Noto unverändert (Inhaber 9. 12.: «nicht spannen»)
OFFEN_O = "haus"         # ɔ Ɔ: "haus" = c C des Hauses gespiegelt; "noto" = Noto Sans
HAKEN_NOTO = True        # ɖ Ƒ aus Noto Sans (sonst eigener Strich)      # ʋ Ʋ: Bögen gespannt wie Haken (abgenommen 8. 12.)        # Henkel des Noto-Hakens verlängern: 1.0 = Noto, > 1 eckiger wie das Haus
# Versal-Stapel (Entscheid Inhaber 9. 12.: verdichten, Lösung 1): über Versalien der
# zweite Akzent kleiner und näher, damit nichts über winAscent (1114) steht.
# None = wie V2a (abgenommen 8. 12.)
STAPEL_DICHT = {"mass": 0.78, "luft": 0.4, "haken": 0.7}   # zweiter Akzent, Abstand, Haken über ˘
GAMMA_GEWICHT = "arm"        # "arm": Noto-Gewicht nach den Armen; "mitte"; "mischung": Arme nach v, Schlaufe nach o
_noto_cache = {}


class _KubischPen(BasePen):
    """Zeichnet in Konturen des Entwurfs; quadratische Segmente exakt kubisch."""
    def __init__(self, gs=None):
        super().__init__(gs); self.out = []; self.cur = None
    def _moveTo(self, p): self.cur = [("M", p)]
    def _lineTo(self, p): self.cur.append(("L", p))
    def _curveToOne(self, a, b, c): self.cur.append(("C", a, b, c))
    def _qCurveToOne(self, q, p):
        p0 = self.cur[-1][-1]
        self.cur.append(("C", (p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1])),
                         (p[0] + 2 / 3 * (q[0] - p[0]), p[1] + 2 / 3 * (q[1] - p[1])), p))
    def _closePath(self): self.out.append(self.cur); self.cur = None


def dicke(cs):
    """Mittlere Strichstärke eines schmalen Zeichens: Fläche / halber Umfang."""
    f = sum(abs(flaeche(c)) for c in cs)
    umf = sum(math.dist(a, b) for pts in polygone(cs, 12) for a, b in zip(pts, pts[1:] + pts[:1]))
    return 2 * f / umf


def noto_akzentgewicht(ziel, kursiv):
    """Noto-Gewicht, dessen Akut (auf x-Höhe 500) die Strichstärke ziel hat."""
    lo, hi = 100, 900
    for _ in range(12):
        mid = (lo + hi) / 2
        c, _ = noto("acutecomb", mid, kursiv, 500 / NOTO_XH, NOTO_VI)
        lo, hi = (mid, hi) if dicke(c) < ziel else (lo, mid)
    return (lo + hi) / 2


def noto_gewicht(arm):
    """Noto-Gewicht, dessen Armstärke (auf x-Höhe 500) arm entspricht."""
    t = NOTO_ARM
    if arm <= t[0][1]: return t[0][0] - (t[0][1] - arm) * (100 / (t[1][1] - t[0][1]))
    for (w0, a0), (w1, a1) in zip(t, t[1:]):
        if arm <= a1: return w0 + (arm - a0) / (a1 - a0) * (w1 - w0)
    return min(900, t[-1][0] + (arm - t[-1][1]) * (100 / (t[-1][1] - t[-2][1])))


def noto(u, gewicht, kursiv, mass, datei=None):
    """Kontur und Vorschub von Noto Sans u (Unicode oder Glyphenname) am Gewicht, mal mass."""
    datei = datei or NOTO
    key = (round(gewicht), kursiv, datei[kursiv])
    if key not in _noto_cache:
        _noto_cache[key] = instantiateVariableFont(TTFont(datei[kursiv]), {"wght": max(100, min(900, gewicht))})
    ft = _noto_cache[key]; g = ft.getBestCmap()[u] if isinstance(u, int) else u
    gs = ft.getGlyphSet(); pen = _KubischPen(gs); gs[g].draw(pen)
    return abb(pen.out, lambda p: (p[0] * mass, p[1] * mass)), ft["hmtx"][g][0] * mass


# ── Schnitt: Masse und Teile ────────────────────────────────────────────────

class Schnitt:
    def __init__(self, ft, kursiv):
        self.ft, self.gs, self.cm = ft, ft.getGlyphSet(), ft.getBestCmap()
        self.tan = math.tan(math.radians(12)) if kursiv else 0.0
        self.kursiv = kursiv
        self.xh = self.hoch("x"); self.ch = self.hoch("H")
        self.stamm = self.stammbreite("l", self.xh * 0.5)
        self.vstamm = self.stammbreite("H", self.ch * 0.25)
        ma = self.akzent("ā", unten=self.xh)
        self.akstrich = ma[3] - ma[1]                 # Makron: waagrechter Akzentstrich
        mv = self.akzent("Ā", unten=self.ch)
        self.vakstrich = mv[3] - mv[1]

    # aufgerichteter Raum
    def auf(self, cs):
        return abb(cs, lambda p: (p[0] - p[1] * self.tan, p[1]))

    def neig(self, cs):
        return abb(cs, lambda p: (p[0] + p[1] * self.tan, p[1]))

    def kont(self, ch):
        return self.auf(konturen(self.gs, self.cm[ord(ch)]))

    def breite(self, ch):
        return self.ft["hmtx"][self.cm[ord(ch)]][0]

    def hoch(self, ch):
        return kasten(self.kont(ch))[3]

    def stammbreite(self, ch, y):
        xs = schnitte(self.kont(ch), y)
        return xs[1] - xs[0]

    def teile(self, ch, unten=None, oben=None):
        """Konturen von ch, getrennt in Grundbuchstabe und Akzent (über unten / unter oben)."""
        cs = self.kont(ch); a, g = [], []
        for c in cs:
            k = kasten([c])
            if unten is not None and k[1] >= unten - 1:
                a.append(c)
            elif oben is not None and k[3] <= oben + 1:
                a.append(c)
            else:
                g.append(c)
        return g, a

    def akzent(self, ch, unten):
        return kasten(self.teile(ch, unten=unten)[1])

    def achse(self, basis):
        """Mittelachse der Akzente: Mitte des Zirkumflex über basis, sonst Mitte des Kastens."""
        z = "î" if basis == "ı" else ud.normalize("NFC", basis + "\u0302")
        if len(z) == 1 and ord(z) in self.cm:
            k = self.akzent(z, unten=(self.ch if basis.isupper() else self.xh) + 5)
        else:
            k = kasten(self.kont(basis))
        return (k[0] + k[2]) / 2

    def akzentform(self, ch, gross):
        """Akzentkonturen aus einem Hauszeichen, Kasten unten links auf 0/0."""
        g, a = self.teile(ch, unten=(self.ch if gross else self.xh) + 5)
        k = kasten(a)
        return schieb(a, -k[0], -k[1]), (k[2] - k[0], k[3] - k[1])

    # ── neue Zeichnungen ──
    def haken(self, gross, mass=1.0):
        """◌̉ aus Noto Sans (hookabovecomb), Kasten unten links auf 0/0.
        Gewicht: Noto-Akut so stark wie der Haus-Akut; Grösse: x-Höhe des Hauses.
        Noto setzt denselben Haken über Versalien; das Haus auch."""
        akut = self.teile("á", unten=self.xh + 5)[1]
        ziel = dicke(akut) * 500 / self.xh
        gw = noto_akzentgewicht(ziel, self.kursiv)
        cs, _ = noto("hookabovecomb", gw, self.kursiv, self.xh / NOTO_XH * mass, NOTO_VI)
        if self.kursiv:
            cs = self.auf(cs)
        cs = spannen(cs, HAKEN_ECKIG)
        k = kasten(cs)
        return schieb(cs, -k[0], -k[1]), (k[2] - k[0], k[3] - k[1])

    def horn(self, cs, gross, ist_u):
        if HORN_FORM == "noto":
            return self.horn_noto(cs, gross, ist_u)
        return self.horn_strich(cs, gross, ist_u)

    def horn_noto(self, cs, gross, ist_u):
        """Horn aus Noto Sans: ơ minus o, nur das rechte obere Viertel; der Ansatz
        liegt in der Wand des Hauses-o (Noto rundet stärker). Massstab x-Höhe (Versalhöhe),
        Gewicht so, dass Notos Bogen so stark ist wie der des Hauses, rechte
        Aussenkante auf die des Hauses gelegt."""
        hoehe = self.ch if gross else self.xh
        nh = NOTO_CH if gross else NOTO_XH
        mass = hoehe / nh
        q = ("U" if ist_u else "O") if gross else ("u" if ist_u else "o")
        mit = {"o": "ohorn", "u": "uhorn", "O": "Ohorn", "U": "Uhorn"}[q]
        # Gewicht: Seitenstrich des Noto-Grundbuchstabens = Seitenstrich des Hauses
        xs = schnitte(cs, hoehe * 0.5); ziel = (xs[-1] - xs[-2]) / mass
        lo, hi = 100, 900
        for _ in range(12):
            mid = (lo + hi) / 2
            c, _ = noto(ord(q), mid, self.kursiv, 1.0, NOTO_LA)
            if self.kursiv: c = self.auf(c)
            xx = schnitte(c, nh * 0.5)
            lo, hi = (mid, hi) if xx[-1] - xx[-2] < ziel else (lo, mid)
        gw = (lo + hi) / 2
        g, _ = noto(ord(q), gw, self.kursiv, 1.0, NOTO_LA)
        h, _ = noto(mit, gw, self.kursiv, 1.0)
        if self.kursiv:
            g, h = self.auf(g), self.auf(h)
        kg = kasten(g); cx, cy = (kg[0] + kg[2]) / 2, (kg[1] + kg[3]) / 2
        yr = nh * 0.7
        dx = schnitte(cs, hoehe * 0.7)[-1] - schnitte(g, yr)[-1] * mass
        haus = abb(cs, lambda p: ((p[0] - dx) / mass, p[1] / mass))      # Haus-o in Noto-Massen
        def pfad(k):
            pp = pathops.Path(); zeichne(k, pp.getPen()); return pp
        def rechteck(x0, y0, x1, y1):
            r = pathops.Path(); pen = r.getPen()
            pen.moveTo((x0, y0)); pen.lineTo((x1, y0)); pen.lineTo((x1, y1)); pen.lineTo((x0, y1)); pen.closePath()
            return r
        op = lambda a, b, o: pathops.op(a, b, o, fix_winding=True)
        D, I, U = pathops.PathOp.DIFFERENCE, pathops.PathOp.INTERSECTION, pathops.PathOp.UNION
        # 1 Horn ohne jeden Saum: ơ minus ein um 3 % vergrössertes o
        aussen = max(g, key=lambda c: abs(flaeche(c)))                   # o ohne Innenraum
        gross_o = abb([aussen], lambda p: (cx + (p[0] - cx) * 1.03, cy + (p[1] - cy) * 1.03))
        viertel = rechteck(cx, nh * 0.45, 5000, 5000)
        kern = [c for c in _lesen(op(op(pfad(h), pfad(gross_o), D), viertel, I)) if abs(flaeche(c)) > nh * nh * 0.002]
        # 2 Ansatz: Notos Tinte zwischen Horn und Haus-o, nur ab Hornunterseite und nur am rechten Rand
        ylow = kasten(kern)[1]
        xs = schnitte(haus, ylow); xr = xs[-1] if xs else kg[2]
        sw = (xs[-1] - xs[-2]) if len(xs) > 1 else nh * 0.15
        voll = [max(haus, key=lambda c: abs(flaeche(c)))]             # Haus-o ohne Innenraum
        bruecke = op(op(pfad(h), rechteck(xr - sw, ylow, 5000, 5000), I), pfad(voll), D)
        horn = [c for c in _lesen(op(pfad(kern), bruecke, U)) if abs(flaeche(c)) > nh * nh * 0.002]
        return abb(horn, lambda p: (p[0] * mass + dx, p[1] * mass))

    def horn_strich(self, cs, gross, ist_u):
        """Horn: wächst aus der Schulter (o, O) bzw. dem Stammkopf (u, U) nach rechts
        oben, endet flach wie die Bogenenden des Hauses."""
        hoehe = self.ch if gross else self.xh
        f = 1.12 if gross else 1.0
        t = (self.vakstrich if gross else self.akstrich) * 1.12
        ya = hoehe - (t * 0.5 if ist_u else hoehe * 0.24)
        xa = schnitte(cs, ya)[-1]                       # rechte Aussenkante
        dx, top = 0.15 * self.xh * f, hoehe + 0.11 * self.xh * f
        x1 = xa + dx
        if ist_u:                                      # aus dem Stammkopf: zuerst waagrecht
            pfad = [(xa - t * 1.3, ya), ("L", (xa, ya)),
                    ("C", (xa + dx * 0.7, ya), (x1, ya + (top - ya) * 0.3), (x1, top + t))]
        else:                                          # aus der Schulter: der Rundung nach
            pfad = [(xa - t * 0.7, ya - t * 0.35), ("L", (xa - t * 0.2, ya - t * 0.1)),
                    ("C", (xa + dx * 0.45, ya + t * 0.3), (x1, ya + (top - ya) * 0.35), (x1, top + t))]
        return kappen(strich(pfad, t, teile=3), ymax=top)

    def unterhaken(self, xs, ybis, links, w):
        """Unterlängenhaken: senkrecht von ybis bis zur Unterlänge, dann zur Seite (wie ƒ)."""
        tief = kasten(self.kont("p"))[1]
        yb = tief * 0.62 + w / 2                        # Mitte des waagrechten Strichs
        lauf = w * 2.1 * (-1 if links else 1)
        r = w * 1.7
        s = -1 if links else 1
        pfad = [(xs, ybis), ("L", (xs, yb + r)), ecke((xs, yb + r), (xs, yb), (xs + s * r, yb)),
                ("L", (xs + lauf, yb))]
        return strich(pfad, w)


# ── Zusammensetzen ──────────────────────────────────────────────────────────

def zeichen_bauen(S, u):
    """Konturen (aufgerichtet) und Vorschub für das Zeichen u."""
    ch = chr(u)
    if u in AFRIKA:
        return afrika(S, u)
    teile = ud.normalize("NFD", ch)
    basis, marken = teile[0], [ord(m) for m in teile[1:]]
    gross = basis.isupper()
    oben = S.ch if gross else S.xh
    if basis == "i":
        basis = "ı" if ord("ı") in S.cm else "i"

    # längstes vorhandenes Vorbild: Grundbuchstabe + eine Oberlage (ohne Haken/Horn)
    obere = [m for m in marken if m in ABOVE]
    horn = HORN in marken
    punkt = 0x323 in marken
    vorbild_ch = basis
    if obere and obere[0] != HOOK:
        kandidat = ud.normalize("NFC", basis + chr(obere[0]))
        if len(kandidat) == 1 and ord(kandidat) in S.cm:
            vorbild_ch = kandidat
    cs = S.kont(vorbild_ch)
    adv = S.breite(vorbild_ch)
    rest = obere[1:] if vorbild_ch != basis else obere

    # Grundbuchstabe allein (für Horn und Achsen)
    gb = S.kont(basis if basis != "ı" else "ı")
    if horn:
        hk = S.horn(gb, gross, basis.lower() == "u")
        cs = cs + hk
        hx = kasten(hk)[2]
        adv = max(adv, round(hx + (adv - kasten(gb)[2]) * 0.55))

    # Fuss des Einzelakzents aus dem Akut, Achse aus dem Zirkumflex des Hauses
    akut = "í" if basis == "ı" else ud.normalize("NFC", basis + "\u0301")
    fuss = S.akzent(akut, unten=oben + 5)[1]
    achse = S.achse(basis)

    erster = kasten(S.teile(vorbild_ch, unten=oben + 5)[1]) if vorbild_ch != basis else None
    luft = max(S.akstrich * 0.5, (fuss - oben) * 0.45)

    for m in rest:
        neben = bool(obere) and obere[0] == 0x302 and erster is not None and m in (0x301, 0x300, HOOK)
        # Paare mit dem Zirkumflex nach Noto Sans (ấ ầ ẩ, gemessen): der Zirkumflex
        # bleibt mittig; Akut und Haken rechts oben, der Gravis links oben; der
        # zweite Akzent halb so breit wie der Zirkumflex, der Haken auf 74 %.
        dicht = STAPEL_DICHT if (gross and erster is not None and STAPEL_DICHT) else None
        if m == HOOK:
            form, (bw, bh) = S.haken(gross, (dicht["haken"] if dicht and not neben else 0.74) if (neben or dicht) else 1.0)
            if dicht and neben:
                form = abb(form, lambda p: (p[0] * dicht["mass"], p[1] * dicht["mass"]))
                bw, bh = bw * dicht["mass"], bh * dicht["mass"]
        else:
            form, (bw, bh) = S.akzentform(ud.normalize("NFC", ("A" if gross else "a") + chr(m)), gross)
            if neben:
                zb = erster[2] - erster[0]
                f = min(1.0, 0.49 * zb / bw)
                if SEITENAKZENT == "klein":
                    form = abb(form, lambda p: (p[0] * f, p[1] * f))
                else:
                    form = kuerzen(form, f)
                    if SEITENAKZENT == "keil":
                        form = keil(form, 0.45)
                k = kasten(form); form = schieb(form, -k[0], -k[1]); bw, bh = k[2] - k[0], k[3] - k[1]
            if dicht:
                form = abb(form, lambda p: (p[0] * dicht["mass"], p[1] * dicht["mass"]))
                bw, bh = bw * dicht["mass"], bh * dicht["mass"]
        if erster is None:                          # einzeln: auf der Achse
            x = achse - bw / 2 + (bw * 0.06 if m == HOOK else 0)
            y = fuss
        elif neben:
            zb, zh = erster[2] - erster[0], erster[3] - erster[1]
            if m == 0x300:                          # Gravis links
                x = erster[0] + 0.135 * zb - bw
            else:                                   # Akut, Haken rechts
                x = erster[2] - (0.155 if m == HOOK else 0.13) * zb
            y = erster[1] + (0.66 if m == HOOK else 0.68) * zh
            zk = S.teile(vorbild_ch, unten=oben + 5)[1]   # Mindestabstand zum Zirkumflex
            r = -1 if m == 0x300 else 1
            for _ in range(60):
                if abstand(schieb(form, x, y), zk) >= S.akstrich * 0.38:
                    break
                x += 3 * r; y += 1.5
        else:                                       # darüber (Tilde/Zirkumflex, Breve, Trema)
            x = (erster[0] + erster[2]) / 2 - bw / 2
            y = erster[3] + luft * (dicht["luft"] if dicht else 1.0)
        neu = schieb(form, x, y)
        cs = cs + neu
        if erster is None:
            erster = kasten(neu)

    if punkt:
        mit_punkt = ud.normalize("NFC", basis + "\u0323")
        if len(mit_punkt) == 1 and ord(mit_punkt) in S.cm:
            g, dot = S.teile(mit_punkt, oben=-5)
        else:                                       # ỵ Ỵ: Punkt von ạ Ạ auf die Achse
            vor = "A" if gross else "a"
            g, dot = S.teile(ud.normalize("NFC", vor + "\u0323"), oben=-5)
            dot = schieb(dot, achse - S.achse(vor), 0)
        if basis.lower() == "y":                    # Punkt rechts der Unterlänge
            k = kasten(dot); ymid = (k[1] + k[3]) / 2
            xs = schnitte(S.kont(basis), ymid)
            if xs and xs[-1] + S.stamm * 0.3 > k[0]:
                dot = schieb(dot, xs[-1] + S.stamm * 0.45 - k[0], 0)
        cs = cs + dot
    return cs, adv


def noto_nach_stamm(S, u, ref, y_rel, gross, links=True, noto_links=None):
    """Noto-Zeichen u auf Haushöhe; Gewicht so, dass der Stamm (bei y_rel der Höhe)
    so stark ist wie der des Hausbuchstabens ref."""
    hoehe = S.ch if gross else S.xh
    nh = NOTO_CH if gross else NOTO_XH
    mass = hoehe / nh
    xs = schnitte(S.kont(ref), hoehe * y_rel)
    ziel = ((xs[1] - xs[0]) if links else (xs[-1] - xs[-2])) / mass
    nl = links if noto_links is None else noto_links
    lo, hi = 100, 900
    for _ in range(12):
        mid = (lo + hi) / 2
        c, _ = noto(u, mid, S.kursiv, 1.0)
        if S.kursiv: c = S.auf(c)
        xx = schnitte(c, nh * y_rel)
        if len(xx) < 2:
            lo = mid; continue
        w = (xx[1] - xx[0]) if nl else (xx[-1] - xx[-2])
        lo, hi = (mid, hi) if w < ziel else (lo, mid)
    cs, adv = noto(u, (lo + hi) / 2, S.kursiv, mass)
    if S.kursiv:
        cs = S.auf(cs)
    return cs, round(adv)


def afrika(S, u):
    ch = chr(u)
    if HAKEN_NOTO and u in (0x256, 0x191):         # ɖ Ƒ: Haus-d/F + Unterlängenhaken von Noto
        gross = u == 0x191
        q = "F" if gross else "d"
        y_rel = 0.25 if gross else 1.2
        hk, _ = noto_nach_stamm(S, u, q, y_rel, gross, links=gross)
        cs = S.kont(q); adv = S.breite(q)
        hoehe = S.ch if gross else S.xh
        # Stamm dort messen, wo er allein steht (d: Oberlänge, F: unteres Viertel)
        ym = hoehe * y_rel
        xn = schnitte(hk, ym); xh_ = schnitte(cs, ym)
        nl, nr = (xn[0], xn[1]) if gross else (xn[-2], xn[-1])
        hl, hr = (xh_[0], xh_[1]) if gross else (xh_[-2], xh_[-1])
        dx = (hl + hr) / 2 - (nl + nr) / 2
        sw = hr - hl
        pp = pathops.Path(); zeichne(schieb(hk, dx, 0), pp.getPen())
        r = pathops.Path(); pen = r.getPen()
        x0, x1 = (-5000, hr + 2) if gross else (hl - 2, 5000)              # nur Stamm und Haken
        pen.moveTo((x0, -5000)); pen.lineTo((x1, -5000)); pen.lineTo((x1, hoehe * 0.15)); pen.lineTo((x0, hoehe * 0.15)); pen.closePath()
        haken = _lesen(pathops.op(pp, r, pathops.PathOp.INTERSECTION, fix_winding=True))
        k = kasten(haken)
        if gross:                                      # Haken ragt links hinaus: Zeichen nach rechts
            v = max(0, -k[0] + 20)
            return schieb(cs + haken, v, 0), round(adv + v)
        return cs + haken, round(max(adv, k[2] + 20))
    if OFFEN_O == "noto" and u in (0x254, 0x186):  # ɔ Ɔ: Noto, Bogen wie c C
        return noto_nach_stamm(S, u, "c" if u == 0x254 else "C", 0.5, u == 0x186, links=True, noto_links=False)
    if u in (0x254, 0x186):                         # ɔ Ɔ: gespiegelt
        q = "c" if u == 0x254 else "C"
        adv = S.breite(q)
        return [umkehren(c) for c in abb(S.kont(q), lambda p: (adv - p[0], p[1]))], adv
    if u == 0x189:                                  # Ɖ = Đ
        return S.kont("Đ"), S.breite("Đ")
    if u == 0x256:                                  # ɖ: d mit Haken rechts unten
        cs = S.kont("d"); adv = S.breite("d")
        xs = schnitte(cs, S.xh * 1.2)              # Oberlänge: nur der Stamm
        w = xs[-1] - xs[0]; xm = (xs[0] + xs[-1]) / 2
        hk = S.unterhaken(xm, w, links=False, w=w)
        rechts = kasten(hk)[2]
        return cs + hk, round(max(adv, rechts + (adv - xs[-1]) * 0.35))
    if u == 0x191:                                  # Ƒ: F mit Haken links unten
        cs = S.kont("F"); adv = S.breite("F")
        xs = schnitte(cs, S.ch * 0.25)
        w = xs[1] - xs[0]; xm = (xs[0] + xs[1]) / 2
        hk = S.unterhaken(xm, w, links=True, w=w)
        verschub = max(0, xs[0] * 0.55 - kasten(hk)[0])
        return schieb(cs + hk, verschub, 0), round(adv + verschub)
    if u in (0x263, 0x194):                         # ɣ Ɣ: Noto Sans, übernommen
        # Form von Noto Sans, gleichmässig auf die x-Höhe (Ɣ: Versalhöhe) des
        # Hauses; Gewicht so gewählt, dass die Arme so stark sind wie die des
        # Haus-v. Unterlänge: UNTERLAENGE (None = massstäblich).
        gross = u == 0x194
        mass = (S.ch / NOTO_CH) if gross else (S.xh / NOTO_XH)
        xs = schnitte(S.kont("v"), S.xh * 0.9)
        arm = (xs[1] - xs[0]) * 500 / S.xh
        wa = noto_gewicht(arm)
        # Schlaufe: Noto-Gewicht, dessen Schlaufe (auf −100) so stark ist wie der Bogen des o
        xo = schnitte(S.kont("o"), S.xh * 0.5)
        bogen = (xo[1] - xo[0]) * 500 / S.xh
        lo, hi = 100, 900
        for _ in range(14):
            mid = (lo + hi) / 2
            c, _ = noto(0x263, mid, False, 500 / NOTO_XH)
            xx = schnitte(c, -100)
            lo, hi = (mid, hi) if xx[1] - xx[0] < bogen else (lo, mid)
        wl = (lo + hi) / 2
        if GAMMA_GEWICHT == "arm":
            cs, adv = noto(u, wa, S.kursiv, mass)
        elif GAMMA_GEWICHT == "mitte":
            cs, adv = noto(u, (wa + wl) / 2, S.kursiv, mass)
        else:                                       # Arme vom einen, Schlaufe vom anderen Noto-Gewicht
            c1, adv = noto(u, wa, S.kursiv, mass)
            c2, adv2 = noto(u, wl, S.kursiv, mass)
            hoehe = S.ch if gross else S.xh
            y0, y1 = 0.30 * S.xh, -0.02 * S.xh      # Übergang zwischen Kreuzung und Grundlinie
            def t(y):
                if y >= y0: return 0.0
                if y <= y1: return 1.0
                v = (y0 - y) / (y0 - y1); return v * v * (3 - 2 * v)
            def misch(a, b):
                tt = t((a[1] + b[1]) / 2)
                return (a[0] + (b[0] - a[0]) * tt, a[1] + (b[1] - a[1]) * tt)
            cs = [[(s1[0],) + tuple(misch(p, q) for p, q in zip(s1[1:], s2[1:])) for s1, s2 in zip(k1, k2)]
                  for k1, k2 in zip(c1, c2)]
            adv = (adv + adv2) / 2
        if S.kursiv:
            cs = S.auf(cs)
        if UNTERLAENGE is not None:
            boden = kasten(cs)[1]
            f = UNTERLAENGE / boden
            cs = abb(cs, lambda p: (p[0], p[1] * f if p[1] < 0 else p[1]))
        return cs, round(adv)
    if u in (0x28B, 0x1B2):                         # ʋ Ʋ: Noto Sans, übernommen
        # Form von Noto Sans, auf x-Höhe (Ʋ: Versalhöhe) des Hauses; Gewicht so,
        # dass Notos linker Stamm so stark ist wie der Stamm von u (U).
        gross = u == 0x1B2
        hoehe = S.ch if gross else S.xh
        nh = NOTO_CH if gross else NOTO_XH
        mass = hoehe / nh
        xs = schnitte(S.kont("U" if gross else "u"), hoehe * 0.7)
        ziel = (xs[1] - xs[0]) / mass
        lo, hi = 100, 900
        for _ in range(12):
            mid = (lo + hi) / 2
            c, _ = noto(u, mid, S.kursiv, 1.0)
            if S.kursiv: c = S.auf(c)
            xx = schnitte(c, nh * 0.7)
            lo, hi = (mid, hi) if xx[1] - xx[0] < ziel else (lo, mid)
        cs, adv = noto(u, (lo + hi) / 2, S.kursiv, mass)
        if S.kursiv:
            cs = S.auf(cs)
        return spannen(cs, UPSILON_ECKIG), round(adv)
    raise KeyError(ch)


# ── Probeschrift schreiben ──────────────────────────────────────────────────

def probeschrift(pfad, gewicht, kursiv, ziel):
    ft = instantiateVariableFont(TTFont(pfad), {"wght": gewicht})
    ft.ensureDecompiled()
    S = Schnitt(ft, kursiv)
    order = list(ft.getGlyphOrder())
    cmap = dict(S.cm)
    strings, breiten = {}, {}
    for g in order:
        pen = T2CharStringPen(ft["hmtx"][g][0], S.gs)
        S.gs[g].draw(pen)
        strings[g] = pen.getCharString(); breiten[g] = ft["hmtx"][g]
    fehlt = [u for u in VIET + PINYIN + AFRIKA if u not in cmap]
    for u in fehlt:
        cs, adv = zeichen_bauen(S, u)
        cs = vereinigen(S.neig(cs))
        name = "uni%04X" % u
        pen = T2CharStringPen(adv, None)
        zeichne(cs, pen)
        strings[name] = pen.getCharString()
        lsb = round(kasten(cs)[0]) if cs else 0
        breiten[name] = (adv, lsb)
        order.append(name); cmap[u] = name
    for tag in ("CFF2", "HVAR", "MVAR", "STAT", "fvar", "avar", "VVAR"):
        if tag in ft:
            del ft[tag]
    fb = FontBuilder(font=ft, isTTF=False)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupHorizontalMetrics(breiten)
    ps = "GoetheanumV2a-%s%d" % ("Kursiv" if kursiv else "", gewicht)
    fb.setupCFF(ps, {"FullName": ps}, strings, {})
    fb.setupPost(keepGlyphNames=False)
    ft["maxp"].numGlyphs = len(order)
    ft["name"].setName(ps, 1, 3, 1, 0x409); ft["name"].setName(ps, 4, 3, 1, 0x409); ft["name"].setName(ps, 6, 3, 1, 0x409)
    aus = os.path.join(ziel, ps + ".otf")
    ft.save(aus)
    return aus, len(fehlt)


def main():
    ziel = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "build", "latein-v2a")
    os.makedirs(ziel, exist_ok=True)
    for name, w in SCHNITTE:
        for pfad, kursiv in ((VAR, False), (KUR, True)):
            aus, n = probeschrift(pfad, w, kursiv, ziel)
            print("%-9s %s %3d neu → %s" % (name, "kursiv " if kursiv else "aufrecht", n, os.path.relpath(aus, REPO)))


if __name__ == "__main__":
    main()
