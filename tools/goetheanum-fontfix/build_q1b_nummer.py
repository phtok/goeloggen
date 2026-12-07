#!/usr/bin/env python3
"""Q1b: № (U+2116) in die aufrechten Schnitte, ʼ (U+02BC) in alle.

Plan: docs/befunde/schriftsysteme-3.0-2026-11-26.md § Fahrplan 3.0, Etappe Q1b.
Befund: docs/befunde/qualitaet-q1b-2026-12-07.md
Entscheid des Inhabers 7. 12. 2026: № gehört in die Hausschrift (Russisch,
Ukrainisch: Umschalt+3), ʼ gehört zur ukrainischen Rechtschreibung (пʼять).
Hebt den Verzicht auf № aus 2.9 auf (SKIP in build_v29_pro.py).

Aus sauberem Stand: liest Variable, die fünf statischen Schnitte und die
Kursive (Variable und Klar) aus git (SOURCE_REV, Fassung 3.0), schreibt
dieselben Dateinamen; Version bleibt 3.0; zweiter Lauf bitgleich. Danach:
build_office_ttf.py, webfont_adressen.py, pack_release_zip.py.

 1 № aus den eigenen Teilen: N und º der Hausschrift, je Master der
   Variable. º steht mit seiner Oberkante auf der Versalhöhe (Oberkante N);
   der Abstand von N zu º ist drei Viertel des rechten Randes von N (wie in
   der Kursive, deren № aus der Titillium Sans Pro stammt: dort sitzt º
   ebenso dicht). Rechts der Rand von º. Unter º ein Strich, so breit wie
   º und so dick wie seine Rundung unten, im Abstand wie in der Kursive
   (Entscheid Inhaber 7. 12.: mit Strich wie Source Sans 3, Arial, Times …,
   Vergleich qualitaet-q1b-nummer-vergleich.png). Die Kursive hat № schon.
   Die statischen Schnitte nehmen № aus der neuen Variable an ihrem Ort.
 2 Kerning: links wie N (№ tritt in jeder Klasse und jedem Paar des
   kern-Features als zweites Zeichen dort ein, wo N steht, auch im Lookup
   für Kyrillisch), rechts eigen (kein Paar: die Ziffer folgt nach Abstand).
 3 ʼ: nur eine zweite Nummer für die Glyphe von ’ (cmap), alle Schnitte
   einschliesslich Kursive. Form und Kerning sind die von ’.
 4 OS/2: Unicode-Bereiche Spacing Modifier Letters (Bit 5) und Letterlike
   Symbols (Bit 37).

    python3 build_q1b_nummer.py
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import repair_variable_v28 as R
import build_v29_pro as B
import build_v29_listen as Lst
import build_kyrillisch_k3 as K3

REPO = B.REPO
SOURCE_REV = "df632cc"                 # main mit Fassung 3.0 nach Q1 (#836)
K3.SOURCE_REV = SOURCE_REV
VAR = "assets/fonts/goetheanum/Variable/Goetheanum-Variabel-v3.0.otf"
STAT = "assets/fonts/goetheanum/Fonts/Goetheanum-Schrift-v3.0-%s.otf"
KVAR = "assets/fonts/goetheanum/Variable/Goetheanum-Kursiv-Variabel-v3.0.otf"
KSTAT = "assets/fonts/goetheanum/Fonts/Goetheanum-Kursiv-v3.0-Klar.otf"
CUTS = K3.CUTS
NUMERO, APOSTROPH = 0x2116, 0x02BC
ABSTAND = 0.75                         # Anteil des rechten Randes von N zwischen N und º
LUECKE = 0.18                          # Abstand º–Strich je Höhe von º (Kursive: 56/306)


def strich(o_cs, ob, dx, dy):
    """Strich unter º: so breit wie º, so dick wie seine Rundung unten,
    Abstand LUECKE · Höhe von º (wie die Kursive). Rechteck, gegen den
    Uhrzeigersinn (PostScript aussen)."""
    innen = min(o_cs, key=lambda c: R.bbox(c)[3] - R.bbox(c)[1])
    dick = R.bbox(innen)[1] - ob[1]
    y1 = ob[1] - LUECKE * (ob[3] - ob[1]) + dy; y0 = y1 - dick
    x0, x1 = ob[0] + dx, ob[2] + dx
    return [(x0, y0), [("lineTo", [(x1, y0)]), ("lineTo", [(x1, y1)]), ("lineTo", [(x0, y1)]), ("lineTo", [(x0, y0)])]]   # Schluss explizit (R.contours)


def numero(src):
    """№ je Master: N, daneben º auf Versalhöhe. → (Master, Vorschübe)."""
    N, o = src.cmap[ord("N")], src.cmap[0xBA]
    ms, advs = [], []
    for i in range(src.n):
        n_cs, o_cs = src.out(N)[i], src.out(o)[i]
        nb, ob = B.ink(n_cs), B.ink(o_cs)
        n_adv, o_adv = src.adv(N)[i], src.adv(o)[i]
        x = nb[2] + ABSTAND * (n_adv - nb[2])          # Tinte º beginnt hier
        dx, dy = x - ob[0], nb[3] - ob[3]
        ms.append(list(n_cs) + B.move(o_cs, dx, dy) + [strich(o_cs, ob, dx, dy)])
        advs.append(x + (ob[2] - ob[0]) + (o_adv - ob[2]))
    return ms, advs


def kern_wie_n(ft, neu):
    """neu kernt als zweites Zeichen wie N: in jeder ClassDef2 und jedem
    Paar des kern-Features, wo N steht. → Anzahl Einträge."""
    gp = ft["GPOS"].table; N = ft.getBestCmap()[ord("N")]; n = 0
    lis = sorted({i for fr in gp.FeatureList.FeatureRecord if fr.FeatureTag == "kern"
                  for i in fr.Feature.LookupListIndex})
    for li in lis:
        L = gp.LookupList.Lookup[li]
        for stb in L.SubTable:
            s = stb.ExtSubTable if L.LookupType == 9 else stb
            if s.Format == 2:
                cd = s.ClassDef2.classDefs
                if N in cd and neu not in cd: cd[neu] = cd[N]; n += 1
            else:
                for ps in s.PairSet:
                    alt = [r for r in ps.PairValueRecord if r.SecondGlyph == N]
                    if alt and not any(r.SecondGlyph == neu for r in ps.PairValueRecord):
                        r = copy.deepcopy(alt[0]); r.SecondGlyph = neu
                        ps.PairValueRecord.append(r)
                        ps.PairValueRecord.sort(key=lambda r: ft.getGlyphID(r.SecondGlyph))
                        ps.PairValueCount = len(ps.PairValueRecord); n += 1
    return n


def apostroph(ft):
    """ʼ auf die Glyphe von ’ (alle Unicode-cmaps)."""
    g = ft.getBestCmap()[0x2019]
    for t in ft["cmap"].tables:
        if t.isUnicode(): t.cmap[APOSTROPH] = g


def bits(ft, numero=True):
    os2 = ft["OS/2"]
    os2.ulUnicodeRange1 |= 1 << 5                       # Spacing Modifier Letters
    if numero: os2.ulUnicodeRange2 |= 1 << (37 - 32)    # Letterlike Symbols


def main():
    ft = K3.git_font(VAR); vs = B.VarSrc(ft)
    assert NUMERO not in vs.cmap and APOSTROPH not in vs.cmap, "schon da"
    ms, advs = numero(vs)
    g = vs.add(NUMERO, [B.rnd(m) for m in ms], [int(round(a)) for a in advs])
    nk = kern_wie_n(ft, g); apostroph(ft); bits(ft)
    out = os.path.join(REPO, VAR); ft.save(out); Lst.webfonts(out)
    print("Variabel: № (Vorschub je Master %s), Kerning wie N: %d Einträge, ʼ"
          % ([int(round(a)) for a in advs], nk))

    from fontTools.ttLib import TTFont
    vf = TTFont(out); vs2 = B.VarSrc(vf); L = vs2.vf.locs; gv = vs2.cmap[NUMERO]
    for cut, w in CUTS.items():
        rel = STAT % cut; st = K3.git_font(rel); ss = B.StatSrc(st)
        v = (w - 440) / 250 if w < 440 else (w - 440) / 285
        cs = B.rnd(vs2.vf.outline(gv, v))
        adv = int(round(K3.interp(L, R.advances(vs2.vf, gv), v)))
        g = ss.add(NUMERO, [cs], [adv])
        nk = kern_wie_n(st, g); apostroph(st); bits(st)
        out = os.path.join(REPO, rel); st.save(out); Lst.webfonts(out)
        print("  %-9s № (Vorschub %d), Kerning wie N: %d Einträge, ʼ" % (cut, adv, nk))

    for rel, web in ((KVAR, False), (KSTAT, True)):
        kf = K3.git_font(rel)
        assert NUMERO in kf.getBestCmap(), "Kursive ohne №"
        apostroph(kf); bits(kf)
        out = os.path.join(REPO, rel); kf.save(out)
        if web: Lst.webfonts(out)
        print("  %s: ʼ" % os.path.basename(rel))


if __name__ == "__main__":
    main()
