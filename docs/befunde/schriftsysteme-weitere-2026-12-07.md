# Mischregel: Noto neben der Hausschrift

Stand 8. 12. 2026 (erste Fassung 7. 12. als Bauvorlage). Frage des
Inhabers: ‹Wie bauen wir die am besten ein? Was empfiehlt sich im
Zusammenspiel mit der Hausschrift für Chinesisch, Japanisch, … Noto?
Welche Dicken?› Entscheid 8. 12. (‹em›): **keine eigene Schrift**, sondern
eine Mischregel mit Noto, unverändert, frei (OFL); das Haus legt nur
Gewicht, Grösse und Sprache fest. Ausnahme bleibt Goetheanum Arabisch
(Cairo ist eine Titillium-Schwester, `schriftsysteme-3.0-2026-11-26.md`).

Proben: `schriftsysteme-mischregel-probe-1280.png` und `-375.png`
(Chinesisch, Japanisch, Koreanisch in allen fünf Schnitten, Teilstücke von
Google; `tools/goetheanum-fontfix/proof_schriftsysteme_mischregel.py`),
`schriftsysteme-weitere-probe-1280.png` und `-375.png` (alle Systeme;
`proof_schriftsysteme_weitere.py`). Keine Fontdatei im Repo, solange nicht
entschieden.

## Die Regel

| System | Schrift | Leise | Ruhig | Klar | Deutlich | Laut | Grösse | Wahl |
|---|---|--:|--:|--:|--:|--:|--:|---|
| Chinesisch vereinfacht | Noto Sans SC | 280 | 335 | 400 | 530 | 660 | 100 % | `lang="zh-Hans"` |
| Chinesisch traditionell | Noto Sans TC | 280 | 335 | 400 | 530 | 660 | 100 % | `lang="zh-Hant"` |
| Japanisch | Noto Sans JP | 280 | 335 | 400 | 530 | 660 | 100 % | `lang="ja"` |
| Koreanisch | Noto Sans KR | 265 | 330 | 390 | 510 | 650 | 100 % | `lang="ko"` |
| Hebräisch | Noto Sans Hebrew | 215 | 295 | 360 | 475 | 570 | 93 % | Zeichen |
| Georgisch | Noto Sans Georgian | 250 | 322 | 372 | 495 | 587 | 93 % | Zeichen |
| Armenisch | Noto Sans Armenian | 255 | 323 | 373 | 520 | 633 | 93 % | Zeichen |
| Thai | Noto Sans Thai | 255 | 323 | 373 | 500 | 595 | 93 % | Zeichen |
| Devanagari | Noto Sans Devanagari | 275 | 343 | 400 | 545 | 640 | 97 % | Zeichen |
| Griechisch | Source Sans 3 (wie bisher) | | | | | | | Zeichen |
| Arabisch | Goetheanum Arabisch (wie bisher) | | | | | | | Zeichen |

Zahlen: Noto-Gewicht mit gleichem Stamm wie der Hausschnitt (gemessen,
§ Gewichte). Grösse: `size-adjust` auf die x-Höhe der Hausschrift
(§ Grösse). Immer **Sans**, nie Serif (Mincho/Song wäre ein zweiter Ton).

**Office** kennt nur benannte Schnitte. Nächster Schnitt je Hausschnitt:

| Hausschnitt | CJK (Noto Sans CJK, Adobe) | Alphabete (Noto, Google) |
|---|---|---|
| Leise | Light 300 | Light 300 |
| Ruhig | DemiLight 350 | Light 300 |
| Klar | Regular 400 | Regular 400 |
| Deutlich | Medium 500 | Medium 500 |
| Laut | Bold 700 | SemiBold 600 |

Keine Grössenanpassung in Office: Hebräisch, Georgisch, Armenisch und
Thai stehen dort rund 7 % grösser als im Web.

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
- Ohne Regel setzt der Browser die Hauszahl 1:1 (440 → Noto 440):
  CJK wäre in Klar 11 % zu dick, Hebräisch 23 %. Darum je Hausschnitt
  eine eigene Datei im Gewicht der Regel.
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

Google liefert jede Noto-Familie in jedem Gewicht als fertige statische
Datei, in Teilstücke geschnitten (`fonts.googleapis.com/css2`, geprüft
8. 12. mit SC 280/400/530/660 und Hebrew 360/570). Das Haus lädt genau die
Gewichte der Regel **einmal** herunter und hostet sie unverändert selbst.
Nicht vom Google-Server einbinden: das übermittelt die IP-Adresse der
Lesenden (LG München I, 20. 1. 2022, 3 O 17493/20).

- **Alphabete** in `design-system/tokens.css`, wie Arabisch: `@font-face`
  mit Familie ‹Goetheanum›, `font-weight` = Hausschnitt, Datei = Noto im
  Gewicht der Regel, `unicode-range` und `size-adjust` aus der Regel,
  dieselben Overrides (`ascent 75 % / descent 25 %`). Lädt nur, wo das
  System auf der Seite steht. Hebräisch: 5 Teilstücke, 45 KB je Schnitt.
- **CJK** in einer eigenen Datei `design-system/schriften-cjk.css`, nur auf
  Seiten mit `lang` zh/ja/ko eingebunden (rund 100 `@font-face` je Sprache
  und Schnitt wären für jede Seite zu viel CSS). Familie je Sprache
  (‹Noto Sans SC› …), in `base.css` per `:lang(zh-Hans)` usw. hinter
  ‹Goetheanum› in `--font-display` und `--font-text`. Gleiche
  Zeichennummer, andere Form (直 骨 角 誤 写, letzte Zeile der Probe):
  ohne `lang` trifft der Browser die falsche Form.
- **Menge, gemessen:** Noto Sans SC 400 sind 101 Stücke, zusammen 2,3 MB
  im Repo je Schnitt; vier Sprachen in fünf Schnitten rund 45 MB. Eine
  Seite lädt nur, was sie braucht: der Probesatz rund 0,5 MB je Schnitt
  (die häufigen Zeichen liegen in den ersten Stücken), danach aus dem
  Zwischenspeicher.
- **Satz:** CJK-Klammern （） sind Geviertzeichen; `text-spacing-trim` in
  `base.css` für `:lang(zh, ja)` schliesst die Lücke (Chromium ab 123).
- Ein Skript holt CSS und Stücke und schreibt die Regeln
  (`tools/noto_holen.py`, nach Entscheid); kein Schriftbau.

## Office und Installer

- Word hat je Text drei Plätze: ‹Latein› (Hausschrift; dort auch
  Georgisch und Armenisch), ‹Asiatischer Text› (CJK), ‹Komplexe Skripts›
  (Hebräisch, Thai, Devanagari, Arabisch). Die Office-Vorlagen füllen die
  Plätze nach der Regel.
- Ohne installierte Noto nimmt Office die Systemschrift (Windows:
  Microsoft YaHei/JhengHei, Yu Gothic, Malgun Gothic; Mac: PingFang,
  Hiragino, Apple SD Gothic Neo). Das ist lesbar, aber nicht abgestimmt.
- Installer: Noto zur Auswahl je System, unverändert, mit OFL-Text.
  Alphabete klein; CJK je Sprache mehrere Schnitte zu je rund 16 MB
  (Adobe-OTF, nicht einzeln gemessen), darum nicht standardmässig.

## Lizenz

SIL Open Font License 1.1 für alle. Unverändert verwenden, selbst
hosten, einbetten, mitliefern ist erlaubt; OFL-Text beilegen. Weil wir
nichts ändern, entfällt das Umbenennen (‹Source› ist bei Noto CJK ein
reservierter Name, betrifft nur geänderte Fassungen).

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

1. **Mischregel so festschreiben (Tabelle oben) und zuerst für Chinesisch
   einbauen, vereinfacht und traditionell?** Empfehlung ja: Chinesisch
   wird am Goetheanum gedolmetscht; Japanisch und Koreanisch im selben
   Zug, Hebräisch und Georgisch danach in `tokens.css`.
2. **Thai, Devanagari, Armenisch: nur in der Regel, nicht einbauen?**
   Empfehlung ja; kaum Gebrauch, die Systemschrift reicht.
3. **Gewicht Hebräisch: nach Senkrechtem (Klar = 360) oder nach dem Balken
   (Klar ≈ 430)?** Empfehlung: Senkrechtes, wie bei allen Systemen; Probe
   ansehen.
4. **Vietnamesisch in die Hausschrift (wie Kyrillisch, in 3.0)?**
   Empfehlung ja, wenn es vietnamesische Texte gibt; sonst später.

## Etappen nach Entscheid

| Etappe | Inhalt | Modell |
|---|---|---|
| M1 | `tools/noto_holen.py`; CJK: Stücke holen, `schriften-cjk.css`, `:lang` in `base.css`, Probe-Seite; Regel ins Design-System (CHANGELOG) | Opus |
| M2 | Hebräisch, Georgisch in `tokens.css`; Office-Vorlagen: drei Schriftplätze; Installer-Auswahl | Sonnet |
| V2 | Vietnamesisch in die Hausschrift, alle Schnitte, Variable, Kursive | Opus |
