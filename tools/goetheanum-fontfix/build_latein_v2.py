#!/usr/bin/env python3
"""Latein V2b: Vietnamesisch, Pinyin, Westafrika in die Hausschrift einbauen.

Plan: docs/befunde/latein-erweiterung-2026-12-08.md § Plan V2, Etappe V2b.
Befund: docs/befunde/latein-v2b-2026-12-09.md
Formen: entwurf_latein_v2a.py (V2a, abgenommen 8./9. 12. 2026), mit den dort
gesetzten Schaltern; dieses Skript rechnet sie an den Master-Orten.

Aus sauberem Stand: liest Variable, die fünf statischen Schnitte und die
Kursive (Variable und Klar) aus git (SOURCE_REV, Fassung 3.0 nach Q1b),
schreibt dieselben Dateinamen; Version bleibt 3.0; zweiter Lauf bitgleich.
Danach: build_office_ttf.py, webfont_adressen.py, pack_release_zip.py.

 1 Master. Die Formen des Entwurfs an den sechs Master-Orten der Variable
   (190 335 420 440 600 725) und den vier der Kursive (190 409 440 725,
   über avar), Überlappungen nicht vereinigt: gleiche Punktstruktur in allen
   Mastern. Wo der Entwurf Boolesch schneidet (Horn, Haken von ɖ), wechselt
   die Struktur mit dem Gewicht; dort nimmt der Bau die Knotenfolge aus der
   Noto-Kontur selbst (in Noto über alle Gewichte gleich) und legt den Fuss
   mit Linien in die Wand bzw. den Stamm des Hausbuchstabens. Sichtbar bleibt die
   abgenommene Form; die Naht liegt in der Tinte.
 2 Statische Schnitte (und Kursiv Klar) nehmen die Form aus der neuen
   Variable an ihrem Ort und vereinigen die Überlappungen (pathops).
 3 Kapitälchen (nur aufrecht; die Kursive hat keine): jedes neue Gemeine
   als .sc, gebaut wie sein Versal über den Kapitälchen des Hauses (Akzente
   aus á.sc â.sc …), in smcp und c2sc.
 4 Kombinierende Zeichen ◌̉ (U+0309) und ◌̛ (U+031B), ohne Vorschub, so
   gesetzt wie in ả und ơ. ʻ (U+02BB) ist die Glyphe von ‘.
 5 Kerning: jede neue Glyphe tritt in jeder Klasse und jedem Paar des
   kern-Features dort ein, wo ihr Grundbuchstabe steht (ấ wie â, ǘ wie ü,
   ẹ́ wie ẹ); die Hornseite rechts kernt nicht, ebenso die Hakenseite von ɖ Ƒ
   und die offene Seite von ɔ Ɔ. Versalien in cpsp.
 6 ccmp setzt zerlegte Eingabe (o + ◌̛ + ◌́, ô + ◌́ …) zu den neuen Zeichen
   zusammen, in der Kursive auch nach ihren Kontext-Ersetzungen (ı, .case).
 7 Versal-Stapel verdichtet (Entwurf: STAPEL_DICHT), alles unter winAscent
   1114; der Bau bricht ab, wenn eine Glyphe darüber steht.
 8 OS/2: Codepage 1258 (Vietnamesisch), Unicode-Bereiche Latein-Erweitert-B,
   IPA, kombinierende Zeichen. Herkunft Noto Sans in nameID 0 und OFL.txt.

    python3 build_latein_v2.py
"""
import copy
import itertools
import math
import os
import sys
import unicodedata as ud

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pathops
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.pens.recordingPen import RecordingPen
from fontTools.varLib.instancer import instantiateVariableFont
import entwurf_latein_v2a as E
import repair_variable_v28 as R
import build_v29_pro as B
import build_v29_listen as Lst
import build_kyrillisch_k3 as K3
import build_kyrillisch_k4 as K4
from konturrichtung import richtung

REPO = B.REPO
SOURCE_REV = "bc15499"                 # main mit Fassung 3.0 nach Q1b (#841), vor V2b
K3.SOURCE_REV = SOURCE_REV
VAR = "assets/fonts/goetheanum/Variable/Goetheanum-Variabel-v3.0.otf"
STAT = "assets/fonts/goetheanum/Fonts/Goetheanum-Schrift-v3.0-%s.otf"
KVAR = "assets/fonts/goetheanum/Variable/Goetheanum-Kursiv-Variabel-v3.0.otf"
KSTAT = "assets/fonts/goetheanum/Fonts/Goetheanum-Kursiv-v3.0-Klar.otf"
CUTS = K3.CUTS

KANDIDATEN = E.VIET + E.PINYIN + E.AFRIKA     # Vietnamesisch-Block: ạ ẹ ẽ … hat das Haus schon
NEU, KLEIN = [], []                            # die fehlenden, je Schrift; main() setzt sie
MARKEN = (E.HOOK, E.HORN)
OKINA, QUOTELEFT = 0x02BB, 0x2018

# Kerning: Zeichen → (linke Seite wie, rechte Seite wie); None = kernt nicht.
# Vietnamesisch und Pinyin: das Vorbild des Entwurfs (â für ấ, ü für ǖ),
# Horn rechts ohne Paar.
AFRIKA_SEITEN = {0x254: (None, "o"), 0x186: (None, "O"), 0x256: ("d", None),
                 0x189: ("Đ", "Đ"), 0x191: (None, "F"), 0x263: ("v", "v"),
                 0x194: ("V", "V"), 0x28B: ("u", None), 0x1B2: ("U", None)}


# ---------------------------------------------------------------- Formen
def e2r(cs):
    """Entwurf-Kontur [("M",p),("L",p),("C",a,b,c)…] → R-Kontur (Schluss explizit)."""
    out = []
    for c in cs:
        segs = [("lineTo", [s[1]]) if s[0] == "L" else ("curveTo", [s[1], s[2], s[3]]) for s in c[1:]]
        segs.append(("lineTo", [c[0][1]]))
        out.append([c[0][1], segs])
    return out


def r2e(cs):
    out = []
    for c in cs:
        k = [("M", c[0])]
        segs = c[1]
        if segs and segs[-1][0] == "lineTo" and tuple(segs[-1][1][-1]) == tuple(c[0]):
            segs = segs[:-1]
        for op, ps in segs:
            k.append(("L", ps[0]) if op == "lineTo" else ("C",) + tuple(ps))
        out.append(k)
    return out


def knoten(c):
    """Kontur (Entwurf) → Knoten und Segmente, Schluss explizit."""
    segs = list(c[1:])
    if math.dist(segs[-1][-1], c[0][1]) > 1e-6:
        segs.append(("L", c[0][1]))
    nodes = [c[0][1]] + [s[-1] for s in segs]        # nodes[i] → nodes[i+1] über segs[i]
    return nodes[:-1], segs


def lauf_indizes(c, aussen):
    """Längste zyklische Folge von Knoten mit aussen(p); → (i0, i1): Segmente
    vom Knoten vor der Folge bis zum Knoten nach ihr (Anschlussknoten J1, J2)."""
    nodes, segs = knoten(c)
    n = len(nodes); flag = [aussen(p) for p in nodes]
    assert not all(flag) and any(flag)
    best = None
    for s in range(n):
        if flag[s] and not flag[s - 1]:
            k = 0
            while flag[(s + k) % n]: k += 1
            if best is None or k > best[1]: best = (s, k)
    s, k = best
    return (s - 1) % n, k + 1                       # Start-Knoten J1, Anzahl Segmente bis J2


def lauf(c, start, anzahl):
    nodes, segs = knoten(c)
    n = len(nodes)
    return nodes[start], [segs[(start + i) % n] for i in range(anzahl)]


def in_tinte(cs):
    polys = E.polygone(cs, 16)
    from konturrichtung import winding
    return lambda p: sum(winding(p, P) for P in polys) != 0


def in_die_wand(p, basis, ziel):
    """Vom Punkt p Richtung ziel bis in die Mitte des ersten Tintenstücks der Basis."""
    drin = in_tinte(basis)
    dx, dy = ziel[0] - p[0], ziel[1] - p[1]; L = math.hypot(dx, dy); dx, dy = dx / L, dy / L
    t, a = 0.0, None
    while t < L:
        q = (p[0] + dx * t, p[1] + dy * t)
        if drin(q):
            if a is None: a = t
        elif a is not None:
            break
        t += 0.5
    assert a is not None, "keine Wand"
    m = (a + t) / 2
    return (p[0] + dx * m, p[1] + dy * m)


_LAUF = {}


def horn_fest(self, cs, gross, ist_u):
    """Horn mit fester Punktstruktur: die Hornknoten der Noto-Kontur (ơ ư Ơ Ư
    ohne die Knoten auf o u O U), Lage und Gewicht wie im Entwurf
    (horn_noto), der Fuss mit drei Linien in die Wand des Hausbuchstabens."""
    hoehe = self.ch if gross else self.xh
    nh = E.NOTO_CH if gross else E.NOTO_XH
    mass = hoehe / nh
    q = ("U" if ist_u else "O") if gross else ("u" if ist_u else "o")
    mit = {"o": "ohorn", "u": "uhorn", "O": "Ohorn", "U": "Uhorn"}[q]
    xs = E.schnitte(cs, hoehe * 0.5); ziel = (xs[-1] - xs[-2]) / mass
    lo, hi = 100, 900
    for _ in range(12):
        mid = (lo + hi) / 2
        c, _ = E.noto(ord(q), mid, self.kursiv, 1.0, E.NOTO_LA)
        if self.kursiv: c = self.auf(c)
        xx = E.schnitte(c, nh * 0.5)
        lo, hi = (mid, hi) if xx[-1] - xx[-2] < ziel else (lo, mid)
    gw = (lo + hi) / 2
    g, _ = E.noto(ord(q), gw, self.kursiv, 1.0, E.NOTO_LA)
    h, _ = E.noto(mit, gw, self.kursiv, 1.0)
    if self.kursiv:
        g, h = self.auf(g), self.auf(h)
    dx = E.schnitte(cs, hoehe * 0.7)[-1] - E.schnitte(g, nh * 0.7)[-1] * mass
    aussen_h = max(h, key=lambda c: abs(E.flaeche(c)))
    key = (mit, self.kursiv)
    if key not in _LAUF:                            # Knotenfolge einmal, an Noto 400
        g4, _ = E.noto(ord(q), 400, self.kursiv, 1.0, E.NOTO_LA)
        h4, _ = E.noto(mit, 400, self.kursiv, 1.0)
        if self.kursiv: g4, h4 = self.auf(g4), self.auf(h4)
        pg = [p for c in E.polygone(g4, 32) for p in c]
        weg = lambda p: min(math.dist(p, r) for r in pg) > 2.0
        _LAUF[key] = lauf_indizes(max(h4, key=lambda c: abs(E.flaeche(c))), weg)
    j1, segs = lauf(aussen_h, *_LAUF[key])
    j2 = segs[-1][-1]
    T = lambda p: (p[0] * mass + dx, p[1] * mass)
    j1, j2 = T(j1), T(j2)
    segs = [(s[0],) + tuple(T(p) for p in s[1:]) for s in segs]
    k = E.kasten(cs); mitte = ((k[0] + k[2]) / 2, (k[1] + k[3]) / 2)
    f1, f2 = in_die_wand(j1, cs, mitte), in_die_wand(j2, cs, mitte)
    kontur = [("M", j1)] + segs + [("L", f2), ("L", f1)]   # zurück zu j1: Schluss
    if E.flaeche(kontur) < 0:
        kontur = E.umkehren(kontur)
    return [kontur]


_DLAUF = {}


def dhaken_fest(S):
    """ɖ: Haus-d mit dem Unterlängenhaken von Noto Sans (Entwurf: HAKEN_NOTO),
    feste Punktstruktur: die Knoten der Noto-Kontur unter der Schwelle samt
    ihren Nachbarn, Stamm auf den Hausstamm gelegt (Gewicht nach dem Stamm,
    also gleich breit); geschlossen mit der Sehne zwischen den Nachbarn, die
    im Stamm liegt."""
    hk, _ = E.noto_nach_stamm(S, 0x256, "d", 1.2, False, links=False)
    cs = S.kont("d"); adv = S.breite("d")
    ym = S.xh * 1.2
    xn = E.schnitte(hk, ym); xh_ = E.schnitte(cs, ym)
    nl, nr = xn[-2], xn[-1]; hl, hr = xh_[-2], xh_[-1]
    dx = (hl + hr) / 2 - (nl + nr) / 2
    hk = E.schieb(hk, dx, 0)
    aussen = max(hk, key=lambda c: abs(E.flaeche(c)))
    if S.kursiv not in _DLAUF:
        h4, _ = E.noto(0x256, 400, S.kursiv, 1.0)
        if S.kursiv: h4 = S.auf(h4)
        _DLAUF[S.kursiv] = lauf_indizes(max(h4, key=lambda c: abs(E.flaeche(c))),
                                        lambda p: p[1] < -0.06 * E.NOTO_XH)
    j1, segs = lauf(aussen, *_DLAUF[S.kursiv])
    kontur = [("M", j1)] + segs                    # Schluss: Sehne j2 → j1 im Stamm
    if E.flaeche(kontur) < 0:
        kontur = E.umkehren(kontur)
    k = E.kasten([kontur])
    return cs + [kontur], round(max(adv, k[2] + 20))


E.Schnitt.horn_noto = horn_fest
_afrika = E.afrika


def afrika(S, u):
    if u == 0x256:
        return dhaken_fest(S)
    return _afrika(S, u)


E.afrika = afrika


class SchnittSC(E.Schnitt):
    """Kapitälchen: Versal und Gemeine eines Buchstabens zeigen auf dessen .sc;
    so baut zeichen_bauen(S, Versal) das Kapitälchen aus Hausteilen (á.sc …)."""
    def __init__(self, ft, kursiv, smcp):
        cm = ft.getBestCmap(); sc = {}
        for cp, g in cm.items():
            if g in smcp and chr(cp).islower():
                sc[cp] = smcp[g]
                for v in (chr(cp).upper(),):
                    if len(v) == 1: sc.setdefault(ord(v), smcp[g])
        self.xh_echt = kasten_hoch(ft, cm[ord("x")])
        echt = ft.getBestCmap
        ft.getBestCmap = lambda: {**{c: g for c, g in cm.items() if not chr(c).isalpha()}, **sc}
        try:
            super().__init__(ft, kursiv)
        finally:
            ft.getBestCmap = echt

    def haken(self, gross, mass=1.0):
        """Haken über Kapitälchen so gross wie über Gemeinen (Noto: über
        Versalien derselbe Haken)."""
        xh = self.xh
        self.xh = self.xh_echt
        try:
            akut = E.Schnitt.teile(self, "á", unten=xh + 5)[1]
            ziel = E.dicke(akut) * 500 / self.xh
            gw = E.noto_akzentgewicht(ziel, self.kursiv)
            cs, _ = E.noto("hookabovecomb", gw, self.kursiv, self.xh / E.NOTO_XH * mass, E.NOTO_VI)
        finally:
            self.xh = xh
        if self.kursiv:
            cs = self.auf(cs)
        k = E.kasten(cs)
        return E.schieb(cs, -k[0], -k[1]), (k[2] - k[0], k[3] - k[1])


def kasten_hoch(ft, g):
    from fontTools.pens.boundsPen import BoundsPen
    b = BoundsPen(ft.getGlyphSet()); ft.getGlyphSet()[g].draw(b); return b.bounds[3]


def smcp_map(ft):
    gsub = ft["GSUB"].table; m = {}
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag != "smcp": continue
        for li in fr.Feature.LookupListIndex:
            for st in gsub.LookupList.Lookup[li].SubTable:
                m.update(getattr(st, "mapping", {}))
    return m


def marke(S, u):
    """◌̉ wie in ả, ◌̛ wie in ơ, je ohne Vorschub (Lage gegen das Ende des
    Grundbuchstabens wie U+0301 gegen á)."""
    if u == E.HOOK:
        cs, adv = E.zeichen_bauen(S, 0x1EA3)          # ả
        g, a = S.teile_cs(cs, S.xh + 5)
        return E.schieb(a, -S.breite("a"), 0), 0
    gb = S.kont("o")
    return E.schieb(S.horn(gb, False, False), -S.breite("o"), 0), 0


def _teile_cs(self, cs, unten):
    return [c for c in cs if E.kasten([c])[1] < unten - 1], [c for c in cs if E.kasten([c])[1] >= unten - 1]


E.Schnitt.teile_cs = _teile_cs


def rechnen(ft, kursiv, orte):
    """{Schlüssel: (Master-Konturen, Vorschübe)}; Schlüssel = Codepoint oder ("sc", cp)."""
    path = ft.reader.file.name
    smcp = None if kursiv else smcp_map(ft)
    res = {}
    for w in orte:
        inst = instantiateVariableFont(TTFont(path), {"wght": w})
        S = E.Schnitt(inst, kursiv)
        auftrag = [(u, S, u) for u in NEU] + [(u, S, u) for u in MARKEN]
        if smcp:
            Ssc = SchnittSC(inst, kursiv, smcp)
            auftrag += [(("sc", u), Ssc, ord(chr(u).upper())) for u in KLEIN]
        for key, s, u in auftrag:
            cs, adv = marke(s, u) if u in MARKEN else E.zeichen_bauen(s, u)
            res.setdefault(key, ([], []))
            res[key][0].append(B.rnd(e2r(s.neig(cs))))
            res[key][1].append(int(round(adv)))
    bad = [k for k, (ms, _) in res.items()
           if any([R.seg_ops(c) for c in m] != [R.seg_ops(c) for c in ms[0]] for m in ms[1:])]
    assert not bad, "Punktstruktur ungleich: %s" % bad
    gedreht = []
    for key, (ms, advs) in res.items():
        k = set().union(*[richtung(m) for m in ms])
        if k:
            gedreht.append(key)
            ms[:] = [[R.reverse(c) if i in k else c for i, c in enumerate(m)] for m in ms]
    bad = [k for k, (ms, _) in res.items() for m in ms if richtung(m)]
    assert not bad, "Drehsinn uneinheitlich: %s" % sorted(set(map(str, bad)))
    return res, gedreht


# ---------------------------------------------------------------- Vereinigen (statisch)
def vereinigen(cs):
    pp = pathops.Path(); pen = pp.getPen(); B.draw(pen, cs)
    pp.simplify(fix_winding=True, keep_starting_points=False)
    rp = RecordingPen(); pp.draw(rp)
    out = R.contours(rp.value)
    out = [R.reverse(c) if i in richtung(out) else c for i, c in enumerate(out)]
    return B.rnd(out)


# ---------------------------------------------------------------- Kerning
def vorbild(u):
    """Grundbuchstabe für das Kerning (wie im Entwurf: längstes vorhandenes Vorbild)."""
    ch = chr(u); t = ud.normalize("NFD", ch); basis, marken = t[0], t[1:]
    oben = [m for m in marken if ord(m) in E.ABOVE and ord(m) != E.HOOK]
    if oben:
        k = ud.normalize("NFC", basis + oben[0])
        if len(k) == 1: return k
    if "̣" in marken:
        k = ud.normalize("NFC", basis + "̣")
        if len(k) == 1: return k
    return basis


def seiten(u):
    if u in AFRIKA_SEITEN: return AFRIKA_SEITEN[u]
    v = vorbild(u)
    return (v, None if E.HORN in map(ord, ud.normalize("NFD", chr(u))) else v)


def kern_lookups(ft):
    gp = ft["GPOS"].table
    lis = sorted({i for fr in gp.FeatureList.FeatureRecord if fr.FeatureTag == "kern"
                  for i in fr.Feature.LookupListIndex})
    for li in lis:
        L = gp.LookupList.Lookup[li]
        for stb in L.SubTable:
            yield stb.ExtSubTable if L.LookupType == 9 else stb


def kern_wie(ft, neu, links, rechts):
    """neu kernt als zweites Zeichen wie links, als erstes wie rechts. → Einträge."""
    gid = ft.getGlyphID; n = 0
    for s in kern_lookups(ft):
        if s.Format == 2:
            cov = s.Coverage.glyphs
            if rechts and rechts in cov and neu not in cov:
                cov.append(neu); cov.sort(key=gid)
                c1 = s.ClassDef1.classDefs
                if rechts in c1: c1[neu] = c1[rechts]
                n += 1
            cd = s.ClassDef2.classDefs
            if links and links in cd and neu not in cd:
                cd[neu] = cd[links]; n += 1
        else:
            cov = s.Coverage.glyphs
            if rechts and rechts in cov and neu not in cov:
                ps = copy.deepcopy(s.PairSet[cov.index(rechts)])
                i = sorted(cov + [neu], key=gid).index(neu)
                cov.insert(i, neu); s.PairSet.insert(i, ps); s.PairSetCount = len(s.PairSet); n += 1
            if links:
                for ps in s.PairSet:
                    alt = [r for r in ps.PairValueRecord if r.SecondGlyph == links]
                    if alt and not any(r.SecondGlyph == neu for r in ps.PairValueRecord):
                        r = copy.deepcopy(alt[0]); r.SecondGlyph = neu
                        ps.PairValueRecord.append(r)
                        ps.PairValueRecord.sort(key=lambda r: gid(r.SecondGlyph))
                        ps.PairValueCount = len(ps.PairValueRecord); n += 1
    return n


# ---------------------------------------------------------------- Funktionen
def smcp_c2sc(ft, namen):
    gsub = ft["GSUB"].table; cm = ft.getBestCmap(); n = 0
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag not in ("smcp", "c2sc"): continue
        for li in fr.Feature.LookupListIndex:
            st = gsub.LookupList.Lookup[li].SubTable[0]
            for u in KLEIN:
                quelle = cm[u] if fr.FeatureTag == "smcp" else cm[ord(chr(u).upper())]
                if quelle not in st.mapping:
                    st.mapping[quelle] = namen[("sc", u)]; n += 1
    return n


def zerlegungen(u):
    """Alle Eingaben, die zu u zusammengehören: Grundbuchstabe + Marken in jeder
    Reihenfolge, und jedes vorgesetzte Teilstück + restliche Marken."""
    t = ud.normalize("NFD", chr(u)); basis, marken = t[0], list(t[1:])
    out = set()
    for perm in itertools.permutations(marken):
        out.add((basis,) + perm)
        for k in range(1, len(perm)):
            vor = ud.normalize("NFC", basis + "".join(perm[:k]))
            if len(vor) == 1: out.add((vor,) + perm[k:])
    return out


def ccmp(ft, kursiv):
    """Ligaturen im ccmp (aufrecht: Lookup der Hausligaturen; Kursive: der
    Ligatur-Lookup aus K4, er läuft nach ihren Kontext-Ersetzungen)."""
    gsub = ft["GSUB"].table; cm = ft.getBestCmap(); order = set(ft.getGlyphOrder())
    lis = [i for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == "ccmp"
           for i in fr.Feature.LookupListIndex]
    st = None
    for li in sorted(lis, reverse=kursiv):
        L = gsub.LookupList.Lookup[li]
        s = L.SubTable[0].ExtSubTable if L.LookupType == 7 else L.SubTable[0]
        if hasattr(s, "ligatures"): st = s; break
    assert st is not None, "ccmp ohne Ligaturen"

    def varianten(ch, erstes):
        g = cm.get(ord(ch))
        if g is None: return []
        v = [g]
        if kursiv:
            if g + ".case" in order and not erstes: v.append(g + ".case")
            if erstes and ch == "i": v.append("dotlessi")
        return v
    n = 0
    for u in NEU:
        if u in E.AFRIKA: continue
        z = cm[u]
        for folge in sorted(zerlegungen(u)):
            for gs in itertools.product(*[varianten(c, i == 0) for i, c in enumerate(folge)]):
                if not gs or len(gs) != len(folge): continue
                liste = st.ligatures.setdefault(gs[0], [])
                if any(l.Component == list(gs[1:]) for l in liste): continue
                lig = ot.Ligature(); lig.LigGlyph = z; lig.Component = list(gs[1:]); lig.CompCount = len(gs)
                liste.append(lig); n += 1
    for k, liste in st.ligatures.items():         # längste zuerst
        liste.sort(key=lambda l: -len(l.Component))
    return n


def okina(ft):
    g = ft.getBestCmap()[QUOTELEFT]
    for t in ft["cmap"].tables:
        if t.isUnicode(): t.cmap[OKINA] = g


def os2_bits(ft):
    os2 = ft["OS/2"]
    for b in (3, 4, 6, 29):                        # Latein-Erw.-B, IPA, kombinierende Zeichen, Latein-Erw.-Zusätzlich
        os2.ulUnicodeRange1 |= 1 << b
    os2.ulCodePageRange1 |= 1 << 8                 # 1258 Vietnamesisch


HERKUNFT = ("Vietnamese hook and horn, ɣ Ɣ ʋ Ʋ and the descender hooks of "
            "ɖ Ƒ based on Noto Sans, Copyright 2022 The Noto Project Authors "
            "(https://github.com/notofonts/latin-greek-cyrillic).")
OFL_NOTO = """===========================================================================
ORIGINAL VERSION — Noto Sans (Vietnamese and West African letters, since 3.0)
===========================================================================

Copyright 2022 The Noto Project Authors
(https://github.com/notofonts/latin-greek-cyrillic)

The hook above (U+0309) and the horn (U+031B) of the Vietnamese letters, the
letters ɣ Ɣ ʋ Ʋ and the descender hooks of ɖ Ƒ in the Goetheanum
Schriften are a Modified Version of Noto Sans: scaled to the Goetheanum
x-height and cap height, weight matched per master on the Goetheanum weight
axis, joined to the Goetheanum letters. Build:
tools/goetheanum-fontfix/entwurf_latein_v2a.py and build_latein_v2.py.

"""


def herkunft(ft):
    for rec in ft["name"].names:
        if rec.nameID == 0:
            s_ = rec.toUnicode()
            if "Noto" not in s_: rec.string = s_ + " " + HERKUNFT


def ofl():
    pfad = os.path.join(REPO, "assets/fonts/goetheanum/OFL.txt")
    text = open(pfad, encoding="utf-8").read()
    if "ORIGINAL VERSION — Noto Sans" in text: return
    i = text.index("This Font Software is licensed under the SIL Open Font License")
    open(pfad, "w", encoding="utf-8").write(text[:i] + OFL_NOTO + text[i:])


def eintragen(ft, src, glyphen, kursiv, statisch):
    """Glyphen einsetzen (glyphen: Schlüssel → (Master, Vorschübe)), dann
    Kerning, Funktionen, Bits, Herkunft. → Bericht."""
    namen = {}
    for key in sorted(glyphen, key=lambda k: (isinstance(k, tuple), k if isinstance(k, int) else k[1])):
        ms, advs = glyphen[key]
        if statisch: ms = [vereinigen(m) for m in ms]
        namen[key] = src.add(key if isinstance(key, int) else None, ms, advs)
    cm = ft.getBestCmap(); smcp = smcp_map(ft)
    nk = 0
    for key, g in namen.items():
        if key in MARKEN: continue
        u = key if isinstance(key, int) else key[1]
        l, r = seiten(u)
        if isinstance(key, tuple):                  # Kapitälchen: wie das Kapitälchen des Vorbilds
            l = smcp.get(cm.get(ord(l.lower()))) if l else None
            r = smcp.get(cm.get(ord(r.lower()))) if r else None
        else:
            l = cm.get(ord(l)) if l else None
            r = cm.get(ord(r)) if r else None
        nk += kern_wie(ft, g, l, r)
    nsc = 0 if kursiv else smcp_c2sc(ft, namen)
    nc = ccmp(ft, kursiv)
    if not kursiv: B.cpsp_add(ft, [u for u in NEU if chr(u).isupper()])
    okina(ft); os2_bits(ft); herkunft(ft)
    return namen, nk, nsc, nc


def hoehen(glyphen):
    oben = max(B.ink(m)[3] for ms, _ in glyphen.values() for m in ms if m)
    unten = min(B.ink(m)[1] for ms, _ in glyphen.values() for m in ms if m)
    return oben, unten


def main():
    berichte = []
    for rel, kursiv in ((VAR, False), (KVAR, True)):
        ft = K3.git_font(rel)
        src = K4.KVar(ft) if kursiv else B.VarSrc(ft)
        NEU[:] = [u for u in KANDIDATEN if u not in src.cmap]    # Kursive: ẪẫẰỄễỖỗ schon da
        KLEIN[:] = [u for u in NEU if chr(u).islower()]
        assert not any(u in src.cmap for u in MARKEN), "Marken schon da"
        orte = [K4.avar_inverse(ft)(v) for v in src.vf.locs] if kursiv else [R.unnorm(v) for v in src.vf.locs]
        glyphen, gedreht = rechnen(ft, kursiv, orte)
        o, u = hoehen(glyphen)
        namen, nk, nsc, nc = eintragen(ft, src, glyphen, kursiv, False)
        out = os.path.join(REPO, rel); ft.save(out)
        if not kursiv: Lst.webfonts(out)            # die Kursiv-Variable hat kein Webfont
        os2 = ft["OS/2"]
        print("%s: +%d Zeichen, +%d Glyphen (Master %s), Kerning %d Einträge, smcp/c2sc +%d, ccmp +%d"
              % (os.path.basename(rel), len(NEU), len(namen), [round(w) for w in orte], nk, nsc, nc))
        print("  Höhe neu %d … %d, winAscent %d, winDescent %d" % (u, o, os2.usWinAscent, os2.usWinDescent))
        assert o <= os2.usWinAscent and -u <= os2.usWinDescent, "über winAscent/winDescent (Word schneidet)"
        if gedreht: print("  Drehsinn berichtigt:", len(gedreht))

        vf = TTFont(out); vs2 = B.VarSrc(vf); L = vs2.vf.locs
        statische = [(STAT % c, w) for c, w in CUTS.items()] if not kursiv else [(KSTAT, 440)]
        for srel, w in statische:
            st = K3.git_font(srel)
            ss = K4.KStat(st) if kursiv else B.StatSrc(st)
            assert NEU == [u for u in KANDIDATEN if u not in ss.cmap], srel
            v = K4.norm(w) if not kursiv else 0.0
            g1 = {}
            for key, g in namen.items():
                cs = B.rnd(vs2.vf.outline(g, v))
                adv = int(round(K3.interp(L, R.advances(vs2.vf, g), v)))
                g1[key] = ([cs], [adv])
            _, nk, nsc, nc = eintragen(st, ss, g1, kursiv, True)
            out = os.path.join(REPO, srel); st.save(out); Lst.webfonts(out)
            print("  %-28s +%d Glyphen, Kerning %d, smcp/c2sc +%d, ccmp +%d"
                  % (os.path.basename(srel), len(g1), nk, nsc, nc))
    ofl()
    print("Fassung 3.0 mit Vietnamesisch, Pinyin, Westafrika geschrieben; OFL.txt ergänzt.")


if __name__ == "__main__":
    main()
