# Q1b: № und ʼ in der Hausschrift

Stand 7. 12. 2026. Plan: `docs/befunde/schriftsysteme-3.0-2026-11-26.md`,
Etappe Q1b. Anlass: Sprachenprobe Q1 (`qualitaet-q1-2026-12-07.md`).

**Entscheid des Inhabers 7. 12. 2026:** № (U+2116) in die aufrechten
Schnitte, ʼ (U+02BC) in alle. Hebt den Verzicht auf № aus 2.9 auf
(‹im deutschen Satz gilt Nr.›, `SKIP` in `build_v29_pro.py`). Grund:
Russisch und Ukrainisch, № liegt auf Umschalt+3; ʼ gehört zur ukrainischen
Rechtschreibung (пʼять, мʼята).

## Ergebnis

Version bleibt **3.0**, Dateinamen unverändert.

- Bau: `tools/goetheanum-fontfix/build_q1b_nummer.py`, liest aus git
  (`df632cc`), zwei Läufe bytegleich
- Goetheanum Variabel (sechs Master), Leise · Ruhig · Klar · Deutlich ·
  Laut, Kursiv Variabel und Kursiv Klar (nur ʼ), Office-TTF, Webfonts
  woff/woff2 samt alten und unversionierten Adressen, ZIP
- `proof_variable_axis.py --alle`: 1078 Glyphen an sieben Orten, 0 Verstösse
- Probe: `docs/befunde/qualitaet-q1b-nummer.png` (Form, alle Schnitte),
  `qualitaet-q1b-sprachen-1280.png` und `-375.png` (`proof_q1_sprachen.py`):
  die Zeile ‹Lücken› steht ganz in der Hausschrift

## Bau

1. **№ aus den eigenen Teilen:** N und º der Hausschrift, je Master. º
   steht mit der Oberkante auf der Versalhöhe; die Tinte von º beginnt
   drei Viertel des rechten Randes von N hinter N (so dicht wie in der
   Kursive, deren № aus der Titillium Sans Pro stammt). Rechts der Rand
   von º. Vorschub 874 (Flüstern) bis 992 (Schreien), Klar 929. Die
   statischen Schnitte nehmen № aus der Variable an ihrem Ort.
2. **Kerning:** links wie N (№ tritt in jeder Klasse des kern-Features als
   zweites Zeichen dort ein, wo N steht, auch im Lookup für Kyrillisch),
   rechts eigen: kein Paar, die Ziffer folgt nach Abstand.
3. **ʼ:** zweite Nummer für die Glyphe von ’ (cmap), alle Schnitte
   einschliesslich Kursive. Form und Kerning sind die von ’.
4. **OS/2:** Bit 5 (Spacing Modifier Letters) und Bit 37 (Letterlike
   Symbols).

## Zur Abnahme

- **Form von №:** aufrecht ohne Strich unter º, weil das º der Hausschrift
  keinen hat. Die Kursive (aus der Pro) und der Entwurf v2.7
  (`assets/entwuerfe/numero.svg`) tragen einen Strich.
- Vergleich: `docs/befunde/qualitaet-q1b-nummer-vergleich.png`. Source
  Sans 3, Arial, Times, Calibri, Cambria, DejaVu, Inter, FreeSerif und die
  Hauskursive tragen den Strich; Unicode beschreibt die kyrillische Form als
  N mit hochgestelltem, unterstrichenem o. Empfehlung darum: Strich setzen.
