#!/usr/bin/env python3
# Baut die Mac-ZIPs der Schriften (Entscheid Inhaber 8. 12. 2026: keine Installer).
#
#   Goetheanum-Schriften-Mac.zip   9 Dateien, flach: Goetheanum Schrift Leise,
#                                  Ruhig, Klar, Deutlich, Laut, Kursiv (Office-TTF),
#                                  Source Sans 3 Regular, Semibold, Bold; dazu OFL
#   Noto-Sans-Hebrew-Mac.zip       Regular, Medium, SemiBold, unverändert von Google,
#   Noto-Sans-Georgian-Mac.zip     mit OFL.txt
#
# Aufruf:  python3 tools/schrift-zips/bauen.py --out dist
# Noto kommt von fonts.google.com/download/list (Manifest mit den statischen
# Dateien). CJK gibt es nicht: die Mac-Systemschriften genügen.
# Deterministisch (fester Zeitstempel, sortiert).
import argparse, io, json, os, sys, urllib.parse, urllib.request, zipfile

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ROOT = os.path.join(REPO, "assets/fonts/goetheanum")
STAMP = (2026, 12, 8, 0, 0, 0)

HAUS = [("Office", n) for n in (
    "GoetheanumSchriftLeise.ttf", "GoetheanumSchriftRuhig.ttf", "GoetheanumSchriftKlar.ttf",
    "GoetheanumSchriftDeutlich.ttf", "GoetheanumSchriftLaut.ttf", "GoetheanumKursiv.ttf")] + \
       [("Begleitschriften", "SourceSans3-" + s + ".ttf") for s in ("Regular", "Semibold", "Bold")]
HAUS_LIZENZ = [("Begleitschriften/LICENSE-SourceSans3.md", "OFL-SourceSans3.txt"),
               ("OFL.txt", "OFL-Goetheanum.txt")]
NOTO = {"Noto Sans Hebrew": "NotoSansHebrew", "Noto Sans Georgian": "NotoSansGeorgian"}
NOTO_SCHNITTE = ("Regular", "Medium", "SemiBold")


def zipen(pfad, eintraege):
    with zipfile.ZipFile(pfad, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, daten in sorted(eintraege):
            zi = zipfile.ZipInfo(name, STAMP)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, daten)
    print("%s  %d Dateien  %.1f KB" % (pfad, len(eintraege), os.path.getsize(pfad) / 1024))


def holen(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (schrift-zips)"})
    for versuch in range(4):
        try:
            return urllib.request.urlopen(req, timeout=60).read()
        except Exception as e:  # Netz
            if versuch == 3:
                raise
            print("Wiederholung:", e, file=sys.stderr)


def haus(out):
    ein = []
    for ordner, name in HAUS:
        p = os.path.join(ROOT, ordner, name)
        if not os.path.isfile(p):
            raise SystemExit("fehlt: " + p)
        ein.append((name, open(p, "rb").read()))
    for quelle, name in HAUS_LIZENZ:
        ein.append((name, open(os.path.join(ROOT, quelle), "rb").read()))
    zipen(os.path.join(out, "Goetheanum-Schriften-Mac.zip"), ein)


def noto(out, familie, praefix):
    roh = holen("https://fonts.google.com/download/list?family=" + urllib.parse.quote(familie))
    m = json.loads(roh.split(b"\n", 1)[1])["manifest"]
    refs = {r["filename"]: r["url"] for r in m["fileRefs"]}
    ein = []
    for s in NOTO_SCHNITTE:
        ref = "static/%s-%s.ttf" % (praefix, s)
        if ref not in refs:
            raise SystemExit("bei Google nicht mehr da: " + ref)
        daten = holen(refs[ref])
        if daten[:4] not in (b"\x00\x01\x00\x00", b"true"):
            raise SystemExit("keine TrueType-Datei: " + ref)
        ein.append((os.path.basename(ref), daten))
    ofl = [f for f in m["files"] if f["filename"] == "OFL.txt"]
    if not ofl:
        raise SystemExit("OFL.txt fehlt im Manifest: " + familie)
    ein.append(("OFL.txt", ofl[0]["contents"].encode("utf-8")))
    zipen(os.path.join(out, familie.replace(" ", "-") + "-Mac.zip"), ein)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--nur", choices=["haus", "noto"])
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.nur != "noto":
        haus(a.out)
    if a.nur != "haus":
        for fam, pre in NOTO.items():
            noto(a.out, fam, pre)
