# Kyrillisch K1: Probe in Klar

Stand 6. 12. 2026. Plan: `docs/befunde/schriftsysteme-3.0-2026-11-26.md`,
Etappe K1. Bild: `docs/befunde/kyrillisch-k1-probe.png` (SVG daneben),
gebaut mit `tools/goetheanum-fontfix/proof_kyrillisch_k1.py --png`; zwei
Läufe ergeben dasselbe SVG.

## Ergebnis

| Gruppe | Zahl | Herkunft |
|---|---|---|
| Aus Hausbuchstaben | 24 | 22 laut Plan (А В Е Ё І Ї К М Н О Р С Т Х, е ё і ї о р с х) + а у in Upright-Logik |
| Neu zu zeichnen | 50 | Form nach Goetheanum Kyrillisch Regular (Titillium Web [RUS]) |
| Zusammen | 74 | Russisch und Ukrainisch vollständig |

Der Plan nannte 51 neue Zeichen; mit а = a des Hauses sind es 50 (die
Vorlage vom 26. 11. zählte 23 Hausbuchstaben, а war schon dabei), mit у = y
des Hauses ebenfalls aus dem Bestand.

## Zum Entscheid

1. **а einstöckig wie das a des Hauses** (Vorlage: zweistöckig). Vorschlag ja:
   sonst stehen im selben Satz zwei verschiedene a.
2. **у gerade wie das y des Hauses** (Vorlage: gebogener Abstrich).
   Vorschlag ja, aus demselben Grund.
3. **Die übrigen 50 folgen der Vorlage** (russische Grundformen: д und л mit
   flachem Fuss bzw. gebogenem Bein; bulgarische Formen über `locl` später).

## Grenzen der Probe

- Blau ist Vorlage, nicht gezeichnet: Strich 77 statt 82 (Klar), darum
  wirken die blauen Zeichen leichter.
- Satz ohne Kerning, nur Vorschübe.

## Danach (K2)

50 Zeichen in sechs Mastern, к aus k des Hauses abgeleitet, Kerning,
`proof_variable_axis.py --alle`.
