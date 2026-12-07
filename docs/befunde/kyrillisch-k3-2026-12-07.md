# Kyrillisch K3: in alle Lieferformen, Strich-Null

Stand 7. 12. 2026. Plan: `docs/befunde/schriftsysteme-3.0-2026-11-26.md`,
Etappe K3. Quellen: K2 (`kyrillisch-k2-2026-12-07.md`, abgenommen 7. 12.).

## Ergebnis

- 74 kyrillische Zeichen (Russisch, Ukrainisch, Weissrussisch: А–Я а–я Ё ё
  Є є І і Ї ї Ґ ґ) in der **Variablen**, den **fünf statischen Schnitten**,
  den **Office-TTF**, den **Webfonts** (woff, woff2, auch unter den alten
  und unversionierten Adressen) und im **Download-ZIP**.
- Die Begleitschrift **‹Goetheanum Kyrillisch› entfällt**: Dateien,
  Installer-Zusatz (Mac-Paket, Windows-Setup, `mac.sh`, `windows.ps1`),
  Bau in `build_begleitschriften.py`. Die Installer entfernen eine
  installierte Kopie wie jede alte Goetheanum-Datei; `-Kyrillisch` /
  `--kyrillisch` wird noch angenommen und bewirkt nichts. Der CI-Test legt
  eine alte Kopie hin und prüft, dass sie weg ist.
- **Strich-Null** neu gebaut (siehe unten).
- Fassung intern **2.97** (2.95 trägt die Kursive, 2.96 waren die
  zurückgenommenen Pfeile), Dateinamen unverändert `v2.9`; der Sprung auf
  3.0 ist Etappe V1.
- Bau: `tools/goetheanum-fontfix/build_k3.py`, liest Fassung 2.94 aus git,
  zwei Läufe bytegleich. Probe: `proof_k3.py` →
  `kyrillisch-k3-probe-1280.png`, `-375.png`.

## Bau

1. **Konturen:** je Master der K2-Quelle (190 335 420 440 600 725, gleiche
   Orte wie die Variable) quadratisch → kubisch (exakt, 2/3-Regel).
2. **Laufsinn:** Die Vorlage dreht uneinheitlich (Ы Ь б в ы ь laufen in
   PostScript-Richtung). Nach Verschachtelung gerichtet: Fläche gegen den
   Uhrzeigersinn, Punze mit; am Klar-Master entschieden, in allen Mastern
   gleich gedreht. `konturrichtung.py`: keine neuen Funde.
3. **Statik:** jeder Schnitt erhält die Variable an seinem Ort (wie 2.94).
4. **Kerning** in einem eigenen Lookup am Ende von `kern` (berührt die
   Haus-Lookups nicht, nichts addiert sich):
   - Kyrillisch unter sich: 164 Paare der Vorlage, je Master;
   - Kyrillisch gegen Satzzeichen, Ziffern, Anführungen, Striche und
     Formvarianten (nicht gegen lateinische Buchstaben): wie der formgleiche
     lateinische Buchstabe auf derselben Seite (`SEITEN` im Skript, z. B. Г
     rechts wie T, У wie Y, О wie O; ohne passende Seite H bzw. n, also kein
     Kerning).
   - Variable 1607 + 874 Paare (Klar statisch 1437 + 812), Variable als
     Device-Tabellen im GDEF-VarStore.
5. **Tabellen:** Schrift `cyrl` in GSUB/GPOS (wie DFLT), Versalien in
   `cpsp`, OS/2 Unicode-Bereich Kyrillisch (Bit 9) und Codepage 1251 (Bit
   2), damit Office die Schrift für Kyrillisch anbietet.

Grösse: Variable 523 → 581 kB, woff2 Klar 41 → 47 kB.

## Strich-Null

Befund (Inhaber 7. 12.: ‹0-Strich macht negative Formen›): Die Glyphe
hinter `zero` (cid00626) war Ring, Innenraum und ein Schrägstrich als
eigene, überlappende Kontur. Mit Non-Zero-Füllung sah sie richtig aus; mit
Gerade-Ungerade (manche PDF-Renderer, die Sonderzeichen-Kachel) stanzte der
Strich weisse Löcher in den Ring. In Laut und Schreien ragte der Strich
zudem aus dem Oval, in Flüstern endete er im Innenraum. Laut statisch war
2.94 schon vereinigt (`fix_slashed_zero.py`), die übrigen nicht.

Neu: **Ring plus zwei Innenraum-Hälften**, geteilt von den Kanten des
Strichs. Jede Kante schneidet die Innenraum-Kurve oben (Segment 0) und unten
(Segment 2); dort geteilt (de Casteljau). In allen sechs Mastern gleich
gebaut (geprüft per Assertion), darum auch in der Variablen und jedem
Zwischenwert überlappungsfrei. Die Strichkanten laufen bis an den Ring, nie
darüber hinaus. Gerendert geprüft: Probe (gesetzt und als Pfad mit
Gerade-Ungerade-Füllung, vorher/nachher), Beipackzettel Seite 2,
Sonderzeichen-Kachel auf schriften.html.

## Prüfungen

- `proof_variable_axis.py --alle`: 1077 Glyphen, 0 Verstösse. Ъ als
  bewusste Ausnahme in `WEG_WIE_PRO`: der Bauch rückt Klar → Deutlich wie in
  der Vorlage (Punktmittel K2 30, kubisch 41, Grenze 40).
- `konturrichtung.py`: nur die Altfunde aus 2.94 (Å Ǻ und vier Glyphen im
  Schreien-Master, Laut statisch zwei).
- Seite schriften.html § Vier Schriftsysteme bei 1280 hell und 420 dunkel:
  Kyrillisch steht in ‹G Klar› (Hausschrift).

## Offen (spätere Etappen)

- K4: Kursive Kyrillisch.
- Bulgarisch (`locl`), Kapitälchen und `case` für Kyrillisch: nicht gebaut.
- R1: Beipackzettel mit eigener Seite Kyrillisch, `schriften.html` mit
  Kyrillisch im Zeichensatz.
- Q1: Office-Test Word/PowerPoint mit russischem und ukrainischem Text.
