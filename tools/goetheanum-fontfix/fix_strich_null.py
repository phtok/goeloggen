#!/usr/bin/env python3
"""Strich-Null ohne Überlappung (7. 12. 2026, Fassung 2.98).

Befund (Inhaber 7. 12.: ‹0-Strich macht negative Formen›): die Glyphe hinter
`zero` (cid00626) war Ring, Innenraum und ein Schrägstrich als eigene,
überlappende Kontur. Mit Gerade-Ungerade-Füllung (manche PDF-Renderer, die
Sonderzeichen-Kachel auf schriften.html) stanzte der Strich weisse Löcher in
den Ring; in Laut und Schreien ragte er aus dem Oval, in Flüstern endete er im
Innenraum. Laut statisch war schon vereinigt (fix_slashed_zero.py), die
übrigen Schnitte und die Variable nicht.

Neu: Ring plus zwei Innenraum-Hälften, geteilt von den Kanten des Strichs
(Schnitt der Kanten mit der Innenraum-Kurve, Teilung nach de Casteljau). In
allen sechs Mastern gleich gebaut, darum in der Variablen und jedem
Zwischenwert überlappungsfrei. Die statischen Schnitte erhalten die Variable
an ihrem Ort.

Arbeitet auf dem Stand im Repo (Fassung 2.97) und ist idempotent: eine schon
geteilte Null bleibt unberührt (nur die Fassungsnummer wird gesetzt).
Befund: docs/befunde/kyrillisch-k3-2026-12-07.md § Strich-Null.

    python3 fix_strich_null.py
danach: build_office_ttf.py, build_beipackzettel.py (Wurzel),
pack_release_zip.py, webfont_adressen.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from fontTools.ttLib import TTFont

import repair_variable_v28 as R
import sync_statics_v28 as SY
import build_v29_pro as B
import build_v29_listen as Lst
import build_v293 as V3

REPO = B.REPO
VER_OLD, VER_NEW = "2.97", "2.98"
ZERO = "cid00626"                       # zero → Strich-Null


# ---------------------------------------------------------------- Strich-Null
def bez(p, t):
    """Kubische Bézier (4 Punkte) bei t in zwei Hälften teilen."""
    a, b, c, d = [np.array(q, float) for q in p]
    ab, bc, cd = a + t * (b - a), b + t * (c - b), c + t * (d - c)
    abc, bcd = ab + t * (bc - ab), bc + t * (cd - bc)
    m = abc + t * (bcd - abc)
    T = lambda *q: [tuple(x) for x in q]
    return T(a, ab, abc, m), T(m, bcd, cd, d)


def schnitt(p, g0, g1):
    """Parameter t ∈ (0, 1), an denen die Kubische p die Gerade g0–g1 kreuzt."""
    P = np.array(p, float); d = np.array(g1, float) - np.array(g0, float)
    f = (P[:, 1] - g0[1]) * d[0] - (P[:, 0] - g0[0]) * d[1]      # Abstand × |d|
    # Bernstein → Potenzbasis
    co = [-f[0] + 3 * f[1] - 3 * f[2] + f[3], 3 * f[0] - 6 * f[1] + 3 * f[2],
          -3 * f[0] + 3 * f[1], f[0]]
    return sorted(r.real for r in np.roots(co) if abs(r.imag) < 1e-9 and 1e-6 < r.real < 1 - 1e-6)


def strich_null(m):
    """Ring, Innenraum (4 Kubische + Schlusslinie), Strich (Parallelogramm)
    → Ring + linke und rechte Innenraum-Hälfte, überlappungsfrei."""
    ring, innen, strich = m
    assert R.seg_ops(innen) == ["curveTo"] * 4 + ["lineTo"], R.seg_ops(innen)
    assert R.seg_ops(strich) == ["lineTo"] * 4
    sp = R.points(strich)                       # unten links, unten rechts, oben rechts, oben links
    links, rechts = (sp[0], sp[3]), (sp[1], sp[2])
    knoten = [innen[0]] + R.ends(innen)
    seg = [[knoten[i]] + innen[1][i][1] for i in range(4)]
    def treffer(kante):
        out = [(i, t) for i in range(4) for t in schnitt(seg[i], *kante)]
        assert len(out) == 2, out
        return out
    (oi, ol), (ui, ul) = treffer(links)          # oben (Segment 0), unten (Segment 2)
    (oi2, orr), (ui2, ur) = treffer(rechts)
    assert (oi, ui, oi2, ui2) == (0, 2, 0, 2) and ol < orr and ur < ul, (oi, ui, oi2, ui2, ol, orr, ur, ul)
    c = lambda q: ("curveTo", q[1:])
    s0a, _ = bez(seg[0], ol); _, s0c = bez(seg[0], orr)
    s2a, _ = bez(seg[2], ur); _, s2c = bez(seg[2], ul)
    # links: ab unterem Treffer der linken Kante den Innenraum entlang bis zum oberen
    lh = [s2c[0], [c(s2c), c(seg[3]), ("lineTo", [knoten[0]]), c(s0a), ("lineTo", [s2c[0]])]]
    # rechts: ab oberem Treffer der rechten Kante bis zum unteren
    rh = [s0c[0], [c(s0c), c(seg[1]), c(s2a), ("lineTo", [s0c[0]])]]
    return [ring, lh, rh]



def bump(ft):
    for rec in ft["name"].names:
        if rec.nameID in (3, 5):
            s_ = rec.toUnicode()
            if VER_NEW not in s_: rec.string = s_.replace(VER_OLD, VER_NEW, 1)
    ft["head"].fontRevision = float(VER_NEW)


def auf_achse(L, vals, v):
    k = next(k for k in range(len(L) - 1) if L[k] <= v <= L[k + 1])
    return vals[k] + (vals[k + 1] - vals[k]) * (v - L[k]) / (L[k + 1] - L[k])


def main():
    pfad = os.path.join(REPO, V3.VAR)
    ft = TTFont(pfad, recalcTimestamp=False); vf = R.VF(ft)
    ms = vf.masters(ZERO)
    if len(ms[0]) == 3 and R.seg_ops(ms[0][2]) == ["lineTo"] * 4:
        R.write_glyph(vf, ZERO, [strich_null(m) for m in ms]); print("Variabel: Strich-Null geteilt")
    else:
        print("Variabel: Strich-Null schon geteilt")
    bump(ft); ft.save(pfad); Lst.webfonts(pfad)
    v2 = R.VF(TTFont(pfad)); L = v2.locs; a = R.advances(v2, ZERO)
    for cut, w in V3.CUTS.items():
        rel = V3.STAT % cut; p = os.path.join(REPO, rel)
        st = TTFont(p, recalcTimestamp=False)
        v = (w - 440) / 250 if w < 440 else (w - 440) / 285
        cs = B.rnd(v2.outline(ZERO, v)); adv = int(round(auf_achse(L, a, v)))
        td = st["CFF "].cff.topDictIndex[0]; fds = td.FDArray if hasattr(td, "FDArray") else None
        SY.draw_into(st, td, fds, ZERO, lambda pen, cs=cs: B.draw(pen, cs), adv)
        bump(st); st.save(p); Lst.webfonts(p)
        print("  %-9s Strich-Null aus der Variablen, Vorschub %d" % (cut, adv))
    print("Fassung intern %s geschrieben." % VER_NEW)


if __name__ == "__main__":
    main()
