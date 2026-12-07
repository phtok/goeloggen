#!/usr/bin/env python3
"""Kyrillisch K2: 74 Zeichen nach Vorlage in den sechs Mastern der Hausachse.

Plan: docs/befunde/schriftsysteme-3.0-2026-11-26.md § Fahrplan 3.0, Etappe K2.
Befund: docs/befunde/kyrillisch-k2-2026-12-07.md
Entscheid des Inhabers 6. 12. 2026: alle 74 Zeichen nach Vorlage Goetheanum
Kyrillisch (Titillium Web [RUS]), keine Komponenten aus Hausbuchstaben,
а zweistöckig, у gebogen; breiter als das Haus, bewusst in Kauf genommen.

Quelle: assets/fonts/goetheanum/Fallback/TitilliumRUS-{Light,Regular,SemiBold,
Bold}.ttf (SIL OFL 1.1). Das Haus ist dieselbe Titillium-Linie, schmaler
gesetzt: Stämme und Höhen der Hausmaster treffen die Titillium-Gewichte
(Schreien 725 = Bold, Stamm 134, Versalhöhe 680).

Schritte:
1. Gemeinsame Punktstruktur. Die Vorlage ist nicht interpolationsfähig
   (37 der 74 Zeichen haben je Gewicht andere Punkte). Die Struktur der
   Regular gilt für alle Gewichte; Light, SemiBold und Bold werden darauf
   eingepasst: Regular um den halben Stammunterschied verstärken (FreeType-
   Emboldening, punkttreu), Ecken auf die Ecken des Zielgewichts, übrige
   Punkte per kleinster Quadrate an Strahlschnitte mit der Zielkontur
   (dreimal nachgeführt). Zeichen mit gleicher Struktur bleiben unberührt.
   Abweichung über 4 % der Fläche: Regular, nur verstärkt, Vorschub der
   Regular um den Stammunterschied verringert. Trifft nur ь Light: Dort steht
   in der Vorlage eine Kopie von ъ (Fehler der Titillium RUS Light).
2. Sechs Master an den Orten der Goetheanum Variabel (190 335 420 440 600
   725, gelesen aus deren VarStore). Je Master das Gewicht der Vorlage mit
   dem Stamm des Hauses: н gegen n des Hauses an derselben Stelle gemessen,
   zwischen den Nachbargewichten interpoliert; Flüstern 190 von Light über
   Regular hinaus extrapoliert. Vorschübe gleich, Kerning gleich.
3. Kerning: Paare der Vorlage (kern, Schrift cyrl) unter den 74 Zeichen,
   je Master wie die Konturen gemittelt.
4. Ausgabe nach tools/goetheanum-fontfix/sources/kyrillisch-3.0/:
   sechs Master-TTF, Designspace, variabler Kandidat (nur Kyrillisch).
   Die ausgelieferten Hausdateien bleiben unberührt (Einbau: Etappe K3).

Reproduzierbar: zwei Läufe bytegleich.

    python3 tools/goetheanum-fontfix/build_kyrillisch_k2.py
"""
import math
import os
import sys

import numpy as np
import pathops
from fontTools.designspaceLib import (AxisDescriptor, DesignSpaceDocument,
                                      InstanceDescriptor, SourceDescriptor)
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables import ttProgram
from fontTools.varLib import build as varlib_build
from fontTools.varLib.instancer import instantiateVariableFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
FONTS = os.path.join(REPO, "assets/fonts/goetheanum")
VORLAGE = os.path.join(FONTS, "Fallback", "TitilliumRUS-%s.ttf")
HAUS = os.path.join(FONTS, "Variable", "Goetheanum-Variabel-v2.9.otf")
ZIEL = os.path.join(HERE, "sources", "kyrillisch-3.0")

GEWICHTE = ("Light", "Regular", "SemiBold", "Bold")
FAMILIE = "Goetheanum Kyrillisch K2"
PS = "GoetheanumKyrillischK2"
VERSION = "3.000"
DATUM = 0xE5F1A780  # 7. 12. 2026, fest (head.created/modified)
INSTANZEN = [("Flüstern", 190), ("Leise", 265), ("Ruhig", 350), ("Klar", 440),
             ("Deutlich", 580), ("Laut", 680), ("Schreien", 725)]
GRENZE = 0.04       # Flächenabweichung, ab der die Einpassung verworfen wird
NACHFUEHREN = 3     # Durchgänge der Einpassung


# ---------------------------------------------------------------- Konturen
def konturen(font, ch):
    """[(Punkte, onCurve-Flags)] einer Glyphe (TrueType, quadratisch)."""
    g = font["glyf"][font.getBestCmap()[ord(ch)]]
    coords, ends, flags = g.getCoordinates(font["glyf"])
    out, s = [], 0
    for e in ends:
        out.append(([tuple(map(float, c)) for c in coords[s:e + 1]],
                    [f & 1 for f in flags[s:e + 1]]))
        s = e + 1
    return out


def zeichne(cs, pen):
    for pts, fl in cs:
        if not any(fl):
            pen.qCurveTo(*pts, None)
            continue
        k = fl.index(1)
        pts = pts[k:] + pts[:k]; fl = fl[k:] + fl[:k]
        pen.moveTo(pts[0]); buf = []
        for p, f in zip(pts[1:] + [pts[0]], fl[1:] + [1]):
            if f:
                if buf: pen.qCurveTo(*buf, p); buf = []
                else: pen.lineTo(p)
            else:
                buf.append(p)
        pen.closePath()


def pfad(cs):
    p = pathops.Path(); zeichne(cs, p.getPen()); return pathops.simplify(p)


def flaeche(p):
    a = AreaPen(); p.draw(a); return abs(a.value)


def abweichung(a, b):
    """Fläche der symmetrischen Differenz, relativ zu b."""
    u = pathops.op(a, b, pathops.PathOp.UNION)
    i = pathops.op(a, b, pathops.PathOp.INTERSECTION)
    return (flaeche(u) - flaeche(i)) / flaeche(b)


def drehsinn(pts):
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
               for i in range(len(pts)))


def aussen_ccw(cs):
    return drehsinn(max(cs, key=lambda c: abs(drehsinn(c[0])))[0]) > 0


def verstaerke(cs, d, ccw=None):
    """FreeType-Emboldening (FT_Outline_EmboldenXY), punkttreu; d > 0 = fetter.
    ccw: Drehsinn der Aussenkontur des ganzen Zeichens (sonst aus cs)."""
    if (aussen_ccw(cs) if ccw is None else ccw): d = -d
    res = []
    for pts, fl in cs:
        n = len(pts); neu = []
        for i in range(n):
            p, c, q = pts[i - 1], pts[i], pts[(i + 1) % n]
            ax, ay = c[0] - p[0], c[1] - p[1]; bx, by = q[0] - c[0], q[1] - c[1]
            la = math.hypot(ax, ay) or 1; lb = math.hypot(bx, by) or 1
            ax, ay, bx, by = ax / la, ay / la, bx / lb, by / lb
            n1, n2 = (-ay, ax), (-by, bx)
            sx, sy = n1[0] + n2[0], n1[1] + n2[1]
            k = max(1 + n1[0] * n2[0] + n1[1] * n2[1], 0.2)
            neu.append((c[0] + d * sx / k, c[1] + d * sy / k))
        res.append((neu, fl))
    return res


# ------------------------------------------------------ Einpassung (Schritt 1)
def teilsegmente(fl):
    """Quadratische Teilsegmente als (a, c, b): a, b {Index: Gewicht}, c Index oder None."""
    n = len(fl); k = fl.index(1)
    reihe = [(k + i) % n for i in range(n)] + [k]
    segs, cur, i = [], {reihe[0]: 1.0}, 1
    while i < len(reihe):
        j = reihe[i]
        if fl[j]:
            segs.append((cur, None, {j: 1.0})); cur = {j: 1.0}; i += 1
        else:
            nx = reihe[i + 1]
            if fl[nx]:
                segs.append((cur, j, {nx: 1.0})); cur = {nx: 1.0}; i += 2
            else:
                mitte = {j: .5, nx: .5}
                segs.append((cur, j, mitte)); cur = mitte; i += 1
    return segs


def stichproben(segs, P, T):
    """(Koeffizienten, Ort, Tangente) entlang der Kontur."""
    out = []
    def ev(d): return sum(w * P[i] for i, w in d.items())
    for a, c, b in segs:
        A, B = ev(a), ev(b)
        C = P[c] if c is not None else (A + B) / 2
        for t in (0.0,) + tuple(T):
            if c is None: ca, cc, cb = 1 - t, 0.0, t
            else: ca, cc, cb = (1 - t) ** 2, 2 * (1 - t) * t, t * t
            coef = {}
            for i, w in a.items(): coef[i] = coef.get(i, 0) + ca * w
            if c is not None: coef[c] = coef.get(c, 0) + cc
            for i, w in b.items(): coef[i] = coef.get(i, 0) + cb * w
            tan = (B - A) if c is None else 2 * (1 - t) * (C - A) + 2 * t * (B - C)
            out.append((coef, ca * A + cc * C + cb * B, tan))
    return out


def polygon(pts, fl, n=32):
    P = np.array(pts)
    return np.array([o for _, o, _ in stichproben(teilsegmente(fl), P, np.linspace(0, 1, n + 1)[1:-1])])


def strahl(p, n, poly, lim):
    """Nächster Schnitt der Geraden p + s·n mit dem Polygon, sonst nächster Punkt."""
    a = poly; e = np.roll(poly, -1, axis=0) - a
    den = n[0] * e[:, 1] - n[1] * e[:, 0]
    ok = np.abs(den) > 1e-9; dd = a - p; sden = np.where(ok, den, 1)
    s = np.where(ok, (dd[:, 0] * e[:, 1] - dd[:, 1] * e[:, 0]) / sden, np.inf)
    u = np.where(ok, (dd[:, 0] * n[1] - dd[:, 1] * n[0]) / sden, -1)
    hit = ok & (u >= 0) & (u <= 1) & (np.abs(s) <= lim)
    if not hit.any():
        return poly[np.linalg.norm(poly - p, axis=1).argmin()], False
    s = s[hit]; return p + s[np.abs(s).argmin()] * n, True


def ecken(pts, fl, grad=25):
    """on-curve-Punkte mit Knick: {Index: Drehwinkel}."""
    P = np.array(pts); n = len(pts); out = {}
    for i in range(n):
        if not fl[i]: continue
        a = P[i] - P[i - 1]; b = P[(i + 1) % n] - P[i]
        if np.linalg.norm(a) < 1e-6 or np.linalg.norm(b) < 1e-6: continue
        w = np.degrees(np.arctan2(a[0] * b[1] - a[1] * b[0], a @ b))
        if abs(w) > grad: out[i] = w
    return out


T_PROBE = (.125, .25, .375, .5, .625, .75, .875)


def einpassen(R, W, d, fang, ccw):
    """Kontur R (Struktur) an Kontur W (Form) anpassen; d = halber Stammunterschied."""
    (rp, rf), (wp, wf) = R, W
    n = len(rp); segs = teilsegmente(rf); wpoly = polygon(wp, wf)
    E = np.array(verstaerke([R], d, ccw)[0][0])
    lo, hi = E.min(0), E.max(0); wlo, whi = wpoly.min(0), wpoly.max(0)
    E = (E - lo) * (whi - wlo) / np.maximum(hi - lo, 1) + wlo
    lam = 0.02; lim = abs(d) * 1.5 + 25
    anker = {}
    if fang:
        wc = ecken(wp, wf)
        for i, w in ecken(rp, rf).items():
            best = None
            for j, ww in wc.items():
                if np.sign(ww) != np.sign(w): continue
                dist = np.linalg.norm(np.array(wp[j]) - E[i])
                if dist < lim and (best is None or dist < best[0]): best = (dist, j)
            if best: anker[i] = np.array(wp[best[1]])
    X = E
    for runde in range(NACHFUEHREN + 1):
        zeilen, rechts = [], []
        for coef, ort, tan in stichproben(segs, X, T_PROBE):
            tl = np.linalg.norm(tan)
            if tl < 1e-6: continue
            ziel, ok = strahl(ort, np.array([-tan[1], tan[0]]) / tl, wpoly, lim if runde == 0 else 20)
            g = 1.0 if ok else 0.3; z = np.zeros(n)
            for i, c in coef.items(): z[i] += c
            zeilen.append(z * g); rechts.append(ziel * g)
        for i, ziel in anker.items():
            z = np.zeros(n); z[i] = 8.0; zeilen.append(z); rechts.append(ziel * 8.0)
        A = np.vstack(zeilen + [np.eye(n) * lam]); B = np.vstack(rechts + [X * lam])
        X = np.linalg.lstsq(A, B, rcond=None)[0]
    rpa = np.array(rp)
    for i in range(n):                      # Waagrechte und Senkrechte der Struktur halten
        j = (i + 1) % n
        for ax in (0, 1):
            if abs(rpa[i, ax] - rpa[j, ax]) < 0.5:
                X[i, ax] = X[j, ax] = (X[i, ax] + X[j, ax]) / 2
    return [tuple(p) for p in X], rf


def zuordnen(Rc, Wc):
    """Konturen von W denen von R zuordnen (Abstand der Begrenzungsrahmen)."""
    def rahmen(c):
        a = np.array(c[0]); return np.r_[a.min(0), a.max(0)]
    frei = list(range(len(Wc))); out = []
    for r in Rc:
        k = min(frei, key=lambda k: np.linalg.norm(rahmen(Wc[k]) - rahmen(r)))
        frei.remove(k); out.append(Wc[k])
    return out


def gleich_gebaut(Rc, Wc):
    if [len(c[0]) for c in Rc] != [len(c[0]) for c in Wc]: return False
    if [c[1] for c in Rc] != [c[1] for c in Wc]: return False
    return all(np.abs(np.array(r[0]) - np.array(w[0])).max() <= 60 for r, w in zip(Rc, Wc))


def uebertrage(Rc, Wc, d):
    """Gewicht W in der Struktur von R. Rückgabe (Konturen, Verfahren, Abweichung)."""
    if gleich_gebaut(Rc, Wc):
        return Wc, "gleich", 0.0
    ccw = aussen_ccw(Rc)
    Wm = zuordnen(Rc, Wc); ziel = pfad(Wc); beste = None
    for fang in (True, False):
        cs = [einpassen(r, w, d, fang, ccw) for r, w in zip(Rc, Wm)]
        f = abweichung(pfad(cs), ziel)
        if beste is None or f < beste[2]:
            beste = (cs, "eingepasst", f)
    if beste[2] > GRENZE:
        return verstaerke(Rc, d), "verstärkt", abweichung(pfad(verstaerke(Rc, d)), ziel)
    return beste


# ---------------------------------------------------------------- Messen
class Schnitt(BasePen):
    """Waagrechter Schnitt: Tintenläufe auf Höhe y."""
    def __init__(self, gs, y):
        super().__init__(gs); self.y = y; self.xs = []
    def _moveTo(self, p): self.c = self.s = p
    def _kante(self, a, b):
        (x0, y0), (x1, y1) = a, b
        if (y0 <= self.y < y1) or (y1 <= self.y < y0):
            self.xs.append(x0 + (self.y - y0) * (x1 - x0) / (y1 - y0))
    def _lineTo(self, p): self._kante(self.c, p); self.c = p
    def _curveToOne(self, a, b, p):
        p0 = self.c
        for i in range(1, 41):
            t = i / 40
            q = tuple((1 - t) ** 3 * p0[k] + 3 * (1 - t) ** 2 * t * a[k] + 3 * (1 - t) * t * t * b[k] + t ** 3 * p[k] for k in (0, 1))
            self._kante(self.c, q); self.c = q
    def _qCurveToOne(self, a, p):
        p0 = self.c
        for i in range(1, 41):
            t = i / 40
            q = tuple((1 - t) ** 2 * p0[k] + 2 * (1 - t) * t * a[k] + t * t * p[k] for k in (0, 1))
            self._kante(self.c, q); self.c = q
    def _closePath(self):
        if self.c != self.s: self._kante(self.c, self.s)
    def laeufe(self):
        xs = sorted(self.xs); return [xs[i + 1] - xs[i] for i in range(0, len(xs) - 1, 2)]


def stamm(gs, name, y=120):
    s = Schnitt(gs, y); gs[name].draw(s); l = s.laeufe()
    return sum(l) / len(l)


def stamm_konturen(cs, y=250):
    s = Schnitt(None, y); zeichne(cs, s); l = s.laeufe()
    return sum(l) / len(l)


def hausorte():
    """Master-Orte der Goetheanum Variabel aus den Regionen ihres VarStore."""
    ft = TTFont(HAUS); ax = ft["fvar"].axes[0]
    vs = ft["CFF2"].cff.topDictIndex[0].VarStore.otVarStore
    orte = {ax.defaultValue}
    for r in vs.VarRegionList.Region:
        p = r.VarRegionAxis[0].PeakCoord
        orte.add(round(ax.defaultValue + p * ((ax.defaultValue - ax.minValue) if p < 0 else (ax.maxValue - ax.defaultValue)), 1))
    return sorted(orte)


def hausstaemme(orte):
    out = {}
    for w in orte:
        ft = instantiateVariableFont(TTFont(HAUS), {"wght": w})
        gs = ft.getGlyphSet(); out[w] = stamm(gs, ft.getBestCmap()[ord("n")])
    return out


# ---------------------------------------------------------------- Kerning
def kernpaare(font, namen):
    """Paare der Vorlage (kern, cyrl) unter namen: {(a, b): XAdvance}."""
    gpos = font["GPOS"].table
    cyrl = [s for s in gpos.ScriptList.ScriptRecord if s.ScriptTag == "cyrl"][0].Script.DefaultLangSys
    lookups = []
    for fi in cyrl.FeatureIndex:
        fr = gpos.FeatureList.FeatureRecord[fi]
        if fr.FeatureTag == "kern": lookups += list(fr.Feature.LookupListIndex)
    paare = {}
    for li in lookups:
        L = gpos.LookupList.Lookup[li]
        tabellen = [st.ExtSubTable if L.LookupType == 9 else st for st in L.SubTable]
        for a in namen:
            for b in namen:
                for st in tabellen:
                    if a not in st.Coverage.glyphs: continue
                    if st.Format == 1:
                        ps = st.PairSet[st.Coverage.glyphs.index(a)]
                        rec = [r for r in ps.PairValueRecord if r.SecondGlyph == b]
                        if not rec: continue
                        v = getattr(rec[0].Value1, "XAdvance", 0) or 0
                    else:
                        c1 = st.ClassDef1.classDefs.get(a, 0); c2 = st.ClassDef2.classDefs.get(b, 0)
                        v = getattr(st.Class1Record[c1].Class2Record[c2].Value1, "XAdvance", 0) or 0
                    if v: paare[(a, b)] = paare.get((a, b), 0) + v
                    break
    return paare


# ---------------------------------------------------------------- Master bauen
def glyphe(cs):
    g = Glyph(); pts = []; fl = []; ends = []
    for p, f in cs:
        pts += [(round(x), round(y)) for x, y in p]; fl += f; ends.append(len(pts) - 1)
    g.coordinates = GlyphCoordinates(pts); g.flags = bytearray(fl)
    g.endPtsOfContours = ends; g.numberOfContours = len(ends)
    g.program = ttProgram.Program(); g.program.fromBytecode(b"")
    return g


def baue_master(wght, glyphen, breiten, cmap, kern, haus):
    order = [".notdef", "space"] + list(glyphen)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({**cmap, 0x20: "space"})
    leer = Glyph(); leer.numberOfContours = 0
    kasten = [([(50, 0), (50, 700), (450, 700), (450, 0)], [1, 1, 1, 1]),
              ([(100, 50), (400, 50), (400, 650), (100, 650)], [1, 1, 1, 1])]
    gl = {".notdef": glyphe(kasten), "space": leer}
    gl.update({n: glyphe(cs) for n, cs in glyphen.items()})
    fb.setupGlyf(gl)
    glyf = fb.font["glyf"]; mt = {}
    for n in order:
        g = glyf[n]; g.recalcBounds(glyf)
        lsb = g.xMin if g.numberOfContours else 0
        mt[n] = ({".notdef": 500, "space": haus["space"]}.get(n) or breiten[n], lsb)
    fb.setupHorizontalMetrics(mt)
    fb.setupHorizontalHeader(ascent=haus["asc"], descent=haus["desc"], lineGap=0)
    fb.setupNameTable({"familyName": FAMILIE, "styleName": "Master %g" % wght,
                       "version": "Version " + VERSION, "psName": "%s-Master%g" % (PS, wght),
                       "copyright": "Copyright 2026 Goetheanum. Kyrillisch nach Titillium Web [RUS], "
                                    "Copyright 2017 The Titillium Web Project Authors. SIL Open Font License 1.1."})
    fb.setupOS2(usWeightClass=int(round(wght)), sTypoAscender=haus["asc"], sTypoDescender=haus["desc"],
                sTypoLineGap=0, usWinAscent=haus["winasc"], usWinDescent=haus["windesc"],
                sxHeight=haus["xh"], sCapHeight=haus["cap"], fsType=0, achVendID="GOET")
    fb.setupPost()
    fb.setupHead(unitsPerEm=1000, created=DATUM, modified=DATUM, fontRevision=float(VERSION))
    if kern:
        fea = ["languagesystem DFLT dflt;", "languagesystem cyrl dflt;", "feature kern {"]
        fea += ["  pos %s %s %d;" % (a, b, v) for (a, b), v in sorted(kern.items())]
        fea.append("} kern;")
        addOpenTypeFeaturesFromString(fb.font, "\n".join(fea))
    fb.font.recalcTimestamp = False
    return fb.font


def main():
    vorl = {w: TTFont(VORLAGE % w) for w in GEWICHTE}
    reg = vorl["Regular"]; cm = reg.getBestCmap()
    zeichen = [chr(c) for c in sorted(cm) if 0x400 <= c < 0x530]
    assert len(zeichen) == 74, len(zeichen)
    namen = {ch: cm[ord(ch)] for ch in zeichen}

    # Stämme der Vorlage (н), Schritt 1
    sv = {w: stamm(vorl[w].getGlyphSet(), vorl[w].getBestCmap()[ord("н")]) for w in GEWICHTE}
    bericht = []; struktur = {w: {} for w in GEWICHTE}; vorschub_neu = {}
    for ch in zeichen:
        Rc = konturen(reg, ch); struktur["Regular"][ch] = Rc
        for w in ("Light", "SemiBold", "Bold"):
            cs, wie, f = uebertrage(Rc, konturen(vorl[w], ch), (sv[w] - sv["Regular"]) / 2)
            struktur[w][ch] = cs
            if wie != "gleich": bericht.append((ch, w, wie, f))
            if wie == "verstärkt":
                d = (sv[w] - sv["Regular"]) / 2
                vorschub_neu[(w, ch)] = reg["hmtx"][namen[ch]][0] + round(2 * d)

    # Schritt 2: Master auf die Hausachse
    orte = hausorte(); hs = hausstaemme(orte)
    gstamm = [sv[w] for w in GEWICHTE]
    breite = {w: {ch: vorschub_neu.get((w, ch), vorl[w]["hmtx"][namen[ch]][0]) for ch in zeichen}
              for w in GEWICHTE}
    kerne = {w: kernpaare(vorl[w], list(namen.values())) for w in GEWICHTE}
    allepaare = sorted(set().union(*[set(k) for k in kerne.values()]))

    ft0 = TTFont(HAUS); os2 = ft0["OS/2"]
    haus = dict(asc=ft0["hhea"].ascent, desc=ft0["hhea"].descent, winasc=os2.usWinAscent,
                windesc=os2.usWinDescent, xh=os2.sxHeight, cap=os2.sCapHeight)
    os.makedirs(ZIEL, exist_ok=True)
    doc = DesignSpaceDocument()
    ax = AxisDescriptor(); ax.tag = "wght"; ax.name = "Weight"
    ax.minimum, ax.default, ax.maximum = orte[0], 440, orte[-1]; doc.addAxis(ax)
    plan = []
    for wght in orte:
        s = hs[wght]
        i = 0 if s < gstamm[1] else (1 if s < gstamm[2] else 2)
        a, b = GEWICHTE[i], GEWICHTE[i + 1]
        t = (s - sv[a]) / (sv[b] - sv[a])
        plan.append((wght, s, a, b, t))
        mix = lambda x, y: x + t * (y - x)
        glyphen = {}
        for ch in zeichen:
            glyphen[namen[ch]] = [([(mix(p[0], q[0]), mix(p[1], q[1])) for p, q in zip(ca[0], cb[0])], ca[1])
                                  for ca, cb in zip(struktur[a][ch], struktur[b][ch])]
        breiten = {namen[ch]: round(mix(breite[a][ch], breite[b][ch])) for ch in zeichen}
        kern = {p: round(mix(kerne[a].get(p, 0), kerne[b].get(p, 0))) for p in allepaare}
        hf = instantiateVariableFont(TTFont(HAUS), {"wght": wght})
        haus["space"] = hf["hmtx"][hf.getBestCmap()[0x20]][0]
        font = baue_master(wght, glyphen, breiten, {ord(ch): namen[ch] for ch in zeichen}, kern, haus)
        datei = os.path.join(ZIEL, "%s-Master-%g.ttf" % (PS, wght))
        font.save(datei)
        src = SourceDescriptor(); src.path = datei; src.filename = os.path.basename(datei)
        src.location = {"Weight": wght}; doc.addSource(src)
    for name, w in INSTANZEN:
        inst = InstanceDescriptor(); inst.familyName = FAMILIE; inst.styleName = name
        inst.location = {"Weight": w}; doc.addInstance(inst)
    dsdatei = os.path.join(ZIEL, "kyrillisch-k2.designspace")
    doc.write(dsdatei)
    doc = DesignSpaceDocument.fromfile(dsdatei)
    vf, _, _ = varlib_build(doc)
    vf.recalcTimestamp = False
    vfdatei = os.path.join(ZIEL, "%s-Variabel.ttf" % PS)
    vf.save(vfdatei)

    print("Vorlage, Stamm н:", " · ".join("%s %.1f" % (w, sv[w]) for w in GEWICHTE))
    print("Master (Haus-Stamm n → Mischung):")
    for wght, s, a, b, t in plan:
        print("  %5g  %5.1f  %s→%s t=%.3f" % (wght, s, a, b, t))
    print("Eingepasst %d Zeichen/Gewichte; über 2 %%:" % len(bericht),
          ", ".join("%s %s %.1f%%%s" % (c, w, f * 100, "" if wie == "eingepasst" else " (" + wie + ")")
                    for c, w, wie, f in bericht if f > 0.02) or "keine")
    print("Kernpaare:", len(allepaare))
    print("Geschrieben:", os.path.relpath(ZIEL, REPO))


if __name__ == "__main__":
    main()
