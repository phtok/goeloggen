# goetheanum-fontfix

Reproduzierbare Reparatur-Pipeline für die **Goetheanum Schriften v1.4.43**
(Binär-Patch mit fontTools). Erzeugt das korrigierte Paket in
`assets/fonts/goetheanum/`. Was und warum repariert wird, steht in
`assets/fonts/goetheanum/AUDIT.md`.

## Ausführen
```bash
pip install fonttools brotli
cd tools/goetheanum-fontfix
python3 build.py
```

## Inhalt
- `build.py` — Treiber: Glyphen-Import, `&`-Fix, Guillemets, Metadaten, Webfonts, Paket
- `fontfix.py` — Kern-Helfer: gewichtsangepasste Interpolation der Titillium-
  Uprights + CID/Name-keyed CFF-Glyphenoperationen
- `input/` — Original-Fonts v1.4.43 (Build-Eingang, unverändert)
- `sources/` — Titillium **Upright**-Schnitte (SIL OFL) als Interpolations-Quelle
  + `OFL-Titillium.txt`

## Prinzip
Die Goetheanum Schriften sind aus Titillium Upright abgeleitet. Fehlende oder
fehlerhafte Glyphen werden aus den passenden Titillium-Mastern **auf das exakte
Zielgewicht interpoliert** (gemessen an der H-Fläche), nicht bloß kopiert.
Bekannte Titillium-Fehler (z. B. der `fraction`-Glyph mit Vorschub 65521) werden
nie übernommen.

## Reparatur v2.8 (29. 10. 2026)
Kreuzende, starre und verrutschte Glyphen des Variable Font (Befund in
`AUDIT.md`), danach alle Lieferformen. Reihenfolge:
```bash
python3 repair_variable_v28.py     # Variable reparieren (+ ihre Webfonts)
python3 proof_variable_axis.py     # Prüfmass, Exit 1 bei Verstoss (--alle: jede Glyphe)
python3 sync_statics_v28.py        # Reparatur in die statischen Schnitte (+ Webfonts)
python3 build_beipackzettel.py     # aus der Repo-Wurzel
python3 build_office_ttf.py
python3 pack_release_zip.py
```
Die Skripte sind idempotent; ein zweiter Lauf schreibt dieselben Glyphen.

## v2.9: Abgleich mit Titillium Sans Pro (31. 10. 2026)
Neue Zeichen, Kerning der Pro, `¨`; Befund in
`docs/befunde/schrift-v29-titillium-pro.md`. Die Pro ist fremder Stand: in
einen eigenen leeren Ordner klonen und nur mit `python3 -I` lesen.
```bash
git clone --depth 1 https://github.com/chialab/titillium_pro /tmp/pro/tp   # Branch main
python3 -I build_v29_pro.py /tmp/pro/tp   # liest v2.8 aus git, schreibt v2.9 (+ Webfonts)
python3 bump_version.py 2.8 2.9           # nur Icons und Pfeile (einmalig)
python3 proof_variable_axis.py --alle
python3 build_beipackzettel.py            # aus der Repo-Wurzel
python3 build_office_ttf.py
python3 pack_release_zip.py
```
`build_v29_pro.py` ist idempotent (zweiter Lauf bitgleich). `pro_quelle.py`
liest die UFO-Master (Umrisse, Anker, Kerning), führt nichts aus.

## Fassung 2.91: Listenzeichen ss03–ss06 (2. 11. 2026)
Kreis und Quadrat, Kontur und gefüllt, A–Z und 1–99 (Etappe E3); Befund in
`docs/befunde/listenziffern-e3-2026-11-02.md`. Liest v2.9 aus git, schreibt
dieselben Dateinamen (intern 2.91), zweiter Lauf bitgleich.
```bash
python3 build_v29_listen.py
python3 proof_variable_axis.py --alle      # gefüllte Formen: Fläche muss fallen
python3 build_beipackzettel.py             # aus der Repo-Wurzel, Seite 6
python3 build_office_ttf.py
python3 pack_release_zip.py
```

## Fassung 2.92: Pfeile in der Textschrift (2. 11. 2026)
`← ↑ → ↓ ↔ ↕ ↖ ↗ ↘ ↙` in der Form der ‹Goetheanum Pfeile›, an jedem Master
neu gezogen, mit ihrem Strichverlauf, Strich im Mittel = Minus; Befund
`docs/befunde/pfeile-textschrift-2026-11-02.md`. Liest Fassung 2.91 aus git,
schreibt dieselben Dateinamen (intern 2.92), zweiter Lauf bitgleich.
```bash
python3 build_v29_pfeile.py
python3 proof_variable_axis.py --alle
python3 build_beipackzettel.py             # aus der Repo-Wurzel, Seite 2
python3 build_office_ttf.py
python3 pack_release_zip.py
```

## Fassung 2.93: Konturrichtung, Kapitälchen, Adressen (25. 11. 2026)
Verkehrt gedrehte Konturen (‰ und 29 weitere je Schnitt, Icons, Pfeile)
umgekehrt, 65 Kapitälchen ergänzt; Befund
`docs/befunde/konturrichtung-kapitaelchen-2026-11-25.md`. Liest Fassung 2.92
aus git, schreibt dieselben Dateinamen (intern 2.93), zweiter Lauf bitgleich.
`konturrichtung.py DATEI.otf …` prüft jede Schrift (Variable je Master).
```bash
python3 build_v293.py
python3 konturrichtung.py ../../assets/fonts/goetheanum/Fonts/*.otf ../../assets/fonts/goetheanum/Variable/*.otf
python3 proof_variable_axis.py --alle
python3 proof_v293.py                      # Vorher/Nachher-Bilder (Chromium)
python3 build_beipackzettel.py             # aus der Repo-Wurzel
python3 build_office_ttf.py
python3 pack_release_zip.py
python3 webfont_adressen.py                # nach JEDEM Schrift-Bau: alte und unversionierte Adressen
```
Vergleichsdateien früherer Fassungen liegen in `befund/` (nur im Repo, nicht
ausgeliefert; vorher `assets/fonts/goetheanum/Befund/`).

## Fassung 2.94: ‰ neu, Kapitälchen-ẞ (26. 11. 2026)
‰ genau aus dem % der Schrift plus zweitem Ring, Abstand wie zwei o auf
Ringhöhe, Ringe folgen dem Gewicht zu 85 %; Kapitälchen ß → ẞ. Befund
`docs/befunde/konturrichtung-kapitaelchen-2026-11-25.md` § 4. Liest Fassung 2.93
aus git, zweiter Lauf bitgleich.
```bash
python3 build_v294.py
python3 proof_variable_axis.py --alle
python3 proof_v294.py
python3 build_beipackzettel.py             # aus der Repo-Wurzel
python3 build_office_ttf.py
python3 pack_release_zip.py
python3 webfont_adressen.py
```

## Fassung 2.97: Kyrillisch in der Hausschrift (7. 12. 2026)
74 Zeichen aus K2 (`sources/kyrillisch-3.0/`) in Variable, statische Schnitte,
Office-TTF und Webfonts; eigenes Kerning gegen Latein, Ziffern, Satzzeichen
und Kyrillisch; Begleitschrift ‹Goetheanum Kyrillisch› entfällt. Befund
`docs/befunde/kyrillisch-k3-2026-12-07.md`. Liest Fassung 2.94 aus git,
zweiter Lauf bitgleich.
```bash
python3 build_kyrillisch_k3.py
python3 konturrichtung.py ../../assets/fonts/goetheanum/Fonts/Goetheanum-Schrift*.otf ../../assets/fonts/goetheanum/Variable/Goetheanum-Variabel-v2.9.otf
python3 proof_variable_axis.py --alle
python3 proof_kyrillisch_k3.py             # Probe 1280/375 px, --messen
python3 build_office_ttf.py Schrift
python3 pack_release_zip.py
python3 webfont_adressen.py
```

## Fassung 2.98: Strich-Null ohne Überlappung (7. 12. 2026)
Ring plus zwei Innenraum-Hälften statt überlappendem Strich; Befund
`docs/befunde/kyrillisch-k3-2026-12-07.md` § Strich-Null. Arbeitet auf dem
Repo-Stand, idempotent.
```bash
python3 fix_strich_null.py
python3 proof_variable_axis.py --alle
python3 build_beipackzettel.py             # aus der Repo-Wurzel
python3 build_office_ttf.py
python3 pack_release_zip.py
python3 webfont_adressen.py
```

## Fassung 2.99: Kyrillisch in der Kursive (7. 12. 2026)
Die 74 Zeichen aus K3, schräg gestellt (12°) und je Master an Stamm, Höhe
und Zurichtung der Hauskursive angeglichen; Kerning wie K3 aus dem
Kerning der Kursive. Befund `docs/befunde/kyrillisch-k4-2026-12-07.md`.
Liest Kursive und aufrechte Variable aus git, zweiter Lauf bitgleich.
```bash
python3 build_kyrillisch_k4.py
python3 konturrichtung.py ../../assets/fonts/goetheanum/Variable/Goetheanum-Kursiv-Variabel-v2.9.otf ../../assets/fonts/goetheanum/Fonts/Goetheanum-Kursiv-v2.9-Klar.otf
python3 proof_variable_axis.py --alle ../../assets/fonts/goetheanum/Variable/Goetheanum-Kursiv-Variabel-v2.9.otf
python3 proof_kyrillisch_k4.py             # Probe 1280/375 px, --messen
python3 build_office_ttf.py Kursiv
python3 pack_release_zip.py
python3 webfont_adressen.py
```

## Verifikation
```bash
pip install fontbakery
fontbakery check-universal assets/fonts/goetheanum/Fonts/*.otf
```
Ziel: 0 FAIL bei den Textschnitten und Icons.

## QA-Tools (Build-Abhängigkeiten)
`fonttools`, `brotli` (woff2); optional `fontbakery` (QA). Nicht ins Repo gepinnt.

## Begleitschriften für den Installer (8. 11. 2026)
Source Sans 3 statisch (Adobe 3.052R, unverändert, per SHA-256 geprüft).
Zweiter Lauf bitgleich. (Goetheanum Kyrillisch aus Titillium Web [RUS] ist
seit Fassung 2.97 entfallen.)

**Goetheanum Arabisch** (27. 11. 2026, Etappe A1): `build_arabisch.py`, von
`build_begleitschriften.py` aufgerufen, auch einzeln lauffähig. Aus Cairo
variabel: `slnt` bei 0 fest, `wght` per `avar` auf die Hausachse 190–440–725
(jeder Hausschnitt trifft den Alif-Stamm des gleich kräftigen Haus-l, gemessen
gleich: Klar 81, Deutlich 107, Laut 126), sieben Named Instances mit
Hausnamen, STAT neu. Daraus fünf Office-Schnitte im Trio (Klar Regular,
Laut Fett, Leise Kursiv-Platz; Ruhig, Deutlich eigene Familien) und das
woff2 für das Web. Shaping (init/medi/fina/rlig, mark/mkmk) bleibt Cairos.
Zwei Läufe bytegleich.
```bash
python3 build_begleitschriften.py   # lädt das Adobe-ZIP, oder --adobe-zip <Datei>
python3 build_arabisch.py           # nur Arabisch
python3 pack_release_zip.py
```
