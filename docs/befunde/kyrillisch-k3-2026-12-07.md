# Kyrillisch K3: eingebaut in die Hausschrift

Stand 7. 12. 2026. Plan: `docs/befunde/schriftsysteme-3.0-2026-11-26.md`,
Etappe K3. Quellen: K2 (`kyrillisch-k2-2026-12-07.md`, abgenommen 7. 12.).

## Ergebnis

Vom Inhaber abgenommen am 7. 12. 2026 (Probe).

Die 74 Zeichen aus K2 stehen in allen ausgelieferten Dateien, intern
Fassung **2.97** (Dateinamen bleiben `v2.9`, der Sprung auf 3.0 ist V1).

- Bau: `tools/goetheanum-fontfix/build_kyrillisch_k3.py`, liest 2.94 aus git
  (`462b391`), zwei Läufe bytegleich
- Variable (CFF2), fünf statische Schnitte, Office-TTF (fünf Schnitte),
  Webfonts woff/woff2 samt alter und unversionierter Adressen
- Begleitschrift ‹Goetheanum Kyrillisch› entfällt: Dateien, Bau, Paket,
  Auswahl in beiden Setup-Apps; die Installer räumen sie ab (Muster
  `Goetheanum`), `-Kyrillisch`/`--kyrillisch` wird angenommen und ist ohne
  Wirkung, die CI legt eine alte Kopie vorab hin und prüft, dass sie weg ist
- Probe: `docs/befunde/kyrillisch-k3-probe-1280.png` und `-375.png`
  (`proof_kyrillisch_k3.py`, Satz im Browser aus dem ausgelieferten woff2)

## Bau

1. **Konturen:** K2 ist TrueType (quadratisch). Jedes quadratische
   Teilsegment wird exakt kubisch (keine Näherung), dann für PostScript
   umgedreht. Ы Ь б в ы ь laufen schon in der Vorlage verkehrt; geprüft mit
   `konturrichtung.py` (neu: 0 Funde; Å Ǻ im 725er Master wie bisher).
2. **Statische Schnitte** aus der neuen Variable an ihrem Ort (wie seit 2.94).
3. **Kerning:** eigener Lookup, Hauslookups unberührt.
   - Jede Seite eines kyrillischen Zeichens kernt wie die formgleiche Seite
     eines lateinischen (Tabelle `SEITEN`: Г links E, rechts T; т wie v;
     л links o …), gegen Grundlatein, Ziffern, Satzzeichen (mit ihren
     case- und Ziffernformen) und Kyrillisch, Werte je Master aus dem
     Hauskerning.
   - Die Vorlage richtet 4 bis 10 Einheiten weiter zu: um diesen
     Randunterschied verschoben, bis 12 Einheiten. Darüber liegt es an der
     Form (Unterlänge Д Ц Щ, Punkte ї, Sporn а, Arm У), dort gilt der
     Hauswert.
   - Wo das Haus nichts sagt (Seiten ohne lateinisches Vorbild: Д З Э Я
     links, д з ч э я links), gilt das Paar der Vorlage: Median ihrer vier
     Gewichte, fest.
   - Raster 4 Einheiten wie das Haus; Akzentbuchstaben und Kapitälchen als
     Partner weggelassen (Dateigrösse).
4. **Funktionen:** Schrift `cyrl` in GSUB und GPOS; `ccmp` setzt и/И + ◌̆,
   е/Е + ◌̈, і/І + ◌̈ zusammen (zerlegter Text); `cpsp` sperrt kyrillische
   Versalien.
5. **OS/2:** Unicode-Bereich Kyrillisch (Bit 9), Codepage 1251 (Bit 2):
   Word und PowerPoint bieten die Schrift für Russisch und Ukrainisch an.
6. **Herkunft:** nameID 0 und `OFL.txt` nennen Titillium Web [RUS by
   Daymarius]; `Begleitschriften/OFL-Kyrillisch-Arabisch.txt` heisst jetzt
   `OFL-Arabisch.txt`.

## Abweichung von K2: Kerning der Vorlage

Die Vorlage kernt je Gewicht sprunghaft (Ул −40 · −80 · −70 · −50,
То −40 · −50 · −20 · −30) und hat nur 96 bis 129 Paare. Gemischt und nach
Flüstern extrapoliert wie in K2 ergab das Ге −128 und Ул +24 in Flüstern.
Jetzt trägt das Hauskerning: То −85 wie To −80, Ге −84 wie Te −80, Г.
wie T. Die Vorlage füllt nur noch 38 bis 48 Paare.

| Paar (Klar) | K2 | K3 |
|---|--:|--:|
| То | −44 | −85 |
| Ге | −48 | −84 |
| Ул | −78 | −72 |
| АУ | −56 | −61 |
| Г. | – | −72 |
| Р. | – | −102 |

## Prüfungen

- `proof_variable_axis.py --alle`: 1077 Glyphen, 0 Verstösse. Ъ als
  bewusste Ausnahme beim Konturzentrum: 41 statt 40 Einheiten, weil das
  Mass die Punkte mittelt und kubisch andere Punkte zählen; die Form ist die
  aus K2 (dort 35).
- HarfBuzz: Kerning in Variable (190, 440, 725) und Klar/Laut gleich;
  `и◌̆е◌̈` ergibt dieselben Glyphen wie `йё`.
- Stamm, x-Höhe, Versalhöhe Kyrillisch gegen Latein unverändert wie K2
  (`proof_kyrillisch_k3.py --messen`).
- Grösse: Variable woff2 102 → 130 KB, Klar woff2 41 → 49 KB (Konturen und
  Kerning je etwa zur Hälfte).

## Offen, nicht K3

- **Breiten der Vorlage** schwanken über die Achse (Ф 743 → 749 → 718,
  Ъ 666 → 648 → 697, Щ, Є Э): aus K2 übernommen, abgenommen. Für Q1
  ansehen.
- Webfont ohne Versionsnamen: Browser mit altem `Goetheanum-Variabel-v2.9`
  im Cache sehen Kyrillisch erst nach Ablauf; mit V1 (`-v3.0`) erledigt.
- `schriften.html` nur nachgeführt (Probe aus der Hausschrift); Kyrillisch
  im Beipackzettel und auf den Seiten ist R1.
- Bulgarisch (`locl`), Kapitälchen später; Kursive Kyrillisch: K4 (`kyrillisch-k4-2026-12-07.md`).

## Strich-Null (Fassung 2.98, 7. 12. 2026)

Befund (Inhaber 7. 12.: ‹0-Strich macht negative Formen›): Die Glyphe hinter
`zero` (cid00626) war Ring, Innenraum und Schrägstrich als eigene,
überlappende Kontur. Mit Gerade-Ungerade-Füllung (PDF-Renderer, Kachel auf
schriften.html) stanzte der Strich weisse Löcher in den Ring; in Laut und
Schreien ragte er als Sporn aus dem Oval, in Flüstern endete er im
Innenraum.

Neu: **Ring plus zwei Innenraum-Hälften**, geteilt an den Kanten des
Strichs (Schnitt mit der Innenraum-Kurve, Teilung nach de Casteljau), in
allen sechs Mastern gleich gebaut, darum auch jeder Zwischenwert
überlappungsfrei; Statik aus der Variablen. Bau
`tools/goetheanum-fontfix/fix_strich_null.py` (idempotent), danach Office-TTF,
Beipackzettel, Webfonts, ZIP. Vorher/nachher: `strich-null-2026-12-07.png`.
Achsprüfung 0 Verstösse, Konturrichtung ohne neue Funde.
