#!/usr/bin/env python3
"""Kyrillisch K4: die 74 Zeichen aus K3 schräg gestellt in der Hauskursive.

Plan: docs/befunde/schriftsysteme-3.0-2026-11-26.md § Fahrplan 3.0, Etappe K4.
Befund: docs/befunde/kyrillisch-k4-2026-12-07.md
Entscheid des Inhabers 7. 12. 2026: schräg gestellt (Formen wie aufrecht,
и bleibt и, т bleibt т), keine Schreibkursive. Eine kursive Vorlage gibt es
nicht: Titillium Web [RUS by Daymarius] hat nur aufrechte Gewichte, die
Titillium Sans Pro (Quelle der Hauskursive) kein Kyrillisch.

Aus sauberem Stand: liest die Kursiv-Variable, den Kursiv-Klar-Schnitt und
die aufrechte Goetheanum Variabel (mit K3) aus git (SOURCE_REV), schreibt
dieselben Dateinamen, intern 2.99 (2.97 K3, 2.98 Strich-Null aufrecht);
zweiter Lauf bitgleich. Danach: build_office_ttf.py, webfont_adressen.py,
pack_release_zip.py.

 1 Orte. Die Kursiv-Variable hat Master bei 190 409 440 725 auf ihrer
   inneren Achse (Stammeinheiten, avar). Je Master das Hausgewicht über die
   Umkehrung von avar; dort wird die aufrechte Variable gelesen.
 2 Gewicht und Höhe. Die Hauskursive misst ihren Stamm waagrecht.
   Schräg stellen erhält waagrechte Masse, also wird jedes Zeichen vorher
   nur waagrecht verstärkt (FreeType-Emboldening, nur x, punkttreu), um den
   Unterschied der waagrecht geschnittenen I-Stämme Kursiv − aufrecht am
   selben Ort.
 3 Neigung 12° wie die Hauskursive (x + tan 12° · y).
 4 Zurichtung. Je Master und für Gross- und Kleinbuchstaben getrennt: wie
   weit die Hauskursive gegen ihre eigene aufrechte Schwester (gleich
   behandelt) breiter läuft und versetzt sitzt, gemittelt über H O E bzw.
   n o u. Um so viel werden Vorschub und Lage der kyrillischen Zeichen
   verschoben.
 5 Kerning wie K3 (Seiten-Tabelle SEITEN, Hauswert um den Randunterschied
   verschoben, Vorlage nur wo das Haus nichts sagt), aber aus dem Kerning
   der Hauskursive.
 6 Funktionen: Schrift cyrl; ccmp setzt и/И + ◌̆, е/Е + ◌̈, і/І + ◌̈
   zusammen (eigener Ligatur-Lookup, die Kursive hat keinen). cpsp hat die
   Kursive nicht, darum auch nicht für Kyrillisch.
 7 OS/2 Bit 9 und Codepage 1251, Herkunft in nameID 0, OFL.txt.

    python3 build_kyrillisch_k4.py
"""
import bisect
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.otlLib import builder as otl
import repair_variable_v28 as R
import build_v29_pro as B
import build_v29_listen as Lst
import build_kyrillisch_k3 as K3
from build_kyrillisch_k2 import Schnitt
from konturrichtung import richtung

REPO = B.REPO
SOURCE_REV = "2875eec"                 # main mit Fassung 2.98 (aufrecht) und 2.95 (Kursiv)
K3.SOURCE_REV = SOURCE_REV
K3.VER_OLD, K3.VER_NEW = "2.95", "2.99"
KVAR = "assets/fonts/goetheanum/Variable/Goetheanum-Kursiv-Variabel-v2.9.otf"
KSTAT = "assets/fonts/goetheanum/Fonts/Goetheanum-Kursiv-v2.9-Klar.otf"
UVAR = K3.VAR
NEIGUNG = math.tan(math.radians(12))
REF = {True: "HOE", False: "nou"}       # Versal?  → Vergleichszeichen


def avar_inverse(ft):
    """Innere Koordinate → Hausgewicht (wght)."""
    seg = sorted(ft["avar"].segments["wght"].items())
    ins, outs = [a for a, _ in seg], [b for _, b in seg]
    def inv(v):
        i = max(1, min(bisect.bisect_left(outs, v), len(outs) - 1))
        t = (v - outs[i - 1]) / (outs[i] - outs[i - 1])
        return R.unnorm(ins[i - 1] + t * (ins[i] - ins[i - 1]))
    return inv


def norm(w):
    return (w - 440) / 250 if w < 440 else (w - 440) / 285


def lauf(cs, y):
    s = Schnitt(None, y); B.draw(s, cs); l = s.laeufe()
    return sum(l) / len(l)


def breiter(cs, d):
    """Nur waagrecht verstärken um d je Seite (FT_Outline_EmboldenXY, y = 0).
    PostScript-Drehsinn: aussen gegen den Uhrzeigersinn."""
    if not d: return cs
    out = []
    for c in cs:
        P = R.points(c); zu = P[-1] == P[0]
        Q = P[:-1] if zu else P; n = len(Q); neu = []
        for i in range(n):
            q = Q[i]; j = k = 1                    # Nachbarn: nächster verschiedener Punkt
            while j < n and Q[(i - j) % n] == q: j += 1
            while k < n and Q[(i + k) % n] == q: k += 1
            p, r = Q[(i - j) % n], Q[(i + k) % n]
            ax, ay = q[0] - p[0], q[1] - p[1]; bx, by = r[0] - q[0], r[1] - q[1]
            la = math.hypot(ax, ay) or 1; lb = math.hypot(bx, by) or 1
            ax, ay, bx, by = ax / la, ay / la, bx / lb, by / lb
            n1, n2 = (ay, -ax), (by, -bx)          # nach aussen bei Drehsinn gegen den Uhrzeiger
            k = max(1 + n1[0] * n2[0] + n1[1] * n2[1], 0.2)
            neu.append((q[0] + d * (n1[0] + n2[0]) / k, q[1]))
        if zu: neu.append(neu[0])
        it = iter(neu)
        out.append([next(it), [(op, [next(it) for _ in ps]) for op, ps in c[1]]])
    return out


def schraeg(cs, dx=0.0):
    return R.mapc(cs, lambda p: (p[0] + NEIGUNG * p[1] + dx, p[1]))


def mitte(cs):
    b = B.ink(cs); return (b[0] + b[2]) / 2


class Aufrecht:
    """Aufrechte Goetheanum Variabel (mit K3) an beliebigem Hausgewicht."""
    def __init__(s):
        s.ft = K3.git_font(UVAR); s.vs = B.VarSrc(s.ft); s.L = s.vs.vf.locs
    def glyph(s, cp, w):
        g = s.vs.cmap[cp]; v = norm(w)
        return s.vs.vf.outline(g, v), K3.interp(s.L, R.advances(s.vs.vf, g), v)


STAMM = {True: "H", False: "n"}         # Stamm waagrecht geschnitten (y = 120)
HOEHE = {True: "H", False: "x"}         # Versal- bzw. x-Höhe


def form(cs, d, fy, dx=0.0):
    """Verstärken (nur x), Höhe angleichen, neigen, versetzen."""
    cs = R.mapc(breiter(cs, d), lambda p: (p[0], p[1] * fy))
    return schraeg(cs, dx)


def parameter(auf, kur, w, i):
    """Für Master i (Hausgewicht w), je Gross/Klein: wie die Hauskursive von
    ihrer aufrechten Schwester abweicht. Verstärkung je Seite (waagrechter
    Stamm H bzw. n), Höhenfaktor (H bzw. x), dann Versatz und Mehrbreite,
    gemittelt über H O E bzw. n o u nach gleicher Behandlung."""
    zur = {}
    for gross, refs in REF.items():
        def k(ch): return kur.out(kur.cmap[ord(ch)])[i]
        def a(ch): return auf.glyph(ord(ch), w)[0]
        d = (lauf(k(STAMM[gross]), 120) - lauf(a(STAMM[gross]), 120)) / 2
        fy = B.ink(k(HOEHE[gross]))[3] / B.ink(a(HOEHE[gross]))[3]
        dxs, dws = [], []
        for ch in refs:
            cs, adv = auf.glyph(ord(ch), w)
            cs = form(cs, d, fy); g = kur.cmap[ord(ch)]
            dxs.append(mitte(kur.out(g)[i]) - mitte(cs)); dws.append(kur.adv(g)[i] - adv)
        zur[gross] = (d, fy, sum(dxs) / len(dxs), sum(dws) / len(dws))
    return zur


def _neue_glyphe(ft, td, name):
    """Leere Glyphe mit Namen anlegen (die Kursive benennt nach AGL, nicht cid)."""
    assert name not in td.CharStrings.charStrings, name
    src = td.CharStrings[".notdef"]; src.decompile()
    cs = type(src)(program=list(src.program), private=src.private, globalSubrs=src.globalSubrs)
    td.CharStrings.charStringsIndex.append(cs)
    td.CharStrings.charStrings[name] = len(td.CharStrings.charStringsIndex) - 1
    td.charset.append(name)


class KVar(B.VarSrc):
    def add(s, cp, masters, advs):
        ft = s.ft; td = ft["CFF2"].cff.topDictIndex[0]; name = "uni%04X" % cp
        _neue_glyphe(ft, td, name)
        if getattr(td, "FDSelect", None) is not None: td.FDSelect.append(0)
        ft.setGlyphOrder(list(td.charset))
        di = s.vf.locs.index(0.0); b = B.ink(masters[di])
        ft["hmtx"].metrics[name] = (advs[di], int(round(b[0])) if b else 0)
        R.set_advances(s.vf, name, advs); R.write_glyph(s.vf, name, masters)
        s.vf.fixed[name] = masters; s.map(cp, name)
        return name


class KStat(B.StatSrc):
    def add(s, cp, masters, advs):
        st = s.ft; td = st["CFF "].cff.topDictIndex[0]; name = "uni%04X" % cp
        _neue_glyphe(st, td, name)
        fds = td.FDArray if hasattr(td, "FDArray") else None
        if fds is not None: td.FDSelect.append(td.FDSelect[st.getGlyphID(st.getBestCmap()[0x48])])
        st["hmtx"].metrics[name] = (advs[0], 0)
        st.setGlyphOrder(list(td.charset))
        B.SY.draw_into(st, td, fds, name, lambda pen: B.draw(pen, masters[0]), advs[0])
        s.cache[name] = [B.rnd(masters[0])]; s.gs = st.getGlyphSet(); s.map(cp, name)
        return name


def ccmp_ligaturen(ft, namen):
    """Eigener Ligatur-Lookup im ccmp (die Kursive hat nur Kontext und Zerlegung)."""
    gsub = ft["GSUB"].table; cm = ft.getBestCmap(); lig = {}
    for (base, mark), ziel in K3.CCMP.items():
        if mark in cm: lig[(cm[ord(base)], cm[mark])] = cm[ord(ziel)]
    lk = otl.buildLookup([otl.buildLigatureSubstSubtable(lig)])
    gsub.LookupList.Lookup.append(lk); gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
    li = len(gsub.LookupList.Lookup) - 1
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag == "ccmp":
            fr.Feature.LookupListIndex.append(li); fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
    return len(lig)


def eintragen(ft, src, glyphen, vorlage, locs):
    namen = {}
    for cp in sorted(glyphen):
        ms, advs = glyphen[cp]
        namen[cp] = src.add(cp, ms, advs)
    paare, nv = K3.kyrillisch_paare(ft, src, locs, namen, vorlage)
    K3.kerning_schreiben(ft, src, paare)
    K3.schrift_cyrl(ft); nc = ccmp_ligaturen(ft, namen)
    K3.os2_bits(ft); K3.herkunft(ft); K3.bump(ft)
    return len(paare), nv, nc


OFL_ALT = "tools/goetheanum-fontfix/build_kyrillisch_k2.py and build_kyrillisch_k3.py."
OFL_NEU = ("tools/goetheanum-fontfix/build_kyrillisch_k2.py and build_kyrillisch_k3.py;\n"
           "the italic (Goetheanum Kursiv, since 2.99) slants them by 12 degrees:\n"
           "build_kyrillisch_k4.py.")


def ofl():
    pfad = os.path.join(REPO, "assets/fonts/goetheanum/OFL.txt")
    t = open(pfad, encoding="utf-8").read()
    if OFL_NEU in t: return
    assert OFL_ALT in t, "OFL.txt: K3-Absatz nicht gefunden"
    open(pfad, "w", encoding="utf-8").write(t.replace(OFL_ALT, OFL_NEU))


def main():
    auf = Aufrecht()
    ft = K3.git_font(KVAR); kur = KVar(ft)
    assert not any(0x400 <= cp < 0x530 for cp in kur.cmap), "Kyrillisch schon da"
    inv = avar_inverse(ft); orte = [inv(v) for v in kur.vf.locs]
    cps = sorted(cp for cp in auf.vs.cmap if 0x400 <= cp < 0x530)
    assert len(cps) == 74 and set(K3.SEITEN) == {chr(c) for c in cps}
    glyphen = {cp: ([], []) for cp in cps}
    for i, w in enumerate(orte):
        zur = parameter(auf, kur, w, i)
        print("  Master %3.0f: %s" % (w, " · ".join(
            "%s Stamm %+.1f Höhe ×%.3f Versatz %+.0f Breite %+.0f" % ("Versal" if g else "klein", 2 * z[0], *z[1:])
            for g, z in zur.items())))
        for cp in cps:
            d, fy, dx, dw = zur[chr(cp).isupper()]
            cs, adv = auf.glyph(cp, w)
            glyphen[cp][0].append(B.rnd(form(cs, d, fy, dx)))
            glyphen[cp][1].append(int(round(adv + dw)))
    bad = [chr(cp) for cp in cps for m in glyphen[cp][0] if richtung(m)]
    assert not bad, "Drehsinn: %s" % " ".join(sorted(set(bad)))
    vorlage = K3.vorlage_kerning()
    n, nv, nc = eintragen(ft, kur, glyphen, vorlage, kur.vf.locs)
    out = os.path.join(REPO, KVAR); ft.save(out)
    print("Kursiv Variabel: +%d Zeichen (Master %s), %d Kernpaare (%d aus der Vorlage), ccmp +%d"
          % (len(cps), [round(w) for w in orte], n, nv, nc))

    vf = TTFont(out); vs2 = B.VarSrc(vf); di = vs2.vf.locs.index(0.0)
    st = K3.git_font(KSTAT); ss = KStat(st)
    g1 = {cp: ([B.rnd(vs2.vf.outline(vs2.cmap[cp], 0.0))],
               [int(round(R.advances(vs2.vf, vs2.cmap[cp])[di]))]) for cp in cps}
    n, nv, nc = eintragen(st, ss, g1, vorlage, [0.0])
    out = os.path.join(REPO, KSTAT); st.save(out); Lst.webfonts(out)
    print("  Kursiv Klar: +%d Zeichen, %d Kernpaare (%d aus der Vorlage), ccmp +%d" % (len(cps), n, nv, nc))
    ofl()
    print("Kursiv v2.9 (intern %s) geschrieben, OFL.txt ergänzt." % K3.VER_NEW)


if __name__ == "__main__":
    main()
