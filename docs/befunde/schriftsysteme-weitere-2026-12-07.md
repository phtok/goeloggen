# Entscheidvorlage: weitere Schriftsysteme neben der Hausschrift

Stand 7. 12. 2026. Frage des Inhabers: ‹Wie bauen wir die am besten ein?
Was empfiehlt sich im Zusammenspiel mit der Hausschrift für Chinesisch,
Japanisch, … Noto? Welche Dicken?› Vorgängerin:
`docs/befunde/schriftsysteme-3.0-2026-11-26.md` (Kyrillisch im Haus,
Arabisch als Schwesterdatei, Griechisch in Source Sans 3). Keine
Fontdatei im Repo, solange nicht entschieden.

Probe: `schriftsysteme-weitere-probe-1280.png` und `-375.png` (Bau
`tools/goetheanum-fontfix/proof_schriftsysteme_weitere.py`, Noto-Dateien
aus github.com/google/fonts, Stand 7. 12.).

## Empfehlung (das Wichtigste zuerst)

| System | Begleitschrift | Web | Office/Installer | Stufe |
|---|---|---|---|---|
| **Hebräisch** | Noto Sans Hebrew | Schwesterdatei, `unicode-range` | im Installer | 1 |
| **Georgisch** | Noto Sans Georgian | Schwesterdatei, `unicode-range` | im Installer | 1 |
| **Armenisch** | Noto Sans Armenian | Schwesterdatei, `unicode-range` | im Installer | 1 |
| **Thai** | Noto Sans Thai | Schwesterdatei, `unicode-range` | im Installer | 1 |
| **Devanagari** (Hindi) | Noto Sans Devanagari | Schwesterdatei, `unicode-range` | im Installer | 1 |
| **Japanisch, Chinesisch (vereinfacht, traditionell), Koreanisch** | Noto Sans CJK (= Source Han Sans) | je Sprache eine Datei, in Teilstücke geschnitten, wahl über `lang` | Office: Systemschrift; Installer nur auf Wunsch | 2 |
| **Vietnamesisch** | keine: Lateinisch, gehört **in die Hausschrift** | – | – | 3.0 |

Immer **Sans**, nie Serif: die Hausschrift ist eine Grotesk; Noto Serif
CJK (Mincho/Song) wäre ein zweiter Ton.

Bau wie Goetheanum Arabisch (A1, `build_arabisch.py`): Noto umbenennen
(‹Goetheanum Hebräisch› usw.), die Achse per `avar` auf die Hausachse
190–725 legen, damit gleiche Zahl gleichen Stamm heisst, fünf statische
Schnitte mit den Hausnamen für Office.

## Gewichte, gemessen

Stammbreite per Schnittlinie (Nonzero-Füllung) quer durch das
Referenzzeichen, Noto in 10er-Schritten abgetastet, linear zwischen den
Schritten. Haus: Stamm von l bei y 250. Alle Schriften 1000 Einheiten/em.

| Hausschnitt | Haus l | CJK 十 | Hangul ㅣ in 이 | Hebräisch ו | Devanagari ा | Thai บ | Georgisch ი | Armenisch ի |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Leise 265 | 49 | 280 | 265 | 215 | 275 | 255 | 250 | 255 |
| Ruhig 350 | 65 | 335 | 330 | 295 | 343 | 323 | 322 | 323 |
| Klar 440 | 81 | **400** | 390 | 360 | 400 | 373 | 372 | 373 |
| Deutlich 580 | 107 | 530 | 510 | 475 | 545 | 500 | 495 | 520 |
| Laut 680 | 126 | 660 | 650 | 570 | 640 | 595 | 587 | 633 |

Zahlen in den Spalten ausser ‹Haus l›: Noto-wght mit gleichem Stamm.

- **Klar = Noto 400** für CJK und Devanagari, die anderen 360–390. Die
  Antwort auf ‹welche Dicken›: Leise ≈ 250–280, Ruhig ≈ 330, Klar ≈ 400,
  Deutlich ≈ 500–530, Laut ≈ 600–660, je System genau nach Tabelle.
- Ohne `avar` setzt der Browser die Hauszahl 1:1 (440 → Noto 440):
  CJK wäre in Klar 11 % zu dick, Hebräisch 23 %. Darum die Abbildung.
- CJK, waagrecht (一): 82 bei 400 gegen 81 senkrecht, also gleich.
  Die Haus-Querlinie (H) ist 0,89 des Stamms; das fällt nicht ins Gewicht.
- Hebräisch hat dicke Senkrechte (ו 92 bei 400) und dünnere Waagrechte
  (Balken ה 76). Gemessen am Senkrechten; nach dem Balken läge Klar bei
  430. Die Probe zeigt Klar 360 eher hell; Frage 3.
- **Am Blatt** (Probe): CJK, Thai, Georgisch, Armenisch stehen im Grauwert
  der Hausschrift. Devanagari wirkt trotz gleichem Stamm dunkler (Kopfstrich
  über dem Wort). Ändern nur auf Ihr Urteil, nicht nach Messung.

## Grösse und Zeile

Gemessen an Noto 400, Haus Klar:

- Haus: Versal 691, x 500. Noto-Alphabete sind auf Noto-Latein gezeichnet
  (x 536): Hebräisch 593, Thai น 548, Georgisch ა 536 hoch. Mit
  `size-adjust: 93 %` (500/536) passen sie zur x-Höhe des Hauses; so in der
  Probe. Devanagari 97 % (Kopfstrich 622 gegen Versal).
- CJK: 100 %, ohne Anpassung. Zeichen füllen das Geviert (十 −80 … 839).
- Zeile: dieselben Overrides wie Arabisch (`ascent 75 % / descent 25 %`),
  damit die Grundlinie nicht springt. Thai und Devanagari reichen weit
  über und unter die Zeile (Thai typo +1061/−450); bei `--lh-body` 1.66
  stösst in der Probe nichts an.

## Einbau Web

**Alphabete (Stufe 1)** wie Arabisch in `design-system/tokens.css`: je ein
`@font-face` mit Familie ‹Goetheanum› und `unicode-range` des Systems, dazu
dieselbe Datei als ‹Goetheanum Hebräisch› usw. hinter Source Sans 3 in
`--font-text`. Lädt nur, wo das System auf der Seite steht. woff2 der
ganzen Noto-Variable (wght und wdth, gemessen):

| Datei | woff2 |
|---|--:|
| Hebrew | 59 KB |
| Thai | 108 KB |
| Armenian | 113 KB |
| Georgian | 128 KB |
| Devanagari | 264 KB |

Mit nur der wght-Achse (wdth fest 100) wird jede kleiner.

**CJK (Stufe 2)** ist anders:

1. **Grösse:** woff2 der ganzen Variable JP 4,3 MB, KR 3,9 MB, TC 5,4 MB,
   SC 7,8 MB. Ganz geladen untragbar. Google schneidet JP in **124
   Teilstücke** (`unicode-range`, nach Häufigkeit); Stichprobe 18–84 KB je
   Stück. Zwei japanische Sätze brauchen 13 Stücke.
2. **Eine Zeichennummer, vier Formen:** 骨 oder 直 sehen in SC, TC, JP, KR
   verschieden aus, haben aber dieselbe Nummer. `unicode-range` kann sie
   nicht trennen. Wahl über die Sprache: eigene Familien ‹Goetheanum
   Japanisch›, ‹… Chinesisch›, ‹… Chinesisch traditionell›, ‹… Koreanisch›,
   und in `base.css` `:lang(ja)`, `:lang(zh-Hans)` … die passende hinter
   ‹Goetheanum› in `--font-display` und `--font-text`. Pflicht dann: jede
   CJK-Seite trägt `lang`.
3. **Selbst hosten, nicht von Google laden.** Das Haus hostet alle
   Schriften selbst; Google Fonts vom Google-Server übermittelt die
   IP-Adresse (LG München I, 20. 1. 2022, 3 O 17493/20). Die Teilstücke
   baut fontTools aus der umbenannten Datei nach Googles Schnittgrenzen.
   Ergebnis: rund 120 Dateien je Sprache im Repo, je Schnitt-Achse eine.
4. Satz: CJK-Klammern （） sind Geviertzeichen und lassen weite Lücken um
   Lateinisches (Probe). `text-spacing-trim` in `base.css` für `:lang(ja,
   zh)` schliesst sie (Chromium ab 123); ältere Browser setzen wie heute.

## Office und Installer

- **Alphabete:** fünf statische Schnitte je System, klein (Arabisch: 164 KB je Schnitt), mit
  den Hausnamen, wie Goetheanum Arabisch; im Installer zur Auswahl. Word
  setzt Hebräisch, Thai und Devanagari in den Schriftplatz ‹Komplexe
  Skripts›, Georgisch und Armenisch in ‹Latein›; die Vorlagen müssen den
  Platz füllen.
- **CJK:** Office hat einen eigenen Platz ‹Asiatischer Text› und füllt ihn
  aus dem System (Windows: Microsoft YaHei/JhengHei, Yu Gothic, Malgun
  Gothic; Mac: PingFang, Hiragino, Apple SD Gothic Neo). Statische
  CJK-Schnitte wären je Schnitt und Sprache in der Grössenordnung der
  Variable (10–18 MB, nicht einzeln gemessen), fünf Schnitte mal vier
  Sprachen ein Paket von mehreren hundert MB. Empfehlung: im Installer
  nicht standardmässig; auf Wunsch ein eigenes Paket je Sprache.

## Lizenz

Alle Noto-Dateien: SIL Open Font License 1.1. Ändern, umbenennen,
einbetten, mitliefern erlaubt; OFL-Text mitliefern.
- Noto Sans Hebrew, Thai, Georgian, Armenian, Devanagari: ‹Copyright The
  Noto Project Authors›, **kein** reservierter Name.
- Noto Sans CJK: ‹(c) Adobe, with Reserved Font Name ‹Source››. Eine
  geänderte Fassung (avar, Teilstücke) darf nicht ‹Source› heissen;
  ‹Goetheanum Japanisch› ist erlaubt. ‹Noto› ist kein reservierter Name,
  aber Marke von Google: umbenennen wie bei Arabisch.

## Vietnamesisch: Lücke in der Hausschrift

Der Hausschrift 3.0 fehlen 41 von 74 geprüften vietnamesischen Zeichen:
ơ ư Ơ Ư und 37 mit Haken oder Doppelakzent (ả ắ ấ ẩ ế
ể ỏ ở ớ ủ ừ …), dazu fehlen die Kombinationszeichen U+0309 (Haken) und
U+031B (Horn). Im Browser setzt Chromium fehlende Zeichen aus der
Ersatzschrift, mitten im Wort (Probe, letzte Zeile); Office zeigt
Kästchen oder Ersatz. Vietnamesisch ist Lateinisch und gehört wie
Kyrillisch ins Haus: rund 45 Zeichen, die meisten aus Hauskomponenten.

## Bedarf (recherchiert 8. 12.)

Quelle: `docs/recherche_sprachen-bewegung-2026-12-08.md` (Dolmetschsprachen
der Landwirtschaftlichen Tagung und der Weltkonferenz, Waldorf World List,
Übersetzungsverzeichnis). Rangfolge der nicht-lateinischen Systeme:

1. **Chinesisch** (vereinfacht und traditionell): an beiden grossen
   Tagungen gedolmetscht, China und Taiwan wachsen am schnellsten.
2. **Hebräisch, Koreanisch, Japanisch**: starke Schul- und
   Kindergartenbewegung (Israel 66, Korea 51, Japan 22 Einrichtungen).
3. **Georgisch**: kleine Bewegung, aber viel übersetzt (74 Titel).
4. Thai, Devanagari, Armenisch: kaum Goetheanum-Gebrauch; Systemschrift.

Persisch und Urdu deckt Goetheanum Arabisch bereits mit (U+0600 … und
U+FB50 …).

## Zu entscheiden, je eine Frage

1. **Zuerst Chinesisch (vereinfacht und traditionell), selbst gehostet in
   Teilstücken, Wahl über `lang`?** Empfehlung ja: das einzige
   nicht-lateinische System, das am Goetheanum selbst gedolmetscht wird.
   Japanisch und Koreanisch im selben Bau, sobald er steht.
2. **Hebräisch und Georgisch als Schwesterdateien wie Arabisch; Thai,
   Devanagari, Armenisch nicht?** Empfehlung ja. Klein, eine Etappe.
3. **Gewicht Hebräisch: nach Senkrechtem (Klar = 360) oder nach dem Balken
   (Klar ≈ 430)?** Empfehlung: Senkrechtes, wie bei allen Systemen; Probe
   ansehen.
4. **Vietnamesisch in die Hausschrift (wie Kyrillisch, in 3.0)?**
   Empfehlung ja, wenn es vietnamesische Texte gibt; sonst später.

## Etappen nach Entscheid

| Etappe | Inhalt | Modell |
|---|---|---|
| S1 | Chinesisch SC und TC, dann JP und KR: umbenennen, `avar`, Teilstücke, `:lang` in `base.css`, Probe-Seite | Opus |
| S2 | Hebräisch, Georgisch: umbenennen, `avar` nach Tabelle, fünf Schnitte, Installer, `tokens.css`, Probe | Opus |
| V2 | Vietnamesisch in die Hausschrift, alle Schnitte, Variable, Kursive | Opus |
