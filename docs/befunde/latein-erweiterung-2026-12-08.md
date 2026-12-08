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
