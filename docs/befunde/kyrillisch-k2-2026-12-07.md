# Kyrillisch K2: 74 Zeichen in sechs Mastern

Stand 7. 12. 2026. Plan: `docs/befunde/schriftsysteme-3.0-2026-11-26.md`,
Etappe K2. Formen-Entscheid: `docs/befunde/kyrillisch-k1-2026-12-06.md`.

## Ergebnis

Hausschrift-3.0-Kandidat für Kyrillisch, nur Quellen; vom Inhaber abgenommen am 7. 12. 2026; die ausgelieferten
Dateien sind unberührt (Einbau: K3).

- Bau: `tools/goetheanum-fontfix/build_kyrillisch_k2.py`, zwei Läufe bytegleich
- Ausgabe: `tools/goetheanum-fontfix/sources/kyrillisch-3.0/`
  - sechs Master `GoetheanumKyrillischK2-Master-{190,335,420,440,600,725}.ttf`
  - `kyrillisch-k2.designspace`
  - `GoetheanumKyrillischK2-Variabel.ttf` (nur Kyrillisch, Hausachse 190–725)
- Probe: `docs/befunde/kyrillisch-k2-probe-1280.png` und `-375.png`, gebaut mit
  `tools/goetheanum-fontfix/proof_kyrillisch_k2.py` (Satz im Browser, mit
  Kerning, Latein aus Goetheanum Variabel 2.9)
- Achsprüfung: `proof_variable_axis.py --alle` auf dem Kandidaten: 75 Glyphen,
  0 Verstösse; auf dem Haus unverändert 0 Verstösse

## Bau

1. **Eine Punktstruktur für alle Gewichte.** Die Struktur der Titillium RUS
   Regular gilt; Light, SemiBold und Bold werden eingepasst, wo sie anders
   gebaut sind (118 Fälle): Regular um den halben Stammunterschied verstärken,
   Ecken auf die Ecken des Zielgewichts, übrige Punkte per kleinster Quadrate
   an die Zielkontur. Abweichung zur Vorlage meist unter 1 % der Fläche;
   über 2 %: Ж ж И М м Ю к im Bold (2 bis 4 %, Verbindungen der Diagonalen).
2. **Master an den Orten des Hauses** (190 335 420 440 600 725, aus dem
   VarStore der Goetheanum Variabel). Je Master die Mischung der
   Vorlagengewichte mit dem Stamm des Hauses; Schreien ist Bold unverändert,
   Flüstern ist von Light aus extrapoliert.
3. **Kerning:** 164 Paare der Vorlage (`kern`, Schrift `cyrl`), je Master
   gemischt wie die Konturen.

## Messung: Kyrillisch gegen Latein

`proof_kyrillisch_k2.py --messen`, je Schnitt Haus / Kandidat:

| Schnitt | Stamm n / н | x-Höhe | Versalhöhe H / Н | Breite H / Н |
|---|--:|--:|--:|--:|
| Flüstern 190 | 35,0 / 35,0 | 500 / 500 | 700 / 700 | 624 / 675 |
| Leise 265 | 48,5 / 48,7 | 500 / 500 | 697 / 697 | 622 / 675 |
| Ruhig 350 | 64,5 / 64,3 | 500 / 500 | 694 / 693 | 621 / 675 |
| Klar 440 | 80,5 / 80,0 | 500 / 500 | 691 / 691 | 619 / 675 |
| Deutlich 580 | 106,5 / 106,2 | 500 / 500 | 686 / 685 | 616 / 676 |
| Laut 680 | 125,5 / 125,4 | 500 / 500 | 682 / 681 | 614 / 677 |
| Schreien 725 | 134,0 / 134,0 | 500 / 500 | 680 / 680 | 613 / 677 |

Strich und Höhen treffen das Haus; die Breite bleibt die der Vorlage
(Entscheid 6. 12.).

## Fehler der Vorlage

- **ь in Titillium RUS Light ist eine Kopie von ъ** (mit Fahne, Vorschub 522
  statt rund 450). Gebaut aus der Regular, verdünnt; sonst klaffte in
  Flüstern und Leise nach jedem ь eine Lücke.

## Für K3

- Konturen quadratisch (TrueType); für die CFF2-Variable nach kubisch wandeln.
- Kerning Kyrillisch gegen Latein, Ziffern und Satzzeichen fehlt (die Vorlage
  hat es nur unter den 74); `case` und `cpsp` der Vorlage nicht übernommen.
- Bulgarisch (`locl`) später, wie geplant.
