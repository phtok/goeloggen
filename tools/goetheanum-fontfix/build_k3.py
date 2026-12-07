#!/usr/bin/env python3
"""Hausschrift 3.0, Etappe K3 (7. 12. 2026): Kyrillisch einbauen, Strich-Null.

Plan: docs/befunde/schriftsysteme-3.0-2026-11-26.md § Fahrplan 3.0.
Befund: docs/befunde/kyrillisch-k3-2026-12-07.md

Aus sauberem Stand: liest Variable und die fünf statischen Schnitte aus git
(SOURCE_REV, Fassung 2.94), schreibt dieselben Dateinamen, intern 2.97;
zweiter Lauf bitgleich.

 1 Kyrillisch: die 74 Zeichen aus den K2-Mastern
   (sources/kyrillisch-3.0/GoetheanumKyrillischK2-Master-*.ttf, abgenommen
   7. 12.) in die Variable, Master für Master (gleiche Orte 190 … 725).
   Quadratisch → kubisch (exakt), Laufsinn auf CFF gedreht. Die statischen
   Schnitte erhalten die Variable an ihrem Ort.
 2 Kerning in einem eigenen Lookup (seine Paare berühren die Haus-Lookups
   nicht, nichts addiert sich):
   – Kyrillisch gegen Kyrillisch: die Paare der Vorlage aus K2, je Master;
   – Kyrillisch gegen Satzzeichen, Ziffern, Anführungen und Formvarianten
     (nicht gegen lateinische Buchstaben, die neben Kyrillisch kaum stehen):
     wie der formgleiche lateinische Buchstabe auf derselben Seite
     (SEITEN: Т rechts wie T, Г rechts wie T, О links und rechts wie O …).
     Wo keine Seite passt, steht H bzw. n (kein Kerning).
 3 Strich-Null (Feature zero): Ring, Innenraum und Strich überlappten; der
   Strich ragte in Laut und Schreien aus dem Oval, in Flüstern endete er im
   Innenraum, und Renderer mit Gerade-Ungerade-Füllung zeigten Löcher. Neu:
   Ring plus zwei Innenraum-Hälften, geteilt von den Kanten des Strichs, ohne
   Überlappung, in allen Mastern gleich gebaut.
 4 cyrl als Schrift in GSUB/GPOS (wie DFLT), cpsp für die Versalien,
   OS/2: Unicode-Bereich Kyrillisch (Bit 9), Codepage 1251 (Bit 2).

Danach (README):
    python3 proof_variable_axis.py --alle
    python3 konturrichtung.py ../../assets/fonts/goetheanum/Fonts/*.otf ../../assets/fonts/goetheanum/Variable/*.otf
    python3 build_beipackzettel.py            # aus der Repo-Wurzel
    python3 build_office_ttf.py
    python3 pack_release_zip.py
    python3 webfont_adressen.py
"""
import copy
import os
import subprocess
import sys
import tempfile
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from fontTools.otlLib import builder as otl
from fontTools.pens.basePen import BasePen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.varLib.builder import buildVarDevTable

import repair_variable_v28 as R
import sync_statics_v28 as SY
import build_v29_pro as B
import build_v29_listen as Lst
import build_v293 as V3
import konturrichtung as KR

REPO = B.REPO
SOURCE_REV = "6adc5d6"                  # main mit Fassung 2.94 und K2 (#826)
VER_OLD, VER_NEW = "2.94", "2.97"   # 2.95 Kursiv, 2.96 Pfeile (zurückgenommen)
CUTS = V3.CUTS
K2 = os.path.join(HERE, "sources", "kyrillisch-3.0", "GoetheanumKyrillischK2-Master-%d.ttf")
K2_ORTE = (190, 335, 420, 440, 600, 725)
ZERO = "cid00626"                       # zero → Strich-Null

# Seitenverwandte: (linke Seite wie, rechte Seite wie). Nur für Paare mit
# Nicht-Kyrillischem; Kyrillisch untereinander kernt nach der Vorlage.
SEITEN = {
    "А": "AA", "Б": "HB", "В": "HB", "Г": "HT", "Ґ": "HT", "Д": "HH", "Е": "HE",
    "Ё": "HE", "Є": "OC", "Ж": "XX", "З": "HB", "И": "HH", "Й": "HH", "І": "II",
    "Ї": "II", "К": "HK", "Л": "HH", "М": "MM", "Н": "HH", "О": "OO", "П": "HH",
    "Р": "HP", "С": "OC", "Т": "TT", "У": "YY", "Ф": "OO", "Х": "XX", "Ц": "HH",
    "Ч": "UH", "Ш": "HH", "Щ": "HH", "Ъ": "TB", "Ы": "HH", "Ь": "HB", "Э": "HO",
    "Ю": "HO", "Я": "OH",
    "а": "aa", "б": "oo", "в": "no", "г": "nr", "ґ": "nr", "д": "nn", "е": "ee",
    "ё": "ee", "є": "oc", "ж": "xx", "з": "no", "и": "nn", "й": "nn", "і": "ii",
    "ї": "ii", "к": "nk", "л": "nn", "м": "nn", "н": "nn", "о": "oo", "п": "nn",
    "р": "np", "с": "oc", "т": "nr", "у": "yy", "ф": "oo", "х": "xx", "ц": "nn",
    "ч": "un", "ш": "nn", "щ": "nn", "ъ": "no", "ы": "nn", "ь": "no", "э": "no",
    "ю": "no", "я": "on",
}


def git_font(rel):
    blob = subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (SOURCE_REV, rel)],
                          capture_output=True, check=True).stdout
    tmp = tempfile.NamedTemporaryFile(suffix=".otf", delete=False); tmp.write(blob); tmp.close()
    return TTFont(tmp.name, recalcTimestamp=False)


# ---------------------------------------------------------------- K2-Quellen
class Kubisch(BasePen):
    """Quadratische Segmente exakt als kubische aufzeichnen."""
    def __init__(s):
        super().__init__(None); s.rec = RecordingPen()
    def _moveTo(s, p): s.rec.moveTo(p)
    def _lineTo(s, p): s.rec.lineTo(p)
    def _curveToOne(s, a, b, c): s.rec.curveTo(a, b, c)
    def _qCurveToOne(s, a, b):
        p0 = s._getCurrentPoint()
        c1 = (p0[0] + 2 / 3 * (a[0] - p0[0]), p0[1] + 2 / 3 * (a[1] - p0[1]))
        c2 = (b[0] + 2 / 3 * (a[0] - b[0]), b[1] + 2 / 3 * (a[1] - b[1]))
        s.rec.curveTo(c1, c2, b)
    def _closePath(s): s.rec.closePath()
    def _endPath(s): s.rec.closePath()


def laufsinn(ms):
    """Die Vorlage dreht nicht einheitlich (Ы Ь б в ы ь laufen in PostScript-
    Richtung). Nach Verschachtelung richten: Fläche (gerade Tiefe) gegen den
    Uhrzeigersinn, Punze (ungerade) mit; am Klar-Master entschieden, in allen
    Mastern gleich gedreht."""
    m = ms[K2_ORTE.index(440)]; polys = [KR.polygon(c) for c in m]
    drehen = []
    for i, P in enumerate(polys):
        pr = KR.probes(P)
        tiefe = sum(1 for j, Q in enumerate(polys) if j != i and
                    sum(KR.winding(p, Q) != 0 for p in pr) * 2 > len(pr))
        if (KR.area(P) > 0) != (tiefe % 2 == 0): drehen.append(i)
    return [[R.reverse(c) if i in drehen else c for i, c in enumerate(mm)] for mm in ms]


def k2_quellen():
    fonts = [TTFont(K2 % w) for w in K2_ORTE]
    cmap = fonts[0].getBestCmap()
    cps = sorted(c for c in cmap if c >= 0x400)
    glyphen = {}
    for cp in cps:
        ms, advs = [], []
        for f in fonts:
            n = f.getBestCmap()[cp]; k = Kubisch()
            f.getGlyphSet()[n].draw(ReverseContourPen(k))      # TrueType → CFF-Laufsinn
            ms.append(R.contours(k.rec.value)); advs.append(f["hmtx"][n][0])
        ms = laufsinn(ms)
        for m in ms[1:]:
            assert [R.seg_ops(c) for c in m] == [R.seg_ops(c) for c in ms[0]], chr(cp)
        glyphen[cp] = (ms, advs)
    # Kerning der Vorlage je Master
    namen = [{n: c for c, n in f.getBestCmap().items()} for f in fonts]
    paare = {}
    for i, f in enumerate(fonts):
        for L in f["GPOS"].table.LookupList.Lookup:
            for st in L.SubTable:
                for g1, ps in zip(st.Coverage.glyphs, st.PairSet):
                    for r in ps.PairValueRecord:
                        k = (namen[i][g1], namen[i][r.SecondGlyph])
                        paare.setdefault(k, [0] * len(fonts))[i] = r.Value1.XAdvance
    return glyphen, paare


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


# ---------------------------------------------------------------- Kerning lesen
def kern_lookups(ft):
    g = ft["GPOS"].table
    return sorted({i for fr in g.FeatureList.FeatureRecord if fr.FeatureTag == "kern"
                   for i in fr.Feature.LookupListIndex})


def var_eval(ft, vf):
    """Funktion VarIdx → Wert je Master (GDEF-VarStore)."""
    vs = ft["GDEF"].table.VarStore
    reg = [(a.StartCoord, a.PeakCoord, a.EndCoord)
           for r in vs.VarRegionList.Region for a in [r.VarRegionAxis[0]]]
    def ev(idx):
        vd = vs.VarData[idx >> 16]; row = vd.Item[idx & 0xFFFF]
        return [sum(vf.scalar(reg[ri], v) * d for ri, d in zip(vd.VarRegionIndex, row))
                for v in vf.locs]
    return ev


def paare_lesen(ft, n, ev=None):
    """{(g1, g2): [Wert je Master]} aus den kern-Lookups (Lookups addieren
    sich, innerhalb eines Lookups gilt die erste passende Untertabelle)."""
    def wert(v):
        if v is None: return [0] * n
        x = getattr(v, "XAdvance", 0) or 0
        d = getattr(v, "XAdvDevice", None)
        if d is not None and ev is not None:
            return [x + e for e in ev((d.StartSize << 16) | d.EndSize)]
        return [x] * n
    gesamt = {}
    for li in kern_lookups(ft):
        L = ft["GPOS"].table.LookupList.Lookup[li]; hier = {}
        for stb in L.SubTable:
            s = stb.ExtSubTable if L.LookupType == 9 else stb
            cov = s.Coverage.glyphs
            if s.Format == 1:
                for g1, ps in zip(cov, s.PairSet):
                    for r in ps.PairValueRecord:
                        hier.setdefault((g1, r.SecondGlyph), wert(r.Value1))
            else:
                c1 = s.ClassDef1.classDefs; inv2 = {}
                for gg, k in s.ClassDef2.classDefs.items(): inv2.setdefault(k, []).append(gg)
                for g1 in cov:
                    for k2, rec in enumerate(s.Class1Record[c1.get(g1, 0)].Class2Record):
                        if k2 == 0 or not rec.Value1: continue
                        w = wert(rec.Value1)
                        if any(w):
                            for g2 in inv2.get(k2, []): hier.setdefault((g1, g2), w)
        for k, w in hier.items():
            a = gesamt.setdefault(k, [0] * n); gesamt[k] = [x + y for x, y in zip(a, w)]
    return gesamt


def kyrillisch_paare(haus, cmap, k2_paare, neu, n):
    """Alle Paare mit kyrillischer Beteiligung, je Master."""
    cyr = set(neu.values())
    rechts = {neu[cp]: cmap[ord(SEITEN[chr(cp)][1])] for cp in neu}   # Glyphe als erste
    links = {neu[cp]: cmap[ord(SEITEN[chr(cp)][0])] for cp in neu}    # Glyphe als zweite
    out = {}
    for (a, b), w in k2_paare.items():
        if any(w): out[(neu[a], neu[b])] = w
    buchstabe = {cmap[c] for c in cmap if unicodedata.category(chr(c))[0] == "L"}
    nach_erster, nach_zweiter = {}, {}
    for (a, b), w in haus.items():
        if a in cyr or b in cyr: continue
        nach_erster.setdefault(a, []).append((b, w)); nach_zweiter.setdefault(b, []).append((a, w))
    for g, ana in rechts.items():                  # Kyrillisch, dann Übriges
        for b, w in nach_erster.get(ana, []):
            if b not in buchstabe: out[(g, b)] = w
    for g, ana in links.items():                   # Übriges, dann Kyrillisch
        for a, w in nach_zweiter.get(ana, []):
            if a not in buchstabe: out[(a, g)] = w
    return {k: [int(round(x)) for x in w] for k, w in out.items() if any(round(x) for x in w)}


# ---------------------------------------------------------------- Kerning schreiben
def kerning_schreiben(ft, paare, vf=None):
    """Ein neuer Lookup im kern-Feature: Untertabelle 1 mit Kyrillisch als
    erster Glyphe, Untertabelle 2 mit Übrigem als erster Glyphe."""
    go = ft.getReverseGlyphMap(); gp = ft["GPOS"].table
    if vf is not None:
        vs = ft["GDEF"].table.VarStore
        greg = [(a.StartCoord, a.PeakCoord, a.EndCoord)
                for r in vs.VarRegionList.Region for a in [r.VarRegionAxis[0]]]
        vd = ot.VarData(); vd.VarRegionIndex = [greg.index(r) for r in vf.regions]
        vd.VarRegionCount = len(vd.VarRegionIndex); vd.Item = []; vd.ItemCount = 0
        vs.VarData.append(vd); vs.VarDataCount = len(vs.VarData); aussen = len(vs.VarData) - 1
        zeilen = {}
        def vr(vals):
            if len(set(vals)) == 1: return otl.buildValue({"XAdvance": vals[0]})
            d = R.solve(vf, list(vals)); row = tuple(int(round(x)) for x in d[1:])
            if row not in zeilen:
                vd.Item.append(list(row)); vd.ItemCount = len(vd.Item); zeilen[row] = len(vd.Item) - 1
            v = otl.buildValue({"XAdvance": int(round(d[0]))})
            v.XAdvDevice = buildVarDevTable((aussen << 16) | zeilen[row])
            return v
    else:
        def vr(vals): return otl.buildValue({"XAdvance": vals[0]})
    return go, gp, vr


def neuer_kern_lookup(ft, paare, erste_kyr, vf=None):
    go, gp, vr = kerning_schreiben(ft, paare, vf)
    p1 = {k: tuple(w) for k, w in paare.items() if k[0] in erste_kyr}
    p2 = {k: tuple(w) for k, w in paare.items() if k[0] not in erste_kyr}
    sts = [B.class_subtable(p, vr, go) for p in (p1, p2) if p]
    lk = otl.buildLookup(sts)
    gp.LookupList.Lookup.append(lk); gp.LookupList.LookupCount = len(gp.LookupList.Lookup)
    li = len(gp.LookupList.Lookup) - 1
    for fr in gp.FeatureList.FeatureRecord:
        if fr.FeatureTag == "kern":
            fr.Feature.LookupListIndex.append(li); fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
    if vf is not None:
        vd = ft["GDEF"].table.VarStore.VarData[-1]
        if hasattr(vd, "calculateNumShorts"): vd.calculateNumShorts()
    return len(p1), len(p2)


# ---------------------------------------------------------------- Tabellen
def cyrl(ft):
    for tag in ("GSUB", "GPOS"):
        sl = ft[tag].table.ScriptList
        if any(r.ScriptTag == "cyrl" for r in sl.ScriptRecord): continue
        dflt = next(r for r in sl.ScriptRecord if r.ScriptTag == "DFLT")
        r = ot.ScriptRecord(); r.ScriptTag = "cyrl"; r.Script = ot.Script()
        r.Script.DefaultLangSys = copy.deepcopy(dflt.Script.DefaultLangSys)
        r.Script.LangSysRecord = []; r.Script.LangSysCount = 0
        sl.ScriptRecord.append(r); sl.ScriptRecord.sort(key=lambda x: x.ScriptTag)
        sl.ScriptCount = len(sl.ScriptRecord)
    os2 = ft["OS/2"]
    os2.ulUnicodeRange1 |= 1 << 9            # Kyrillisch
    os2.ulCodePageRange1 |= 1 << 2           # 1251 Kyrillisch


def bump(ft):
    for rec in ft["name"].names:
        if rec.nameID in (3, 5):
            s_ = rec.toUnicode()
            if VER_NEW not in s_: rec.string = s_.replace(VER_OLD, VER_NEW, 1)
    ft["head"].fontRevision = float(VER_NEW)


def auf_achse(L, vals, v):
    k = next(k for k in range(len(L) - 1) if L[k] <= v <= L[k + 1])
    return vals[k] + (vals[k + 1] - vals[k]) * (v - L[k]) / (L[k + 1] - L[k])


# ---------------------------------------------------------------- Bau
def main():
    glyphen, k2_paare = k2_quellen()
    ft = git_font(V3.VAR); vs = B.VarSrc(ft)
    assert [round(w) for w in vs.weights] == list(K2_ORTE), vs.weights
    n = vs.n
    haus = paare_lesen(ft, n, var_eval(ft, vs.vf))
    neu = {}
    for cp, (ms, advs) in glyphen.items():
        neu[cp] = vs.add(cp, ms, advs)
    # Strich-Null
    R.write_glyph(vs.vf, ZERO, [strich_null(m) for m in vs.vf.masters(ZERO)])
    paare = kyrillisch_paare(haus, vs.cmap, k2_paare, neu, n)
    p1, p2 = neuer_kern_lookup(ft, paare, set(neu.values()), vs.vf)
    B.cpsp_add(ft, list(neu)); cyrl(ft); bump(ft)
    out = os.path.join(REPO, V3.VAR); ft.save(out); Lst.webfonts(out)
    print("Variabel: +%d Kyrillisch, Kerning %d + %d Paare, Strich-Null neu" % (len(neu), p1, p2))

    vf = TTFont(out); v2 = B.VarSrc(vf); L = v2.vf.locs
    for cut, w in CUTS.items():
        rel = V3.STAT % cut; st = git_font(rel); ss = B.StatSrc(st)
        v = (w - 440) / 250 if w < 440 else (w - 440) / 285
        def form(g):
            a = R.advances(v2.vf, g)
            return B.rnd(v2.vf.outline(g, v)), int(round(auf_achse(L, a, v)))
        sneu = {}
        for cp in glyphen:
            cs, adv = form(v2.cmap[cp]); sneu[cp] = ss.add(cp, [cs], [adv])
        cs, adv = form(ZERO)
        td = st["CFF "].cff.topDictIndex[0]; fds = td.FDArray if hasattr(td, "FDArray") else None
        SY.draw_into(st, td, fds, ZERO, lambda pen, cs=cs: B.draw(pen, cs), adv)
        shaus = paare_lesen(st, 1)
        k2s = {k: [int(round(auf_achse(L, w_, v)))] for k, w_ in k2_paare.items()}
        sp = kyrillisch_paare(shaus, ss.cmap, k2s, sneu, 1)
        q1, q2 = neuer_kern_lookup(st, sp, set(sneu.values()))
        B.cpsp_add(st, list(sneu)); cyrl(st); bump(st)
        o = os.path.join(REPO, rel); st.save(o); Lst.webfonts(o)
        print("  %-9s +%d Kyrillisch, Kerning %d + %d" % (cut, len(sneu), q1, q2))
    print("v2.9 (intern %s) geschrieben." % VER_NEW)


if __name__ == "__main__":
    main()
