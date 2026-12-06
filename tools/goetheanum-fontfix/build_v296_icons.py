#!/usr/bin/env python3
# Fassung 2.96, Icon-Font (6. 12. 2026): die 16 Pfeil-Icons (PUA U+E260–E26F)
# übernehmen die Form der ‹Goetheanum Pfeile› 2.96 (Entscheid des Inhabers
# 6. 12.: nur noch eine Pfeilform). Beide Schriften führen diese Glyphen unter
# denselben Namen (cid57952–57967) im selben Kasten (Vorschub 1250, Höhe 90–910);
# Kompass E243–E246 bleibt. Aus sauberem Stand: liest Icons und Pfeile aus git,
# schreibt Goetheanum-Icons-v2.9.otf (intern 2.96); zweiter Lauf bitgleich.
#
# Aufruf:  python3 build_v296_icons.py
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
import sync_statics_v28 as SY
import build_v29_listen as Lst

REPO = os.path.dirname(os.path.dirname(HERE))
REV_ICONS = "ea9d22f"      # Icons unverändert seit 2.93
REV_PFEILE = "45a0cbf"     # Pfeile 2.96 (#792)
ICONS = "assets/fonts/goetheanum/Fonts/Goetheanum-Icons-v2.9.otf"
PFEILE = "assets/fonts/goetheanum/Fonts/Goetheanum-Pfeile-v2.9.otf"
VER_NEU = "2.96"
PUA = range(0xE260, 0xE270)


def git_font(rev, rel):
    blob = subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (rev, rel)],
                          capture_output=True, check=True).stdout
    tmp = tempfile.NamedTemporaryFile(suffix=".otf", delete=False); tmp.write(blob); tmp.close()
    return TTFont(tmp.name, recalcTimestamp=False)


def main():
    ic = git_font(REV_ICONS, ICONS); pf = git_font(REV_PFEILE, PFEILE)
    ci, cp_ = ic.getBestCmap(), pf.getBestCmap()
    gi, gp = ic.getGlyphSet(), pf.getGlyphSet()
    td = ic["CFF "].cff.topDictIndex[0]
    fds = td.FDArray if hasattr(td, "FDArray") else None
    for cp in PUA:
        name = ci[cp]; assert cp_[cp] == name, hex(cp)
        rec = RecordingPen(); gp[name].draw(rec)
        adv = pf["hmtx"][name][0]; assert adv == ic["hmtx"][name][0] == 1250
        SY.draw_into(ic, td, fds, name, lambda pen, r=rec: r.replay(pen), adv)
    for rec in ic["name"].names:
        if rec.nameID in (3, 5):
            s_ = rec.toUnicode()
            for alt in ("2.93", "2.92", "2.91", "2.9"):
                if alt in s_: s_ = s_.replace(alt, VER_NEU, 1); break
            rec.string = s_
    ic["head"].fontRevision = float(VER_NEU)
    out = os.path.join(REPO, ICONS); ic.save(out); Lst.webfonts(out)
    print("Icons: 16 Pfeile aus Pfeil-Schrift 2.96, intern", VER_NEU)


if __name__ == "__main__":
    main()
