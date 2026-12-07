#!/usr/bin/env python3
# Packt den einen Download Goetheanum-Schriften.zip reproduzierbar aus dem
# Stand auf der Platte (Entscheid Inhaber 7. 12. 2026: ein Download mit allem).
#
#   Goetheanum-Schriften/
#     Für Mac installieren.pkg        ← nur mit --apps (CI, schrift-installer.yml)
#     Für Windows installieren.exe    ← nur mit --apps
#     Beipackzettel-Goetheanum-Schriften.pdf
#     Einzeldateien/                  Office, Variable, Webfonts, Begleitschriften,
#                                     Fallback, Icons-Einzeldateien, Installer, Lizenz
#
# Ohne --apps entsteht die eingecheckte Fassung (Rückfall); die Pages-Auslieferung
# ersetzt sie durch die Fassung mit den Setup-Apps aus dem Release.
# Deterministisch (fester Zeitstempel, sortiert), damit das Binär-Diff minimal bleibt.
# Nach Font-, Icon- oder Beipackzettel-Änderungen ausführen.
#
# Die statischen Schnitt-OTF (Fonts/Goetheanum-Schrift-*.otf) sind seit dem
# Trio-Umbau reine BUILD-QUELLEN und werden nicht ausgeliefert — sonst
# kollidieren sie mit der gleichnamigen Office-Familie.
import argparse, glob, os, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
ROOT = os.path.join(REPO, "assets/fonts/goetheanum")
VERSION = "2.9"
TOP = "Goetheanum-Schriften"
NAME = TOP + ".zip"
TEIL = "Einzeldateien"
BEIPACK = "Beipackzettel-Goetheanum-Schriften.pdf"
APPS = (("*-Mac.pkg", "Für Mac installieren.pkg"),
        ("*-Windows.exe", "Für Windows installieren.exe"))


def einzeldateien():
    g = lambda *p: sorted(glob.glob(os.path.join(ROOT, *p), recursive=True))
    out = []
    out += g("Begleitschriften", "*")
    out += g("Fallback", "*")
    out += g("Fonts", "Goetheanum-Icons-*.otf")
    out += g("Fonts", "Goetheanum-Pfeile-*.otf")
    out += g("Icons-Einzeldateien", "**", "*")
    out += g("Installer", "*.md") + g("Installer", "*.sh") + g("Installer", "*.ps1")
    out += g("Office", "*.ttf")
    out += [os.path.join(ROOT, "OFL.txt"), os.path.join(ROOT, "README.md")]
    out += g("Variable", "*.otf")
    for fmt in ("woff", "woff2"):
        out += g("Webfonts", fmt, "*-v%s*.%s" % (VERSION, fmt))
        out += g("Webfonts", fmt, "GoetheanumArabisch-*.%s" % fmt)
        out += g("Webfonts", fmt, "GoetheanumKyrillisch-*.%s" % fmt)
    return [p for p in out if os.path.isfile(p)]


def members(apps_dir=None):
    """(Pfad im ZIP, Quelle) in Auslieferungsfolge."""
    out = []
    if apps_dir:
        for muster, name in APPS:
            treffer = sorted(glob.glob(os.path.join(apps_dir, muster)))
            if len(treffer) != 1:
                raise SystemExit("Setup-App %s: %d Treffer in %s" % (muster, len(treffer), apps_dir))
            out.append(("%s/%s" % (TOP, name), treffer[0]))
    out.append(("%s/%s" % (TOP, BEIPACK), os.path.join(ROOT, BEIPACK)))
    for src in einzeldateien():
        rel = os.path.relpath(src, ROOT).replace(os.sep, "/")
        out.append(("%s/%s/%s" % (TOP, TEIL, rel), src))
    return out


def pack(apps=None, out=os.path.join(ROOT, NAME)):
    mem = members(apps)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for arc, src in mem:
            zi = zipfile.ZipInfo(arc, date_time=(1980, 1, 1, 0, 0, 0))   # deterministisch
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = (0o755 if src.endswith(".sh") else 0o644) << 16
            with open(src, "rb") as fh:
                z.writestr(zi, fh.read())
    print("  %s (%d Dateien%s)" % (os.path.relpath(out, REPO), len(mem),
                                   ", mit Setup-Apps" if apps else ""))


def main():
    ap = argparse.ArgumentParser(description="Goetheanum-Schriften.zip packen")
    ap.add_argument("--apps", help="Ordner mit den gebauten Setup-Apps (.pkg, .exe)")
    ap.add_argument("--out", default=os.path.join(ROOT, NAME))
    a = ap.parse_args()
    pack(a.apps, a.out)


if __name__ == "__main__":
    main()
