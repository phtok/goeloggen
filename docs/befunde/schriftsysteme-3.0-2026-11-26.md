# Entscheidvorlage: Kyrillisch, Arabisch, Griechisch und die Hausschrift 3.0

Stand 26. 11. 2026. Frage des Inhabers: ‹Was ist aus den anderen
Schriftsystemen geworden? Arabisch, Kyrillisch … die gehören doch auch zu
3.0? Könnten die sogar Teil der Variable werden?› Messungen und Quellen:
`docs/recherche_schriftsysteme-variable.md`. Kein Bau ohne Entscheid.

## Stand heute

- **Goetheanum Kyrillisch** (aus Titillium Web [RUS], Regular und Bold) und
  **Goetheanum Arabisch** (aus Cairo, statisch 400 und 700) sind
  Begleitschriften, nur im Installer (`docs/schriften-verteilung.md`).
- **Griechisch** hat keine Titillium-Quelle; auf Webseiten springt Source
  Sans 3 ein.
- Ein Plan ‹3.0› stand bisher nirgends im Repo. Diese Vorlage ist der erste.

## Empfehlung (das Wichtigste zuerst)

| System | Empfehlung | Warum | Aufwand |
|---|---|---|---|
| **Kyrillisch** | **in die Hausschrift, als Kern von 3.0** | gleiche Höhen (x 500, Versal 690), Strich passt, 23 von 74 Zeichen sind Hausbuchstaben | 51 Zeichen neu, in Upright-Form, je 6 Master: ein Schriftentwurf |
| **Arabisch** | **eigene Datei, gleiche Achse**: ‹Goetheanum Arabisch› variabel, Schnitte wie die Hausschrift | eine Datei hat nur eine Zeilenhöhe: Arabisch braucht 847/−462, die Hausschrift 750/−250 | klein: Cairo umbenennen, Achse auf Leise … Laut abbilden, fünf statische Schnitte für Office |
| **Griechisch** | **Lücke lassen**, Source Sans 3 bzw. Fira Sans wie bisher | keine Titillium-nahe Quelle; nur bei echtem Bedarf zeichnen | 60–70 Zeichen neu |

## Begründung

**Kyrillisch gehört in die Variable.** Kyrillisch und Latein teilen Bauweise
und Masse; in einem russischen oder ukrainischen Text stehen beide im selben
Satz (Namen, Abkürzungen). Gemessen: x-Höhe 500 wie das Haus, Stamm der
Quelle 77 zu Klar 82. Aber:
- Die Quelle ist **nicht interpolationsfähig** (40 von 74 kyrillischen
  Zeichen mit anderer Punktzahl je Gewicht) und hat nur kompilierte Dateien.
- Sie folgt der Text-Form (zweistöckiges а, gebogenes у); die Hausschrift
  hat die Upright-Form. Aus der Quelle übernommen, stünde einstöckiges a
  neben zweistöckigem а.
- **Halb geht nicht:** Fehlt ein Zeichen, setzt der Browser nur dieses aus
  der Ersatzschrift, mitten im Wort. Kyrillisch kommt ganz oder gar nicht.

Darum ein eigener Entwurf: 22 Zeichen als Komponenten aus den
Hausbuchstaben (А В Е К М Н О Р С Т Х, е о р с х, І і, Ё Ї ё ї), 51 neu
gezeichnet in den sechs Mastern der Variable, die Quelle als Vorlage für
die Formen. Mit Kerning, `locl` für Bulgarisch erst später.

**Arabisch gehört neben die Variable, nicht hinein.** Drei Gründe, alle
gemessen:
1. **Zeilenhöhe:** Arabische Grundbuchstaben reichen bis −462 und 847, mit
   Vokalzeichen bis 997. Die Hausschrift rechnet mit 750/−250. Eine
   gemeinsame Datei hätte eine Zeilenhöhe: entweder klemmt Arabisch, oder
   Latein bekommt fast die doppelte Zeilenhöhe (Cairo-Metrik 1874).
2. **Technik:** Cairo ist TrueType, die Variable CFF2; Cairo hat 3 Master,
   das Haus 6. Zusammenführen heisst umrechnen, nicht verbinden.
3. **Präzedenz misslungen:** Die Titillium-Web-Variable von Eli Heuer hat
   297 arabische Zeichen, aber keine GSUB-Tabelle: die Buchstaben verbinden
   sich nicht. Sie trägt ausserdem Cairos Zeilenhöhe auf reinem Latein.

Was dennoch zusammenwächst: die **Achse**. Cairo ist variabel (wght
200–1000). Abgebildet über den Stamm (Klar 440 ↔ Cairo 452, Deutlich 580 ↔
636, Laut 680 ↔ 683) bekommt ‹Goetheanum Arabisch› dieselben Schnittnamen
Leise bis Laut. Im Web lädt sie per `unicode-range` nur, wo Arabisch steht;
in Office ist sie eine eigene Schrift mit eigener Zeilenhöhe, wie heute.

**Office ändert sich durch eine Variable nicht.** Word und PowerPoint zeigen
von einer Variable nur die benannten Schnitte; das Haus liefert Office
darum statische TTF. Auch Kyrillisch in 3.0 käme als statische Schnitte ins
Office-Paket.

## Was ‹3.0› dann heisst (Vorschlag)

- Hausschrift mit **Kyrillisch**, in allen Schnitten und in der Variable.
- **Goetheanum Arabisch** als Schwesterdatei mit denselben Schnittnamen.
- Die **Kursive** (läuft in eigener Session), sobald sie steht.
- Griechisch nicht.

## Zu entscheiden, je eine Frage

1. **Kyrillisch als Entwurf in die Hausschrift (Kern von 3.0)?**
   Empfehlung ja, wenn es Texte gibt, die es brauchen (Übersetzungen,
   Tagungen auf Russisch oder Ukrainisch). Sonst bleibt die Begleitschrift.
2. **Arabisch als variable Schwesterdatei mit den Hausschnitten?**
   Empfehlung ja; das ist die kleine Etappe und kann zuerst laufen.
3. **Griechisch offen lassen?** Empfehlung ja.

## Entscheid des Inhabers (26. 11. 2026)

‹Kyrillisch in die Hausschrift. Wie weit in die Variable integrierbar?
Arabisch extra ist sehr gut. Griechisch in Source Sans reicht aus.›

- **Kyrillisch:** ja, in die Hausschrift. In die Variable ganz: Jedes neue
  Zeichen wird in allen sechs Mastern gezeichnet (wie die lateinischen), dann
  läuft es stufenlos von Flüstern bis Schreien mit, und die fünf statischen
  Schnitte und Office-TTF entstehen daraus wie heute. Grenze nur dort, wo
  ein Zeichen nicht in allen Mastern gleich gebaut ist; das prüft
  `proof_variable_axis.py --alle`.
- **Arabisch:** als variable Schwesterdatei (Etappe A1).
- **Griechisch:** Source Sans 3 reicht; keine eigene Zeichnung.

## Etappen nach Entscheid

| Etappe | Inhalt | Ergebnis |
|---|---|---|
| A1 | Cairo variabel umbenennen, `avar` auf die Hausachse, fünf statische Schnitte, Installer, `unicode-range` in `tokens.css` | Goetheanum Arabisch variabel, Probe-Seite |
| | **A1 erledigt (27. 11.)**; `tokens.css` am 1. 12. nach Freigabe des Inhabers (Design-System 1.33.0). Bau `tools/goetheanum-fontfix/build_arabisch.py`; Probe https://werkzeuge.goetheanum.ch/schrift-arabisch-probe.html | |
| K1 | 22 Komponenten-Zeichen und Plan der 51 Formen (Upright-Logik für а у), Probe in Klar | Probe-Bild, Entscheid zu den Formen |
| | **K1 erledigt (6. 12.)**: Entscheid des Inhabers ‹so wenig wie möglich mischen›: alle 74 Zeichen nach Vorlage, keine Komponenten, а zweistöckig, у gebogen. `docs/befunde/kyrillisch-k1-2026-12-06.md` | |
| K2 | 74 Zeichen (statt 51) nach Vorlage in sechs Mastern, Kerning, Prüfer (`proof_variable_axis.py --alle`) | Hausschrift 3.0-Kandidat |

## Fahrplan 3.0 (Stand 7. 12. 2026)

Auftrag des Inhabers (7. 12.): ‹Kyrillisch integrieren! 3.0 soll umfassend
werden. Diese Fassung wird viel installiert werden und wahrscheinlich ewig
im Gebrauch sein.›

**Koordination:** keine stehende Koordinationssession. Diese Tabelle ist der
Koordinator. Jede Etappe läuft in einer eigenen Session, schreibt ihren Stand
hier in die Spalte ‹Stand›, und bietet am Ende die nächste Etappe an (‹ns›,
Übergabe nach CLAUDE.md § Sessionwechsel). Parallel nur, was keine Dateien
teilt.

| Etappe | Inhalt | Modell | Stand |
|---|---|---|---|
| A1 | Goetheanum Arabisch | | erledigt 27. 11. / 1. 12. |
| K1 | Kyrillisch: Probe, Formen-Entscheid | | erledigt 6. 12. |
| D1 | Ein Download mit allem, Arabisch und Kursive auf den Seiten (#821) | | erledigt 7. 12. |
| K2 | 74 kyrillische Zeichen nach Vorlage in sechs Mastern, Kerning, `proof_variable_axis.py --alle`, Probe in allen Schnitten | Opus | erledigt 7. 12., abgenommen (#823, `kyrillisch-k2-2026-12-07.md`) |
| K3 | Kyrillisch einbauen: statische Schnitte, Office-TTF, Webfonts, Variable; Begleitschrift ‹Goetheanum Kyrillisch› entfällt, Installer räumt sie ab; Kerning gegen Latein und Satzzeichen | Opus | erledigt 7. 12., Fassung 2.97, abgenommen (#827, `kyrillisch-k3-2026-12-07.md`) |
| K4 | Kursive Kyrillisch, in 3.0 (Entscheid Inhaber 7. 12.): keine kursive Vorlage, K3 schräg gestellt und an die Hauskursive angeglichen (Entscheid 7. 12.) | Opus | erledigt 7. 12., Fassung 2.99, abgenommen (#833, `kyrillisch-k4-2026-12-07.md`) |
| V1 | Versionssprung 3.0: Dateinamen `-v3.0`, Name-Tabellen, `FASSUNG` in Installern und Workflow, alle Beschreibungen (CLAUDE-REF § Schnitt-System) | Sonnet | erledigt 7. 12., alte Adressen liefern die neue Fassung |
| Q1 | Qualität für den Dauerbetrieb: Font-Validierung (fontbakery o. ä.), Office-Test Word/PowerPoint Mac und Windows, Einbettbarkeit, Sprachenprobe DE/EN/FR/RU/UK/AR | Opus | erledigt 7. 12.: Office-TTF STAT und Dropout behoben; Prüfliste Word/PowerPoint beim Inhaber; Entscheid № und ʼ: aufnehmen, siehe Q1b (`qualitaet-q1-2026-12-07.md`) |
| Q1b | № (U+2116) in den aufrechten Schnitten und ʼ (U+02BC, Form wie ’) in allen; Entscheid Inhaber 7. 12. (‹em› auf Q1-Empfehlung, hebt den 2.9-Verzicht auf №): Bau-Skript wie K3, alle Schnitte, Variable, Office, Web, Kerning | Opus | erledigt 7. 12.: № aus N + º des Hauses mit Strich (Entscheid Inhaber), ʼ = ’, alle Schnitte, Office, Web (`qualitaet-q1b-2026-12-07.md`) |
| Q2 | Installer signieren vor 3.0 (Entscheid Inhaber 7. 12.): Apple Developer ID (Mac, mit Notarisierung) und Windows-Zertifikat (z. B. Azure Trusted Signing); Konten legt der Inhaber an, dann Signieren in `schrift-installer.yml`, `docs/schriften-verteilung.md` | Inhaber, dann Sonnet | **entfällt** (Inhaber 8. 12.: ‹Wir verzichten auf Installer.›), Mac-ZIP statt Installer, Vorschlag in `schriftsysteme-weitere-2026-12-07.md` § Mac ohne Installer |
| V2 | Latein ergänzen: Haken, Horn, 78 vietnamesische und 8 Pinyin-Zeichen, ʻ, Kapitälchen, Kursive (Entscheid Inhaber 8. 12.: ‹Wir bauen die fehlenden lateinischen Zeichen!›); Plan `latein-erweiterung-2026-12-08.md` § Plan V2 | Opus | geplant 8. 12. |
| R1 | Release 3.0: Beipackzettel, `schriften.html` (Kyrillisch als viertes System), Webfont-Seite, Abo-Meldung, Ledger | Opus | offen |

**Fund nach K3: Strich-Null.** Ring, Innenraum und Strich der `zero`-Glyphe
überlappten; Renderer mit Gerade-Ungerade-Füllung zeigten weisse Löcher
(Inhaber 7. 12.). Behoben in Fassung 2.98 (`kyrillisch-k3-2026-12-07.md`
§ Strich-Null).

**Weitere Schriftsysteme** (CJK, Hebräisch, Devanagari, Thai, Georgisch,
Armenisch, Vietnamesisch): Entscheidvorlage
`docs/befunde/schriftsysteme-weitere-2026-12-07.md` (7. 12.), beim Inhaber.

Reihenfolge: K2 → K3 → K4 → V1 → Q1 → Q1b → V2 → R1. Q2 hängt an den Konten des
Inhabers, läuft daneben und blockiert erst R1.
