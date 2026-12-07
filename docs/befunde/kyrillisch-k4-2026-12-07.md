# Kyrillisch K4: in der Hauskursive

Stand 7. 12. 2026. Plan: `docs/befunde/schriftsysteme-3.0-2026-11-26.md`,
Etappe K4. Quelle: K3 (`kyrillisch-k3-2026-12-07.md`, abgenommen 7. 12.).

## Vorlage

Es gibt keine kursive Vorlage aus der Titillium-Linie:

- Titillium Web [RUS by Daymarius] (Vorlage K2/K3): nur Light, Regular,
  SemiBold, Bold, aufrecht
- Titillium Sans Pro (chialab, Quelle der Hauskursive): 0 kyrillische
  Zeichen in allen zwölf Dateien
- Titillium Web (Google), TitilliumText: kein Kyrillisch

Die Hauskursive ist fast die geneigte aufrechte Schrift: aufrecht Klar um
12° geneigt gegen Kursiv Klar, Flächenabweichung n 8 %, h 9 %, u 12 %,
E 12 %.

**Entscheid des Inhabers 7. 12. 2026:** schräg gestellt (Formen wie
aufrecht, и bleibt и, т bleibt т), keine Schreibkursive (и wie u, т wie m,
д wie g; д г б в wären neu zu zeichnen). Gezeigt mit einer Skizze beider
Wege.

## Ergebnis

Vom Inhaber abgenommen am 7. 12. 2026 (Probe), gemergt in #833.

Die 74 Zeichen stehen in allen ausgelieferten Kursiv-Dateien, intern
Fassung **2.99** (Dateinamen bleiben `v2.9`, der Sprung auf 3.0 ist V1).

- Bau: `tools/goetheanum-fontfix/build_kyrillisch_k4.py`, liest aus git
  (`2875eec`), zwei Läufe bytegleich
- Goetheanum Kursiv Variabel (CFF2), Kursiv Klar (Bauquelle),
  Office `GoetheanumKursiv.ttf`, Webfonts woff/woff2 samt unversionierter
  Adresse, ZIP
- Im Web ohne weitere Änderung: die Kursiv-Schrift in `tokens.css` hat
  keinen `unicode-range`
- Probe: `docs/befunde/kyrillisch-k4-probe-1280.png` und `-375.png`
  (`proof_kyrillisch_k4.py`, Satz im Browser aus der ausgelieferten
  Variable)

## Bau

Je Master der Kursiv-Variable (190 · 406 · 440 · 725 Hausgewicht; die
Kursive misst ihre Achse in Stammeinheiten, darum über die Umkehrung von
avar) wird die aufrechte Goetheanum Variabel mit K3 am selben Hausgewicht
gelesen und so behandelt, wie die Hauskursive von ihrer aufrechten
Schwester abweicht, getrennt für Versal und klein:

1. **Stamm:** nur waagrecht verstärkt um den Unterschied der waagrecht
   geschnittenen Stämme (H bzw. n): −3 bis +2 Einheiten.
2. **Höhe:** Versalhöhe auf die der Kursive (H), x-Höhe auf x. Die Kursive
   wird mit dem Gewicht höher (Versal 700 → 710), die aufrechte niedriger
   (700 → 680): Faktor bis ×1.044.
3. **Neigung** 12° wie die Hauskursive.
4. **Zurichtung:** Lage und Vorschub um den mittleren Unterschied von
   H O E bzw. n o u (gleich behandelt) gegen die Kursive.
5. **Kerning** wie K3 (Seiten-Tabelle `SEITEN`, Vorlage nur, wo das Haus
   nichts sagt), aus dem Kerning der Kursive: 6276 Paare (41 aus der
   Vorlage) in der Variable, 5285 in Klar.
6. **Funktionen:** Schrift `cyrl`; `ccmp` setzt и/И + ◌̆, е/Е + ◌̈,
   і/І + ◌̈ zusammen (eigener Ligatur-Lookup). `cpsp` hat die Kursive
   nicht.
7. OS/2 Bit 9, Codepage 1251, Herkunft in nameID 0 und `OFL.txt`.

## Prüfungen

| Schnitt | Stamm n/н | x-Höhe x/х | Versal H/Н | Breite H/Н |
|---|--:|--:|--:|--:|
| Flüstern | 36.5/36.1 | 500/500 | 700/700 | 643/694 |
| Klar | 79.5/79.0 | 501/501 | 701/701 | 668/712 |
| Deutlich | 107.2/107.0 | 506/506 | 706/706 | 669/727 |
| Schreien | 130.7/131.0 | 510/510 | 710/710 | 669/740 |

- `proof_variable_axis.py --alle` auf der Kursive: 911 Glyphen, 41
  Verstösse, alle schon vor K4 (ss05-Varianten, Akzente, Satzzeichen der
  Pro), keiner kyrillisch. У als bewusste Ausnahme: wandert aufrecht 27
  (Arm der Vorlage), geneigt 41. Das Werkzeug liest jetzt auch
  Mehrfachersetzungen (die Kursive hat eine im `ccmp`).
- `konturrichtung.py`: 0 kyrillische Funde in Variable und Klar.
- Breite wie K3: Kyrillisch läuft breiter als Latein (Н +44 gegen H);
  wächst mit dem Gewicht, weil die Versalien der Kursive dort breiter
  werden.

## Offen, nicht K4

- Kursiv-Variable hat keinen Webfont (unverändert); im Web nur Klar.
- Schreibkursive (и т п д …) und Bulgarisch/Serbisch `locl`: später,
  falls gewünscht.
