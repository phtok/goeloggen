# Latein erweitern: mischen oder ins Haus?

Stand 8. 12. 2026. Frage des Inhabers: ‹Mir fehlen die Schriftsysteme, die
das lateinische erweitern, wie etwa Vietnamesisch. Wie sähe es da aus zu
mischen? Oder sollten wir Latein ganz bei uns behalten und alle Zeichen
ergänzen?›

Probe: `latein-erweiterung-probe-1280.png` und `-375.png`
(`tools/goetheanum-fontfix/proof_latein_mischung.py`). Je Sprache in Klar
und Laut: Zeile ‹gemischt› = Hausschrift, fehlende Zeichen aus Noto Sans
(rot markiert); Zeile ‹Source› = ganzer Satz in Source Sans 3.

## Empfehlung

**Latein ganz im Haus behalten und ergänzen.** Mischen geht zwischen
Schriftsystemen (Chinesisch neben Latein), nicht innerhalb eines Wortes:
Der Browser setzt nur das fehlende Zeichen aus der Ersatzschrift, mitten
im Wort, mit anderer Breite, anderem Strich, anderer Akzentform (Probe,
‹Hội›, ‹nghiệp›, ‹giờ›). Das ist dieselbe Lehre wie bei Kyrillisch
(‹halb geht nicht›, `schriftsysteme-3.0-2026-11-26.md`). Office mischt
genauso, nur mit der Systemschrift.

Die Alternative, einen ganzen Text in Source Sans 3 zu setzen, ist sauber
(Source hat alle Zeichen), aber dann spricht er nicht in der Hausstimme.
Als Notlösung bis zum Ausbau taugt sie.

## Gemessen: was fehlt

Geprüft gegen die Goetheanum Variabel 3.0, Gross- und Kleinbuchstaben,
Zeichen als Ganzes (vorgesetzt):

| Sprache | fehlen | welche |
|---|--:|---|
| Vietnamesisch | 78 | ơ ư, alles mit Haken (ả ẩ ẳ …) und Doppelakzent (ấ ầ ẫ ậ ắ ằ ẵ ặ ế ề ễ ệ ố ồ ỗ ộ …) |
| Pinyin (Chinesisch in Latein) | 8 | ǖ ǘ ǚ ǜ Ǖ Ǘ Ǚ Ǜ |
| Ewe, Akan (Westafrika) | 9 | ɔ ɖ ɣ ʋ Ɔ Ɖ Ƒ Ɣ Ʋ |
| Māori, Hawaiisch | 1 | ʻ (ʻokina) |
| Afrikaans | 1 | ŉ (veraltet, nicht nötig) |
| Sanskrit (IAST), Rumänisch, Türkisch, Aserbaidschanisch, Polnisch, Tschechisch, Slowakisch, Ungarisch, Baltisch, Estnisch, Finnisch, Isländisch, Kroatisch, Serbisch, Slowenisch, Maltesisch, Walisisch, Esperanto, Yoruba, Guaraní | 0 | vollständig |

Insgesamt 97 Zeichen. Ursache fast überall: zwei fehlende Akzente,
**Haken oben** (U+0309) und **Horn** (U+031B). Mit ihnen sind die 78
vietnamesischen Zeichen Zusammensetzungen aus Hausbuchstaben; Pinyin
braucht nur das Stapeln von ¨ mit ¯ ´ ˇ `.

Zu zeichnen wären damit: Haken, Horn, ʻ (gedrehtes ‘), und, nur bei
Bedarf, die neun westafrikanischen Buchstaben. Der Rest sind rund 85
Zusammensetzungen, je in sechs Mastern und in der Kursive. Sorgfalt
braucht der vietnamesische Doppelakzent: Zirkumflex mit Akut, Gravis oder
Haken steht nebeneinander, nicht übereinander.

## Zu entscheiden

**Latein ins Haus: Vietnamesisch und Pinyin ergänzen (Haken, Horn,
Stapelakzente, ʻ), Westafrika nur bei Bedarf?** Empfehlung ja, als Etappe
V2 der 3.0-Linie, gebaut wie K3 (alle Schnitte, Variable, Office, Web,
Kursive).

## Entscheid des Inhabers (8. 12. 2026)

‹Wir bauen die fehlenden lateinischen Zeichen! Planen!›

## Plan V2

Bestand, geprüft 8. 12. an der Variable 3.0:
- Die Kursive hat dasselbe Latein wie die aufrechte (327 Zeichen in
  Latein-1 bis Latein-Erweitert-Zusätzlich, keine Lücke); ihr fehlen
  dieselben 97.
- Die aufrechte hat Kapitälchen auch für Akzentbuchstaben (`smcp` kennt
  á â ã ă ą ạ); die Kursive hat keine.
- GPOS hat nur `kern` und `cpsp`, **kein `mark`/`mkmk`**: zerlegt
  geschriebene Akzente (Buchstabe + Kombinationszeichen) werden nicht
  gesetzt, nur vorgesetzte Zeichen stehen richtig. Darum zählen Yoruba
  (ẹ́) und Guaraní (g̃) oben als vollständig, stehen aber nur bei
  vorgesetzten Zeichen sauber.
- `tokens.css` lädt die Hausschrift ohne `unicode-range`: neue Zeichen
  wirken im Web ohne CSS-Änderung.

### Was gebaut wird

| Gruppe | Zeichen | Wie |
|---|---|---|
| Neue Akzente | Haken oben ◌̉ (U+0309), Horn ◌̛ (U+031B) | gezeichnet, je Master, klein und gross (Versal-Form flacher wie die übrigen Versal-Akzente des Hauses) |
| Hornbuchstaben | ơ ư Ơ Ư | o u O U + Horn, Horn sitzt rechts oben an der Rundung bzw. am Stamm |
| Vietnamesisch | 74 weitere (ả ấ ầ ẩ ẫ ậ ắ ằ ẳ ẵ ặ ẻ ế … und Versalien) | Zusammensetzung aus Hausbuchstaben und Hausakzenten |
| Pinyin | ǖ ǘ ǚ ǜ Ǖ Ǘ Ǚ Ǜ | ü/Ü + ¯ ´ ˇ ` gestapelt |
| ʻokina | ʻ (U+02BB) | zweite Nummer für die Glyphe von ‘ (wie ʼ = ’ in Q1b) |
| Kapitälchen | die neuen Kleinbuchstaben als `.sc`, in `smcp` und `c2sc` | wie die bestehenden Akzent-Kapitälchen |
| nicht | ŉ (in Unicode veraltet) | – |

**Vietnamesische Doppelakzente** nach vietnamesischer Satzregel: Akut,
Gravis und Haken stehen **rechts neben** dem Zirkumflex (ấ ầ ẩ), die
Tilde darüber (ẫ); über dem Breve stehen alle vier darüber (ắ ằ ẳ ẵ).
Der Punkt unten (ạ ậ ặ) ist im Haus schon vorhanden.

### Etappen

| Etappe | Inhalt | Ergebnis |
|---|---|---|
| V2a | **Abgenommen 9. 12. (`latein-v2a-2026-12-08.md`).** Haken und Horn zeichnen (Klar, Laut, Flüstern, Schreien zuerst), Doppelakzente setzen; Probe im Browser, 1280 und 375 px, mit vietnamesischen Sätzen in allen Schnitten und der Kursive | Abnahme der Formen durch den Inhaber |
| V2b | **Gebaut und abgenommen 9. 12. (`latein-v2b-2026-12-09.md`), Versal-Stapel verdichtet.** Bau `build_latein_v2.py` wie Q1b: aus git, alle sechs Master der Variable, Kursive (vier Master, Akzente um 12° versetzt), Kapitälchen, statische Schnitte, Office-TTF, Webfonts, ZIP; Kerning: jede neue Glyphe kernt wie ihr Grundbuchstabe, Hornseite rechts eigen; `ccmp` setzt zerlegte Eingabe (o + ◌̛ + ◌́) zu vorgesetzten Zeichen; OS/2 Codepage 1258 (Vietnamesisch) | Fassung 3.0 mit Vietnamesisch und Pinyin |
| V2c | Prüfen: `proof_variable_axis.py --alle`, Sprachenprobe mit Vietnamesisch, Pinyin, Hawaiisch (`proof_q1_sprachen.py` erweitert), `proof_latein_mischung.py` ohne rote Zeichen; Word und Pages auf dem Mac | Abnahme, dann R1 |

Modell: Opus für V2a und V2b (Formen, Bau), Sonnet für V2c.

### Offen, je eine Frage an den Inhaber

1. ~~Westafrika mitbauen?~~ **Entschieden 8. 12.: ja** (‹Westafrikanische
   mitbauen›): ɔ ɖ ɣ ʋ Ɔ Ɖ Ƒ Ɣ Ʋ, neun neue Zeichnungen, in V2a mit
   Haken und Horn, mit Kapitälchen und Kursive.
2. **Akzent-Positionierung (`mark`/`mkmk`) nachrüsten**, damit jede
   zerlegte Akzentfolge sitzt (Yoruba, IPA, Transliteration)?
   Empfehlung: später, eigene Etappe; für Vietnamesisch genügt `ccmp`.
