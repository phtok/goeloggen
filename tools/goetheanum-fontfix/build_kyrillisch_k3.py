#!/usr/bin/env python3
"""Kyrillisch K3: die 74 Zeichen aus K2 in die Hausschrift einbauen.

Plan: docs/befunde/schriftsysteme-3.0-2026-11-26.md § Fahrplan 3.0, Etappe K3.
Befund: docs/befunde/kyrillisch-k3-2026-12-07.md
Quellen: sources/kyrillisch-3.0/GoetheanumKyrillischK2-Master-*.ttf (K2,
abgenommen 7. 12. 2026), an den sechs Master-Orten der Goetheanum Variabel.

Aus sauberem Stand: liest Variable und die fünf statischen Schnitte aus git
(SOURCE_REV, Fassung 2.94), schreibt dieselben Dateinamen, intern 2.97
(2.95 trägt die Kursive, 2.96 der verworfene Pfeil-Entwurf); zweiter Lauf
bitgleich. Danach: build_office_ttf.py, webfont_adressen.py.

 1 Konturen. Die quadratischen K2-Master werden exakt kubisch (jedes
   quadratische Teilsegment als Bézier dritten Grades, keine Näherung) und
   für PostScript umgekehrt gedreht (aussen gegen den Uhrzeigersinn; Ы Ь б в
   ы ь laufen schon in der Vorlage verkehrt und werden darum nicht gedreht,
   geprüft mit konturrichtung.py). Gleiche
   Punktstruktur in allen sechs Mastern, also ohne Umweg in die CFF2-Blends.
   Die statischen Schnitte nehmen ihre Form aus der neuen Variable an ihrem
   Ort (wie seit 2.94).
 2 Kerning. Ein eigener Lookup für jedes Paar mit einem kyrillischen
   Zeichen; die Hauslookups bleiben unberührt (ihre Klassen kennen die neuen
   Zeichen nicht, darum addiert sich nichts).
   - Jede Seite eines kyrillischen Zeichens kernt wie die formgleiche Seite
     eines lateinischen (SEITEN, z. B. Г links wie E, rechts wie T), gegen
     Grundlatein, Ziffern, Satzzeichen (mit ihren case- und Ziffernformen)
     und Kyrillisch; Werte je Master aus dem
     Hauskerning, verschoben um den Unterschied der Seitenränder (die
     Vorlage richtet meist 4 bis 10 Einheiten weiter zu). Über 12 Einheiten
     liegt es an der Form (Unterlänge von Д Ц Щ, Punkte von ї, Sporn von а,
     Arm von У): dort gilt der Hauswert unverändert. Das Vorzeichen kippt nie.
   - Wo das Haus nichts sagt (Seiten ohne lateinisches Vorbild: Д З Э Я ч …),
     gilt das Paar der Vorlage: Median ihrer vier Gewichte, fest. Die
     Vorlage kernt je Gewicht sprunghaft, nach Flüstern extrapoliert (K2)
     ergab das Ге −128.
 3 Funktionen. Schrift cyrl in GSUB und GPOS (wie DFLT); ccmp setzt
   и/И + ◌̆ zu й/Й, е/Е + ◌̈ zu ё/Ё, і/І + ◌̈ zu ї/Ї (zerlegter Text); cpsp
   sperrt die kyrillischen Versalien wie die lateinischen.
 4 OS/2: Unicode-Bereich Kyrillisch (Bit 9) und Codepage 1251 (Bit 2), damit
   Word und PowerPoint die Schrift für Russisch und Ukrainisch anbieten.
 5 Herkunft: Copyright (nameID 0) und OFL.txt nennen Titillium Web [RUS by
   Daymarius]. Die Begleitschrift ‹Goetheanum Kyrillisch› entfällt
   (build_begleitschriften.py baut sie nicht mehr, die Installer räumen sie ab).

    python3 build_kyrillisch_k3.py
"""
import collections
import os
import sys
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.pens.basePen import BasePen
from fontTools.otlLib import builder as otl
from fontTools.otlLib.optimize.gpos import compact_lookup
import repair_variable_v28 as R
from konturrichtung import richtung
import build_v29_pro as B
import build_v29_listen as Lst

REPO = B.REPO
SOURCE_REV = "462b391"                 # main mit Fassung 2.94 (Text), 7. 12. 2026
VER_OLD, VER_NEW = "2.94", "2.97"
VAR = "assets/fonts/goetheanum/Variable/Goetheanum-Variabel-v2.9.otf"
STAT = "assets/fonts/goetheanum/Fonts/Goetheanum-Schrift-v2.9-%s.otf"
CUTS = {"Leise": 265, "Ruhig": 350, "Klar": 440, "Deutlich": 580, "Laut": 680}
K2 = os.path.join(HERE, "sources/kyrillisch-3.0/GoetheanumKyrillischK2-Master-%d.ttf")

# Seiten: Zeichen → (linke Seite wie, rechte Seite wie); None = kernt nicht.
# Die linke Seite zählt, wenn das Zeichen als zweites im Paar steht.
SEITEN = {
    "А": "AA", "Б": "EB", "В": "BB", "Г": "ET", "Ґ": "ET", "Д": (None, "H"),
    "Е": "EE", "Ё": "EE", "Є": "CC", "Ж": "XK", "З": (None, "B"), "И": "HH",
    "Й": "HH", "І": "II", "Ї": "II", "К": "HK", "Л": "AH", "М": "MM", "Н": "HH",
    "О": "OO", "П": "HH", "Р": "PP", "С": "CC", "Т": "TT", "У": "YY", "Ф": "OO",
    "Х": "XX", "Ц": "HH", "Ч": "HH", "Ш": "HH", "Щ": "HH", "Ъ": "TB", "Ы": "HH",
    "Ь": "HB", "Э": (None, "O"), "Ю": "HO", "Я": (None, "H"),
    "а": "aa", "б": "ob", "в": "nb", "г": "nr", "ґ": "nr", "д": (None, "n"),
    "е": "ee", "ё": "ee", "є": "cc", "ж": "xk", "з": (None, "o"), "и": "nn",
    "й": "nn", "і": "ii", "ї": "ii", "к": "nk", "л": "on", "м": "nn", "н": "nn",
    "о": "oo", "п": "nn", "р": "pp", "с": "cc", "т": "vv", "у": "yy", "ф": "oo",
    "х": "xx", "ц": "nn", "ч": (None, "n"), "ш": "nn", "щ": "nn", "ъ": "vb",
    "ы": "nn", "ь": "nb", "э": (None, "o"), "ю": "no", "я": (None, "n"),
}
CCMP = {("И", 0x306): "Й", ("и", 0x306): "й", ("Е", 0x308): "Ё",
        ("е", 0x308): "ё", ("І", 0x308): "Ї", ("і", 0x308): "ї"}


def git_font(rel):
    blob = subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (SOURCE_REV, rel)],
                          capture_output=True, check=True).stdout
    tmp = tempfile.NamedTemporaryFile(suffix=".otf", delete=False); tmp.write(blob); tmp.close()
    return TTFont(tmp.name, recalcTimestamp=False)


# ---------------------------------------------------------------- Konturen
class Kubisch(BasePen):
    """Zeichnet quadratisch, liefert kubisch: BasePen hebt jedes quadratische
    Teilsegment exakt auf den dritten Grad."""
    def __init__(s):
        super().__init__(None); s.rec = []
    def _moveTo(s, p): s.rec.append(("moveTo", (p,)))
    def _lineTo(s, p): s.rec.append(("lineTo", (p,)))
    def _curveToOne(s, a, b, p): s.rec.append(("curveTo", (a, b, p)))
    def _closePath(s): s.rec.append(("closePath", ()))


def k2_master(w):
    """{Codepoint: (Konturen kubisch, PostScript-Drehsinn, Vorschub)}."""
    ft = TTFont(K2 % w); gs = ft.getGlyphSet(); cm = ft.getBestCmap()
    glyphen = {}
    for cp, n in cm.items():
        if cp < 0x400: continue
        pen = Kubisch(); gs[n].draw(pen)
        cs = [R.reverse(c) for c in R.contours(pen.rec)]
        glyphen[cp] = (cs, ft["hmtx"][n][0])
    return glyphen, None


# ---------------------------------------------------------------- Kerning lesen
def wert_leser(ft, locs):
    """ValueRecord → Werte je Ort (locs: normierte Orte; statisch: [0])."""
    store = ft["GDEF"].table.VarStore if "GDEF" in ft and getattr(ft["GDEF"].table, "VarStore", None) else None
    if store is None:
        return lambda v: (getattr(v, "XAdvance", 0) or 0 if v else 0,) * len(locs)
    regs = [[(a.StartCoord, a.PeakCoord, a.EndCoord) for a in r.VarRegionAxis][0]
            for r in store.VarRegionList.Region]
    sc = [[R.VF.scalar(r, v) for r in regs] for v in locs]
    def lies(v):
        if not v: return (0,) * len(locs)
        x = getattr(v, "XAdvance", 0) or 0
        d = getattr(v, "XAdvDevice", None)
        if d is None or d.DeltaFormat != 0x8000: return (x,) * len(locs)
        vd = store.VarData[d.StartSize]; row = vd.Item[d.EndSize]
        return tuple(x + sum(s[ri] * dv for ri, dv in zip(vd.VarRegionIndex, row)) for s in sc)
    return lies


def hauskerning(ft, locs):
    """Alle Paare des kern-Features, Werte je Ort, über die Lookups summiert."""
    gp = ft["GPOS"].table; lies = wert_leser(ft, locs)
    lis = sorted({i for fr in gp.FeatureList.FeatureRecord if fr.FeatureTag == "kern"
                  for i in fr.Feature.LookupListIndex})
    summe = collections.defaultdict(lambda: (0,) * len(locs))
    for li in lis:
        L = gp.LookupList.Lookup[li]; hier = {}
        for stb in L.SubTable:
            s = stb.ExtSubTable if L.LookupType == 9 else stb
            cov = s.Coverage.glyphs
            if s.Format == 1:
                for g1, ps in zip(cov, s.PairSet):
                    for r in ps.PairValueRecord:
                        hier.setdefault((g1, r.SecondGlyph), lies(r.Value1))
            else:
                c1 = s.ClassDef1.classDefs; inv2 = collections.defaultdict(list)
                for gg, c in s.ClassDef2.classDefs.items(): inv2[c].append(gg)
                for g1 in cov:
                    for k2, rec in enumerate(s.Class1Record[c1.get(g1, 0)].Class2Record):
                        if k2 == 0: continue
                        v = lies(rec.Value1)
                        for g2 in inv2.get(k2, []): hier.setdefault((g1, g2), v)
        for k, v in hier.items():
            summe[k] = tuple(a + b for a, b in zip(summe[k], v))
    return {k: v for k, v in summe.items() if any(round(x) for x in v)}


def interp(locs, vals, v):
    """Stückweise linear zwischen den Mastern (wie die Regionen der Variable)."""
    for i in range(len(locs) - 1):
        if locs[i] <= v <= locs[i + 1]:
            t = (v - locs[i]) / (locs[i + 1] - locs[i])
            return vals[i] + t * (vals[i + 1] - vals[i])
    raise ValueError(v)


def raender(src, g):
    """(linker, rechter Rand) je Ort."""
    out = []
    for cs, adv in zip(src.out(g), src.adv(g)):
        b = B.ink(cs); out.append((b[0], adv - b[2]))
    return out


RAND_MAX = 12      # grösserer Randunterschied = andere Form (Unterlänge, Akzent, Sporn)


def klein(d):
    """Randunterschied nur ausgleichen, wo er aus der weiteren Zurichtung
    kommt (meist 4 bis 10 Einheiten); sonst zählt die Form, nicht der Rand."""
    return d if abs(d) <= RAND_MAX else 0


def ausgleich(v, k):
    """Hauswert v um den Randunterschied k verschieben, ohne das Vorzeichen zu
    kippen: ein Paar, das im Haus enger steht, steht nie weiter als ohne."""
    w = v + k
    return min(w, 0) if v < 0 else max(w, 0)


PARTNER_FEATS = ("case", "lnum", "onum", "pnum", "tnum", "zero")


def partner(ft):
    """Hausglyphen, die neben Kyrillisch stehen: Grundlatein, alles ausser
    Buchstaben (Ziffern, Satzzeichen, Zeichen) und deren Varianten aus case
    und den Ziffern-Features. Ohne Akzentbuchstaben und Kapitälchen: neben
    Kyrillisch selten, aber je eine eigene Zeile im Lookup (Dateigrösse)."""
    import unicodedata
    out = set()
    for cp, g in ft.getBestCmap().items():
        if 0x400 <= cp < 0x530: continue
        if cp < 0x80 or not unicodedata.category(chr(cp)).startswith("L"): out.add(g)
    gsub = ft["GSUB"].table
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag not in PARTNER_FEATS: continue
        for li in fr.Feature.LookupListIndex:
            L = gsub.LookupList.Lookup[li]
            for st in L.SubTable:
                st = st.ExtSubTable if L.LookupType == 7 else st
                for a, b in getattr(st, "mapping", {}).items():
                    if a in out: out.add(b)
    return out


def kyrillisch_paare(ft, src, locs, namen, vorlage):
    """Paare mit kyrillischem Zeichen, Werte je Ort (ganzzahlig).
    namen: {Codepoint: Glyphe}; vorlage: {(cp, cp): Wert} (fest).
    Rückgabe: Paare, Anzahl aus der Vorlage."""
    cm = ft.getBestCmap(); haus = hauskerning(ft, locs); n = len(locs)
    zeilen = collections.defaultdict(dict); spalten = collections.defaultdict(dict)
    for (a, b), v in haus.items():
        zeilen[a][b] = v; spalten[b][a] = v
    seite, rand = {}, {}
    for ch, (l, r) in SEITEN.items():
        g = namen[ord(ch)]; L_, R_ = (cm[ord(l)] if l else None, cm[ord(r)] if r else None)
        seite[g] = (L_, R_); eigen = raender(src, g)
        # Randunterschied Vorbild − Kyrillisch je Ort, links und rechts
        rand[g] = ([klein(raender(src, L_)[i][0] - eigen[i][0]) for i in range(n)] if L_ else None,
                   [klein(raender(src, R_)[i][1] - eigen[i][1]) for i in range(n)] if R_ else None)
    kyr = set(seite); mit = partner(ft)
    def wert(v, *ks):
        return tuple(ausgleich(v[i], sum(k[i] for k in ks)) for i in range(n))
    paare = {}
    for g, (l, r) in seite.items():
        if r:                                    # kyrillisch zuerst, Haus danach
            for h, v in zeilen.get(r, {}).items():
                if h in mit: paare[(g, h)] = wert(v, rand[g][1])
        if l:                                    # Haus zuerst, kyrillisch danach
            for h, v in spalten.get(l, {}).items():
                if h in mit: paare[(h, g)] = wert(v, rand[g][0])
    for a, (_, r) in seite.items():              # kyrillisch gegen kyrillisch
        for b, (l, _) in seite.items():
            if r and l and (r, l) in haus:
                paare[(a, b)] = wert(haus[(r, l)], rand[a][1], rand[b][0])
    out = {k: tuple(B.quant(x) for x in v) for k, v in paare.items()}   # Raster 4 wie das Haus
    out = {k: v for k, v in out.items() if any(v)}
    nv = 0                                       # Vorlage nur, wo das Haus nichts sagt
    for (a, b), v in vorlage.items():
        k = (namen[a], namen[b])
        if k not in out and v:
            out[k] = (B.quant(v),) * n; nv += 1
    return out, nv


def vorlage_kerning():
    """Kyrillische Paare der Vorlage: Median der vier Titillium-RUS-Gewichte
    (fehlt ein Paar, zählt 0), fest über die Achse. Die Vorlage kernt je
    Gewicht sprunghaft (Ул −40 −80 −70 −50); gemischt und nach Flüstern
    extrapoliert wie in K2 ergab das Ге −128 und Ул +24."""
    import statistics
    from build_kyrillisch_k2 import kernpaare, VORLAGE, GEWICHTE
    je = []
    for w in GEWICHTE:
        f = TTFont(VORLAGE % w); cm = f.getBestCmap()
        inv = {n: c for c, n in cm.items()}
        k = kernpaare(f, [cm[c] for c in cm if 0x400 <= c < 0x530])
        je.append({(inv[a], inv[b]): v for (a, b), v in k.items()})
    alle = set().union(*je)
    return {p: statistics.median(d.get(p, 0) for d in je) for p in alle}


def kerning_schreiben(ft, src, paare):
    """Eigener Lookup im kern-Feature; Variable: Deltas in den GDEF-VarStore."""
    gp = ft["GPOS"].table; go = ft.getReverseGlyphMap()
    if src.n > 1:
        vf = src.vf; store = ft["GDEF"].table.VarStore
        regs = [tuple([(a.StartCoord, a.PeakCoord, a.EndCoord) for a in r.VarRegionAxis][0])
                for r in store.VarRegionList.Region]
        assert sorted(regs) == sorted(vf.regions), "GDEF-Regionen weichen von CFF2 ab"
        vd = ot.VarData(); vd.VarRegionIndex = [regs.index(r) for r in vf.regions]
        vd.VarRegionCount = len(vd.VarRegionIndex); vd.Item = []; zeile = {}
        outer = len(store.VarData)
        def vr(vals):
            if len(set(vals)) == 1: return otl.buildValue({"XAdvance": vals[0]})
            d = R.solve(vf, list(vals))
            row = tuple(int(round(x)) for x in d[1:])
            if row not in zeile:
                zeile[row] = len(vd.Item); vd.Item.append(list(row))
            v = otl.buildValue({"XAdvance": int(round(d[0]))})
            dev = ot.Device(); dev.StartSize, dev.EndSize, dev.DeltaFormat = outer, zeile[row], 0x8000
            v.XAdvDevice = dev
            return v
    else:
        def vr(vals): return otl.buildValue({"XAdvance": vals[0]})
    lk = otl.buildLookup([B.class_subtable(paare, vr, go)])
    if src.n > 1:
        vd.ItemCount = len(vd.Item); vd.calculateNumShorts()
        store.VarData.append(vd); store.VarDataCount = len(store.VarData)
    gp.LookupList.Lookup.append(lk); gp.LookupList.LookupCount = len(gp.LookupList.Lookup)
    li = len(gp.LookupList.Lookup) - 1
    for fr in gp.FeatureList.FeatureRecord:
        if fr.FeatureTag == "kern":
            fr.Feature.LookupListIndex.append(li); fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
    compact_lookup(ft, 5, lk)


# ---------------------------------------------------------------- Funktionen
def schrift_cyrl(ft):
    for tag in ("GSUB", "GPOS"):
        sl = ft[tag].table.ScriptList
        if any(s.ScriptTag == "cyrl" for s in sl.ScriptRecord): continue
        dflt = next(s for s in sl.ScriptRecord if s.ScriptTag == "DFLT").Script.DefaultLangSys
        ls = ot.LangSys(); ls.LookupOrder = None; ls.ReqFeatureIndex = dflt.ReqFeatureIndex
        ls.FeatureIndex = list(dflt.FeatureIndex); ls.FeatureCount = len(ls.FeatureIndex)
        sc = ot.Script(); sc.DefaultLangSys = ls; sc.LangSysRecord = []; sc.LangSysCount = 0
        rec = ot.ScriptRecord(); rec.ScriptTag = "cyrl"; rec.Script = sc
        sl.ScriptRecord.append(rec); sl.ScriptRecord.sort(key=lambda r: r.ScriptTag)
        sl.ScriptCount = len(sl.ScriptRecord)


def ccmp_ergaenzen(ft):
    gsub = ft["GSUB"].table; cm = ft.getBestCmap(); n = 0
    lis = [i for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == "ccmp"
           for i in fr.Feature.LookupListIndex]
    L = gsub.LookupList.Lookup[lis[0]]
    st = L.SubTable[0].ExtSubTable if L.LookupType == 7 else L.SubTable[0]
    assert hasattr(st, "ligatures"), "ccmp ohne Ligaturen"
    for (base, mark), ziel in CCMP.items():
        b, m, z = cm[ord(base)], cm[mark], cm[ord(ziel)]
        liste = st.ligatures.setdefault(b, [])
        if any(l.Component == [m] for l in liste): continue
        lig = ot.Ligature(); lig.LigGlyph = z; lig.Component = [m]; lig.CompCount = 2
        liste.append(lig); n += 1
    return n


def os2_bits(ft):
    os2 = ft["OS/2"]
    os2.ulUnicodeRange1 |= 1 << 9                # Kyrillisch
    os2.ulCodePageRange1 |= 1 << 2               # 1251


HERKUNFT = ("Cyrillic based on Titillium Web [RUS by Daymarius], Copyright (c) 2009-2011 "
            "by Accademia di Belle Arti di Urbino and students of MA course of Visual design.")
OFL_KYR = """===========================================================================
ORIGINAL VERSION — Titillium Web [RUS by Daymarius] (Cyrillic, since 2.97)
===========================================================================

Copyright (c) 2009-2011 by Accademia di Belle Arti di Urbino and students of
MA course of Visual design. Some rights reserved. Cyrillic extension by
Daymarius. No Reserved Font Name.

The Cyrillic letters of the Goetheanum Schriften (U+0401–U+0491, 74
characters) are a Modified Version of Titillium Web [RUS by Daymarius]: one
point structure for all weights, masters on the Goetheanum weight axis,
kerning from the Goetheanum fonts. Build:
tools/goetheanum-fontfix/build_kyrillisch_k2.py and build_kyrillisch_k3.py.

"""


def herkunft(ft):
    """Copyright (nameID 0) um die kyrillische Vorlage ergänzen."""
    for rec in ft["name"].names:
        if rec.nameID == 0:
            s_ = rec.toUnicode()
            if "Daymarius" not in s_: rec.string = s_ + " " + HERKUNFT


def ofl_ergaenzen():
    pfad = os.path.join(REPO, "assets/fonts/goetheanum/OFL.txt")
    text = open(pfad, encoding="utf-8").read()
    if "Daymarius" in text: return
    i = text.index("This Font Software is licensed under the SIL Open Font License")
    open(pfad, "w", encoding="utf-8").write(text[:i] + OFL_KYR + text[i:])


def bump(ft):
    for rec in ft["name"].names:
        if rec.nameID in (3, 5):
            s_ = rec.toUnicode()
            if VER_NEW not in s_: rec.string = s_.replace(VER_OLD, VER_NEW, 1)
    ft["head"].fontRevision = float(VER_NEW)


def eintragen(ft, src, glyphen, kernvorlage, locs):
    """Glyphen (je Codepoint: Master-Konturen, Vorschübe) einsetzen, dann
    Kerning, Funktionen, Bits, Version."""
    namen = {}
    for cp in sorted(glyphen):
        ms, advs = glyphen[cp]
        namen[cp] = src.add(cp, ms, advs)
    paare, nv = kyrillisch_paare(ft, src, locs, namen, kernvorlage)
    kerning_schreiben(ft, src, paare)
    schrift_cyrl(ft); n_ccmp = ccmp_ergaenzen(ft)
    B.cpsp_add(ft, sorted(glyphen))
    os2_bits(ft); herkunft(ft); bump(ft)
    return len(paare), nv, n_ccmp


def main():
    ft = git_font(VAR); vs = B.VarSrc(ft)
    assert not any(0x400 <= cp < 0x530 for cp in vs.cmap), "Kyrillisch schon da"
    orte = [int(round(R.unnorm(v))) for v in vs.vf.locs]
    master = [k2_master(w) for w in orte]
    cps = sorted(master[0][0])
    assert len(cps) == 74 and set(SEITEN) == {chr(c) for c in cps}
    glyphen = {cp: ([m[0][cp][0] for m in master], [m[0][cp][1] for m in master]) for cp in cps}
    gedreht = []
    for cp in cps:                              # Vorlage teils ganz verkehrt gedreht
        ms = glyphen[cp][0]; k = richtung(ms[orte.index(440)])
        if k:
            gedreht.append(chr(cp))
            glyphen[cp] = ([[R.reverse(c) if i in k else c for i, c in enumerate(m)] for m in ms],
                           glyphen[cp][1])
    assert all(not richtung(m) for cp in cps for m in glyphen[cp][0]), "Drehsinn uneinheitlich"
    vorlage = vorlage_kerning()
    n, nv, nc = eintragen(ft, vs, glyphen, vorlage, vs.vf.locs)
    out = os.path.join(REPO, VAR); ft.save(out); Lst.webfonts(out)
    print("Variabel: +%d Zeichen (Master %s), %d Kernpaare (%d aus der Vorlage), ccmp +%d"
          % (len(cps), orte, n, nv, nc))
    print("  Drehsinn der Vorlage berichtigt:", " ".join(gedreht) or "–")

    vf = TTFont(out); vs2 = B.VarSrc(vf); L = vs2.vf.locs
    for cut, w in CUTS.items():
        rel = STAT % cut; st = git_font(rel); ss = B.StatSrc(st)
        v = (w - 440) / 250 if w < 440 else (w - 440) / 285
        g1 = {}
        for cp in cps:
            g = vs2.cmap[cp]
            cs = B.rnd(vs2.vf.outline(g, v))
            adv = int(round(interp(L, R.advances(vs2.vf, g), v)))
            g1[cp] = ([cs], [adv])
        n, nv, nc = eintragen(st, ss, g1, vorlage, [0.0])
        out = os.path.join(REPO, rel); st.save(out); Lst.webfonts(out)
        print("  %-9s +%d Zeichen, %d Kernpaare (%d aus der Vorlage), ccmp +%d" % (cut, len(cps), n, nv, nc))
    ofl_ergaenzen()
    print("v2.9 (intern %s) geschrieben, OFL.txt ergänzt." % VER_NEW)


if __name__ == "__main__":
    main()
