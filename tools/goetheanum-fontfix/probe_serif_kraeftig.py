#!/usr/bin/env python3
# Etappe S2, Probe (nicht Paket): zwei Wege zu einem kräftigeren Gewicht der
# Goetheanum Serif Beta, Ziel Stamm etwa 107 (Richtung Deutlich 580).
# Wunsch des Inhabers 26. 11. 2026: ‹Ja, ein kräftigeres Gewicht der Serif
# braucht es.› Beschrieben in docs/befunde/serif-probe-2026-10-31.md.
#
#   Weg A, Konturversatz: jede Kontur der Beta waagrecht um DX nach beiden
#     Seiten erweitert (Minkowski-Summe mit einer Strecke), senkrecht nur um
#     DY. Die Stämme wachsen um 2·DX, die Platten der Serifen nur um 2·DY:
#     eigene Plattenstärke statt gleichmässig fett.
#   Weg B, Fett-Master: Titillium Sans Pro gemischt zwischen Regular und
#     Bold auf den Ziel-Stamm (wie pro_quelle.Pro für die Hausschnitte), dazu
#     die Serifen der Beta, abgenommen an ihren Stämmen und an die Stämme der
#     Mischung gesetzt (linker Teil an die linke Kante, rechter an die rechte).
#
# Nur die Grundbuchstaben A–Z a–z werden umgebaut (genug für das Probebild);
# alles übrige bleibt Beta. Kerning der Beta unverändert.
#   git clone --depth 1 https://github.com/chialab/titillium_pro /tmp/pro/tp   # Commit 65ca153
#   python3 -I tools/goetheanum-fontfix/probe_serif_kraeftig.py /tmp/pro/tp AUSGABEORDNER
import os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
import pathops

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from pro_quelle import Pro  # noqa: E402

BETA = os.path.join(REPO, "assets/fonts/proben/goetheanum-serif-beta/GoetheanumSerifBeta-Regular.otf")
DIAG = "AKMNVWXYZkvwxyz"
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
STEM_BETA = 82      # Stamm n der Beta
STEM_ZIEL = 107     # Richtung Deutlich 580
DX = (STEM_ZIEL - STEM_BETA) / 2
DY = 4              # Weg A: Platte 52 → 60
STEPS = 6           # Weg A: Zwischenlagen der Strecke, damit Rundungen voll bleiben
BOTTOMS = (0, -230)
TOPS = (500, 700, 730)
BAND = 70           # Höhe, in der eine Serife (Platte + Schräge) liegt
REF = 70            # Messlinie für den Stamm, knapp über der Serifen-Schräge


def rect(x0, y0, x1, y1):
    p = pathops.Path(); pen = p.getPen()
    pen.moveTo((x0, y0)); pen.lineTo((x1, y0)); pen.lineTo((x1, y1)); pen.lineTo((x0, y1)); pen.closePath()
    return p


def inter(a, b): return pathops.op(a, b, pathops.PathOp.INTERSECTION)
def diff(a, b): return pathops.op(a, b, pathops.PathOp.DIFFERENCE)


def union(paths):
    out = pathops.Path()
    for p in paths: out = pathops.op(out, p, pathops.PathOp.UNION)
    return out


def moved(p, dx, dy=0):
    q = pathops.Path(); p.draw(TransformPen(q.getPen(), (1, 0, 0, 1, dx, dy))); return q


def band(path, y):
    """Tinten-Intervalle auf der Höhe y (1 Einheit dick)."""
    q = inter(path, rect(-3000, y, 5000, y + 1))
    out = []
    for c in q.contours:
        b = BoundsPen(None); c.draw(b)
        if b.bounds: out.append((b.bounds[0], b.bounds[2]))
    return sorted(out)


def glyph_path(gs, name):
    p = pathops.Path(); gs[name].draw(p.getPen()); return p


# ---------------------------------------------------------------- Weg A
def weg_a(path, adv):
    copies = []
    for i in range(STEPS + 1):
        dx = -DX + 2 * DX * i / STEPS
        for dy in (-DY, DY):
            copies.append(moved(path, dx + DX, dy))
    return union(copies), adv + 2 * DX


# ---------------------------------------------------------------- Weg B
def serifs_of(beta, level, top):
    """Serifen der Beta an einer Linie: Liste (stamm_x0, stamm_x1, links, rechts, y_ref)."""
    y_ref = level - REF if top else level + REF
    y_pl = level - 10 if top else level + 10
    y0, y1 = (level - BAND, level + 25) if top else (level - 25, level + BAND)
    stems = band(beta, y_ref)
    out = []
    for px0, px1 in band(beta, y_pl):
        inside = [s for s in stems if s[0] >= px0 - 1 and s[1] <= px1 + 1]
        if len(inside) != 1: continue
        sx0, sx1 = inside[0]
        if sx1 - sx0 > 140 or (px1 - px0) - (sx1 - sx0) < 40: continue
        # Endet der Stamm hier nicht (Querstrich von t und f), ist es keine Serife.
        beyond = level + 40 if top else level - 40
        if any(b[1] > sx0 and b[0] < sx1 for b in band(beta, beyond)): continue
        zone = inter(beta, rect(px0 - 2, y0, px1 + 2, y1))
        left = inter(zone, rect(px0 - 2, y0, sx0 + 1, y1))
        right = inter(zone, rect(sx1 - 1, y0, px1 + 2, y1))
        out.append((sx0, sx1, left, right, y_ref, (y0, y1)))
    return out


def weg_b(pro, w, name_pro, beta, beta_adv, reg_adv, diagonal=False):
    mix = pathops.Path(); pen = mix.getPen()
    for op, pts in pro.outline(name_pro, w): getattr(pen, op)(*pts)
    mix_adv = pro.width(name_pro, w)
    grow = beta_adv - reg_adv          # was die Serifen an Breite brauchen
    shift = grow / 2
    mix = moved(mix, shift)
    parts = [mix]
    # An schrägen Stämmen trifft die Übertragung nicht; dort bleibt in der
    # Probe der Fuss der Sans (müsste gezeichnet werden).
    for level in () if diagonal else BOTTOMS + TOPS:
        top = level in TOPS
        for sx0, sx1, left, right, y_ref, (y0, y1) in serifs_of(beta, level, top):
            cands = band(mix, y_ref)
            if not cands: continue
            c = (sx0 + sx1) / 2
            mx0, mx1 = min(cands, key=lambda s: abs((s[0] + s[1]) / 2 - c))
            if abs((mx0 + mx1) / 2 - c) > 70: continue
            parts.append(moved(left, mx0 - sx0))
            parts.append(moved(right, mx1 - sx1))
            # unter dem Stamm schliesst der Stamm der Mischung die Platte
    return union(parts), mix_adv + grow


def rebuild(font, new, tag, family):
    cff = font["CFF "].cff
    top = cff.topDictIndex[0]
    cs = top.CharStrings
    gs = font.getGlyphSet()
    priv = top.Private
    out = {}
    for name in font.getGlyphOrder():
        if name in new:
            path, adv = new[name]
        else:
            path, adv = None, gs[name].width
        adv = int(round(adv))
        pen = T2CharStringPen(adv, None)
        if path is not None:
            path.draw(pen)
        else:
            gs[name].draw(pen)
        out[name] = (pen, adv)
    priv.nominalWidthX = 0
    priv.defaultWidthX = 0
    if hasattr(priv, "Subrs"): del priv.Subrs
    cff.GlobalSubrs.clear() if hasattr(cff.GlobalSubrs, "clear") else None
    for name, (pen, adv) in out.items():
        c = pen.getCharString(private=priv, globalSubrs=cff.GlobalSubrs)
        cs[name] = c
        b = BoundsPen(None); new[name][0].draw(b) if name in new else gs[name].draw(b)
        lsb = int(round(b.bounds[0])) if b.bounds else 0
        font["hmtx"][name] = (adv, lsb)
    for rec in font["name"].names:
        if rec.nameID in (1, 3, 4, 6, 16):
            s = rec.toUnicode()
            rec.string = s.replace("Serif Beta", "Serif " + tag).replace("SerifBeta", "Serif" + tag.replace(" ", ""))
    cff.fontNames = [family]
    font["head"].created = font["head"].modified = 0xE0A1B000


def main(pro_root, outdir):
    os.makedirs(outdir, exist_ok=True)
    pro = Pro(pro_root)
    # Ziel-Stamm am n messen (die Pro misst am I)
    def n_stem(w):
        p = pathops.Path(); pen = p.getPen()
        for op, pts in pro.outline(pro.cmap[ord("n")], w): getattr(pen, op)(*pts)
        s = band(p, 250)[0]; return s[1] - s[0]
    r, b = n_stem((0, 1, 0)), n_stem((0, 0, 1))
    t = (STEM_ZIEL - r) / (b - r)
    w = (0.0, 1 - t, t)
    print("Pro n: Regular %.0f, Bold %.0f, Mischung t=%.3f" % (r, b, t))

    for tag in ("A", "B"):
        font = TTFont(BETA, recalcTimestamp=False)
        gs = font.getGlyphSet(); cm = font.getBestCmap()
        new = {}
        for ch in LETTERS:
            gname = cm[ord(ch)]
            path = glyph_path(gs, gname)
            if tag == "A":
                new[gname] = weg_a(path, gs[gname].width)
            else:
                pn = pro.cmap[ord(ch)]
                new[gname] = weg_b(pro, w, pn, path, gs[gname].width, pro.width(pn, (0, 1, 0)), ch in DIAG)
        rebuild(font, new, "Probe " + tag, "GoetheanumSerifProbe" + tag)
        p = os.path.join(outdir, "GoetheanumSerifProbe%s.otf" % tag)
        font.save(p)
        print("geschrieben", p)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
