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

**Mac (Office, Pages, InDesign)** kennt nur benannte Schnitte. Das Haus
gibt drei weiter, Leise und Ruhig nicht (§ Mac ohne Installer):

| Hausschnitt | CJK | Alphabete |
|---|---|---|
| Klar | Regular | Regular |
| Deutlich | Medium | Medium |
| Laut | Bold | SemiBold |

Keine Grössenanpassung in Office und Pages: Hebräisch, Georgisch stehen
dort rund 7 % grösser als im Web. InDesign kann sie (Verbundschrift).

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

## Mac ohne Installer (Inhaber 8. 12.)

‹Wie es aussieht, müssen wir auf die Installer verzichten, zu viel Aufwand
und keine nutzbaren Developer-Lizenzen im Team. […] Wir können wohl auf
Windows verzichten. Inhouse wird nur Mac verwendet.›

Schriftdateien brauchen auf dem Mac keine Signatur: Gatekeeper prüft
Programme und Pakete, keine `.ttf`/`.otf`. Ein ZIP genügt; der Mac
installiert per Doppelklick in die Schriftsammlung, ohne Adminrechte.

**Reduktion: zwei Stufen.**

1. **Alle:** ein ZIP ‹Goetheanum-Schriften-Mac› mit neun Dateien, flach,
   ohne Unterordner: Hausschrift Leise, Ruhig, Klar, Deutlich, Laut,
   Kursiv (Office-TTF), Source Sans 3 Regular, Semibold, Bold. Sonst
   nichts: keine Variable, keine Webfonts, keine Icons. Chinesisch,
   Japanisch, Koreanisch, Hebräisch, Arabisch, Georgisch zeigt macOS ohne
   Zutun in seinen Systemschriften (PingFang, Hiragino, Apple SD Gothic Neo
   u. a.): lesbar, nur nicht auf die Hausschrift abgestimmt.
2. **Wer eine Sprache regelmässig setzt** (Übersetzung, Redaktion,
   Tagungsdrucksachen): ein ZIP je Sprache mit drei Noto-Dateien
   (Klar, Deutlich, Laut nach der Tabelle oben), unverändert von Google,
   mit OFL-Text. Grössen, gemessen: Chinesisch vereinfacht 3 × 10,3 MB,
   traditionell 3 × 6,9 MB, Japanisch 3 × 5,6 MB, Koreanisch 3 × 6,0 MB,
   Hebräisch 3 × 46 KB, Georgisch 3 × 61 KB.

Die ZIPs nicht ins Repo (rund 90 MB), sondern als Release-Anhang, gebaut
von einem Workflow aus den Google-Adressen (`fonts.google.com/download/list`),
wie heute `schrift-installer`. Der Schalter auf
https://werkzeuge.goetheanum.ch/schriften-installieren.html zeigt dann statt
der Installer die ZIPs und die Anleitung.

**Anleitung (eine Seite, mit Bildschirmfotos von einem echten Mac):**

1. ZIP laden, Doppelklick: der Ordner erscheint in ‹Downloads›.
2. Ordner öffnen, alle Dateien markieren (⌘A), Doppelklick.
3. Schriftsammlung öffnet sich: ‹Installieren›.
4. Programme neu starten (Word, Pages, InDesign).
5. Alte Fassung: in der Schriftsammlung ‹Goetheanum› suchen, alte
   Einträge löschen. (Das Aufräumen der Installer entfällt; das ist der
   Preis.)

**Entscheid des Inhabers 8. 12.:** ‹Wir verzichten auf Installer.›

**Fetten zuordnen, als Nutzer.** Niemand soll Gewichte von Hand wählen.
Was hilft:
1. **Formatvorlagen** (Word, Pages) bzw. **Absatzformate mit
   Verbundschrift** (InDesign): je Vorlage ‹Text›, ‹Titel›, ‹Auszeichnung›
   ist die fremde Schrift im passenden Schnitt schon eingetragen. Wer die
   Vorlage wählt, hat das Gewicht.
2. **Gleiche Taste:** Klar und Laut liegen in der Hausschrift auf
   ‹normal› und ‹fett› (Office-Trio). Noto und die Mac-Systemschriften
   ebenso: Regular normal, Bold mit ⌘B. Nur Deutlich ist eine eigene
   Schrift im Menü (‹… Medium›).
3. **Spickzettel:** die Tabelle unten, eine Seite, neben den Vorlagen.

**Mac-Systemschriften statt Download.** macOS bringt für Chinesisch,
Japanisch und Koreanisch Grotesken in vielen Schnitten mit, in der
Qualität von Noto: PingFang SC und TC (Ultralight bis Semibold),
Hiragino Sans (W0 bis W9), Apple SD Gothic Neo (Thin bis Heavy). Für
Dokumente, die im Haus bleiben oder als PDF hinausgehen, macht das den
Download von Chinesisch, Japanisch, Koreanisch überflüssig.

| Hausschnitt | Chinesisch | Japanisch | Koreanisch |
|---|---|---|---|
| Klar | PingFang Regular | Hiragino Sans W4 | Apple SD Gothic Neo Regular |
| Deutlich | PingFang Medium | Hiragino Sans W5 | Apple SD Gothic Neo SemiBold |
| Laut | PingFang Semibold | Hiragino Sans W6 | Apple SD Gothic Neo Bold |

Gemessen 9. 12. an macOS 27.2.1 (Test 1, `mess_mac_systemschriften.py`),
Stamm auf 1000 Einheiten; Haus Klar 81, Deutlich 107, Laut 126:

| Schrift | Schnitte (Stamm) |
|---|---|
| PingFang SC, TC (十) | Light 54 · **Regular 74** · **Medium 96** · **Semibold 106** (schwerster) |
| Hiragino Sans (十) | W3 71 · **W4 85** · **W5 100** · **W6 121** · W7 142 |
| Apple SD Gothic Neo (ㅣ in 이) | Regular 76 · Medium 89 · **SemiBold 102** · **Bold 116** · ExtraBold 132 |

- **Hiragino** trifft die Schätzung (±7 %).
- **PingFang** endet bei Semibold 106: Laut ist nicht erreichbar. Drei
  getrennte Stufen statt Deutlich = Laut; das Chinesische steht darum
  durchgehend rund 10 % leichter (Laut 16 %).
- **Apple SD Gothic Neo:** Deutlich SemiBold statt Medium. Laut Bold
  (−8 %, liegt auf ⌘B) statt ExtraBold (+5 %, nächster Wert);
  **entschieden 10. 12.: Bold** (‹em›), ⌘B gilt in jeder Sprache gleich.
- **Hebräisch, Georgisch:** keine Systemschrift mit passenden Schnitten
  (Arial Hebrew nur Regular 95 / Bold 141, SF Georgian nur Regular und
  nicht im Menü). Es bleibt Noto.

Grenzen: Die Apple-Schriften laufen nur auf Apple-Geräten (Lizenz), also
nicht im Web; dort bleibt Noto. Web und Druck sehen darum leicht
verschieden aus. Ein Word-Dokument, das an jemanden ohne Mac geht, zeigt
dort eine Ersatzschrift. Hebräisch und Georgisch: Noto (zusammen 320 KB),
die Systemschriften dafür sind nicht geprüft.

**Je Programm:**

- **Word:** Hausschrift unter ‹Latein›; Chinesisch, Japanisch, Koreanisch
  unter ‹Asiatischer Text›, Hebräisch und Arabisch unter ‹Komplexe
  Skripts› (Format › Schriftart). Einmal in der Vorlage setzen, nicht je
  Dokument.
- **Pages, Keynote:** kein zweiter Schriftplatz. Ohne Zutun springt die
  Systemschrift ein; wer Noto will, setzt sie auf den fremdsprachigen
  Absatz als Absatzstil.
- **InDesign:** Verbundschrift (Schrift › Verbundschriften) aus
  Hausschrift und Noto, mit Gewicht und Grösse der Regel. Das ist die
  Mischregel im Druck, einmal angelegt, im Absatzformat gespeichert.

Ungeprüft: der genaue Wortlaut der Knöpfe in der Schriftsammlung je
macOS-Fassung und ob Word für Mac den Platz ‹Asiatischer Text› ohne
eingeschaltete Systemsprache zeigt. Vor dem Veröffentlichen einmal an einem
Mac durchspielen.

## Entscheid 10. 12.: Latein in der Mischung (Probenblatt 3)

Ergebnis der Probenblätter (Chinesisch, Japanisch, Koreanisch, Hebräisch,
Georgisch): **das Latein soll neben den anderen Schriftsystemen nicht
schwerer wirken.**

| Mischung mit | Latein im Fliesstext |
|---|---|
| Chinesisch, Japanisch, Koreanisch, Hebräisch | variabel **380** (statt Klar 440) |
| Georgisch | Klar **440** (Georgisch ist selbst kräftiger; 380 entfällt) |

Auszeichnung (A-Zeilen): Deutlich 580 bzw. Laut 680 über dem gewählten
Grundwert. Grössen der Fremdschrift: Chinesisch und Japanisch 92 %,
Koreanisch 95 %, Hebräisch und Georgisch 93 %.

Folge für Word und Pages: Gewicht 380 gibt es nur in der variablen Schrift;
im Mac-Test prüfen, ob die Programme sie stufenlos zeigen (offen).

## Testplan Mac (Entscheid 8. 12.)

An einem Mac im Haus, aktuelles macOS, Word, Pages, InDesign. Ergebnis
mit Bildschirmfotos in `docs/befunde/`, Werte in die Tabelle
‹Mac-Systemschriften› (ersetzt ‹geschätzt›).

1. **Messen:** Stammbreite (wie § Gewichte) von PingFang SC und TC,
   Hiragino Sans W3–W7, Apple SD Gothic Neo, dazu für Hebräisch und
   Georgisch die vorinstallierten Schriften (Schriftsammlung, Suche nach
   Sprache). Dateien in `/System/Library/Fonts`. Weg: den Mac per Remote
   Control an eine Session hängen (Claude-Desktop-App, Einstellungen,
   Claude Code, Remote Control) und dort messen lassen; fontTools in einem
   venv. Ergebnis: Schnitt je Hausschnitt, gemessen.
   **Skript:** `tools/goetheanum-fontfix/mess_mac_systemschriften.py`
   (sucht in `/System/Library/Fonts`, `/Library/Fonts`, `~/Library/Fonts`,
   `/System/Library/AssetsV2`; Selbsttest am Haus-l: Klar 81, Deutlich 107,
   Laut 126). Am Mac im freigegebenen Ordner:
   `python3 -m venv .venv && .venv/bin/pip install fonttools`, dann
   `.venv/bin/python <repo>/tools/goetheanum-fontfix/mess_mac_systemschriften.py`.
   Danach: Tabelle ‹Mac-Systemschriften› oben und
   https://werkzeuge.goetheanum.ch/schriften-mischen.html mit den gemessenen
   Schnitten ersetzen, ‹vorläufig› entfernen, PDF neu bauen
   (`node tools/build_spickzettel_schriften_mischen.mjs`).
2. **Word:** Vorlage mit drei Formatvorlagen (Text, Titel, Auszeichnung),
   Latein = Hausschrift, Asiatischer Text = Systemschrift nach Tabelle,
   Komplexe Skripts = Noto Hebrew. Mustersätze aus
   `proof_schriftsysteme_mischregel.py` einfügen; ⌘B prüfen (Klar → Laut,
   fremde Schrift folgt); PDF exportieren, eingebettete Schriften
   prüfen (Vorschau › Informationen bzw. `pdffonts`).
3. **Pages:** dieselben Sätze, Absatzstile; prüfen, ob die Systemschrift
   ohne Zutun einspringt und welches Gewicht sie bei Laut nimmt.
4. **InDesign:** Verbundschrift Hausschrift + Systemschrift, Gewicht und
   Grösse nach Regel; PDF/X exportieren, Einbettung prüfen.
5. **Installation ohne Installer:** Haus-ZIP (9 Dateien) per Doppelklick
   und Schriftsammlung, ohne Adminrechte; genauen Wortlaut der Knöpfe
   festhalten; alte Fassung entfernen.
6. **Gegenprobe:** dasselbe Word-Dokument auf einem Gerät ohne die
   Schriften öffnen (Ersatzschrift sichtbar machen), als PDF unverändert.

## Spickzettel (Auftrag 8. 12.)

**Mac-Test 2–4 (10./11. 12.) und Umsetzung 20. 12.:** `docs/befunde/mac-test-2-4/README.md`.
Laut im fremden Text entfällt, Latein dort Ruhig (variabel 380).

Seite bei den Schriften auf werkzeuge.goetheanum.ch, aus
`design-system/starter.html`, Eintrag in `tools.json`, und dasselbe als
PDF (A4, zum Ausdrucken und Herunterladen). Inhalt nur, was der Nutzer
braucht: je Schriftsystem und Hausschnitt der Schnitt am Mac
(Systemschrift bzw. Noto) und im Web; die drei Schritte zum
Installieren; je Programm (Word, Pages, InDesign) wo die fremde Schrift
eingetragen wird; die Downloads. Gemessene Werte erst nach Test 1; bis
dahin als ‹vorläufig› markiert.

**Gebaut 8. 12.:** https://werkzeuge.goetheanum.ch/schriften-mischen.html,
PDF `assets/typografie/Spickzettel-Schriften-mischen.pdf`, gedruckt aus
derselben Seite (`@media print`) mit
`node tools/build_spickzettel_schriften_mischen.mjs`. Nach Test 1 die
Werte in Seite und hier ersetzen, ‹vorläufig› entfernen, PDF neu bauen.
**Erledigt 10. 12.** nach Test 1.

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

1. ~~Auf die Installer verzichten?~~ **Entschieden 8. 12.: ja.**
   ~~Chinesisch, Japanisch, Koreanisch auf dem Mac aus den
   Systemschriften?~~ **Entschieden 8. 12.: ja** (‹em›), dazu ‹Test
   planen! Und es braucht den Spickzettel, das Werkzeug als Webseite bei
   den Schriften und ein PDF zum Ausdrucken/Downloaden.› Testplan unten.
2. **Mischregel so festschreiben und zuerst Chinesisch ins Web?**
   Empfehlung ja; Japanisch und Koreanisch im selben Zug, Hebräisch und
   Georgisch danach in `tokens.css`.
3. **Thai, Devanagari, Armenisch: nur in der Regel, kein ZIP, nicht ins
   Web?** Empfehlung ja; kaum Gebrauch, die Systemschrift reicht.
4. **Gewicht Hebräisch: nach Senkrechtem (Klar = 360) oder nach dem Balken
   (Klar ≈ 430)?** Empfehlung: Senkrechtes; Probe ansehen.
5. **Latein im Haus ergänzen (Vietnamesisch, Pinyin, ʻ) statt mischen?**
   Empfehlung ja; Mischen im Wort geht nicht. Messung und Probe:
   `latein-erweiterung-2026-12-08.md`.

## Z1 umgesetzt (20. 12.): Mac-ZIPs

- **Workflow:** `.github/workflows/schrift-zips.yml` ruft `tools/schrift-zips/bauen.py`
  und legt drei ZIPs ins Release `schrift-zips` (nicht ins Repo). Lauf bei
  Änderung an `Office/`, `Begleitschriften/`, `OFL.txt` und den beiden
  Dateien; auf PRs nur bauen und prüfen, auf `main` auch veröffentlichen.
- **Inhalt:** `Goetheanum-Schriften-Mac.zip` (1,1 MB): 9 Schriftdateien flach
  (Leise, Ruhig, Klar, Deutlich, Laut, Kursiv; Source Sans 3 Regular,
  Semibold, Bold) plus `OFL-Goetheanum.txt`, `OFL-SourceSans3.txt`.
  `Noto-Sans-Hebrew-Mac.zip` (84 KB) und `Noto-Sans-Georgian-Mac.zip` (110 KB):
  Regular, Medium, SemiBold unverändert von Google
  (`fonts.google.com/download/list`, statische Dateien), mit `OFL.txt`.
  CJK: kein ZIP.
- **Seiten:** https://werkzeuge.goetheanum.ch/schriften-installieren.html
  zeigt drei Knöpfe und dieselben drei Schritte wie der Spickzettel
  (https://werkzeuge.goetheanum.ch/schriften-mischen.html § Installieren);
  dort zeigen ‹Hausschrift›, ‹Noto Sans Hebrew/Georgian› auf die ZIPs. PDF neu gebaut.
- **Weitere Systeme (20. 12., Inhaber: Arabisch ausweisen, alle Nicht-Lateinischen leise):** `tools/schrift-zips/zips.json` ist die eine Quelle; `bauen.py` baut daraus die ZIPs, `seite.py` schreibt die Liste «Weitere Schriftsysteme» auf die Seite (Workflow prüft mit `--pruefen`). Neues System: Zeile in die JSON, `python3 tools/schrift-zips/seite.py`. Arabisch (`Goetheanum-Arabisch-Mac.zip`, 5 Schnitte aus `Begleitschriften/`) ist dabei; Kyrillisch steht als Hinweis bei der Hausschrift (in jedem Schnitt enthalten).
- **Windows:** Seite führt keine Windows-Anleitung mehr (Entscheid 8. 12.).
  Der alte Installer-Workflow `schrift-installer.yml` läuft unverändert weiter
  und speist noch das Gesamt-ZIP `Goetheanum-Schriften.zip`
  (https://werkzeuge.goetheanum.ch/schriften.html, Abschnitt Download, nennt
  dort noch ‹Für Mac/Windows installieren›). **Offen, Entscheid des Inhabers:**
  Installer und diesen Abschnitt abschalten oder stehen lassen.
- **Erster Lauf:** Das Release `schrift-zips` entsteht erst beim Merge auf
  `main`; vorher laufen die Knöpfe ins Leere.

### Checkliste Durchlauf am Mac (Inhaber, mit Bildschirmfotos)

Nach dem Merge, wenn der Workflow `Schrift-ZIPs bauen` grün ist. Fotos nach
`docs/befunde/mac-test-z1/`.

1. https://werkzeuge.goetheanum.ch/schriften-installieren.html in Safari öffnen; Knopf ‹Hausschrift laden›: lädt `Goetheanum-Schriften-Mac.zip`.
2. ZIP doppelklicken: Ordner `Goetheanum-Schriften-Mac` in ‹Downloads›, 11 Dateien (9 Schriften, 2 OFL). Foto.
3. Ordner öffnen, ⌘A, Doppelklick: Schriftsammlung öffnet sich. Wortlaut des Knopfs und der Meldung notieren, Foto.
4. ‹Installieren›: erscheint ohne Passwort? Sicherheitsmeldung ja/nein? Foto.
5. Programme neu starten; in Word, Pages, InDesign: Goetheanum Schrift Leise, Ruhig, Klar, Deutlich, Laut, Kursiv und Source Sans 3 im Menü; ⌘B Klar → Laut.
6. Alte Fassung (3.0 aus früherem Installer oder 2.x): in der Schriftsammlung ‹Goetheanum› suchen, alte Einträge löschen; Doppelgänger-Meldung beim Installieren notieren.
7. Hebräisch- und Georgisch-ZIP: laden, installieren; Noto Sans Hebrew und Georgian in Regular, Medium, SemiBold sichtbar? Word › Komplexe Skripts wählbar?
8. Chinesisch, Japanisch, Koreanisch: ohne ZIP lesbar (Systemschriften), Schnitte nach der Tabelle (§ Mac ohne Installer).
9. Seite auf dem Mac in 1280 und schmal (Fenster ziehen): kein Umbruch-Unfall, Knöpfe erreichbar.

## Etappen nach Entscheid

| Etappe | Inhalt | Modell |
|---|---|---|
| Z1 | Mac-ZIPs: Workflow baut Haus-ZIP (9 Dateien) und Noto-ZIPs je Sprache als Release-Anhang; `schriften-installieren.html` auf ZIP und Anleitung umstellen; einmal an einem Mac durchspielen, Bildschirmfotos | Sonnet |
| M1 | `tools/noto_holen.py`; CJK ins Web: Stücke, `schriften-cjk.css`, `:lang` in `base.css`, Probe-Seite; Regel ins Design-System (CHANGELOG) | Opus |
| M2 | Hebräisch, Georgisch in `tokens.css`; Word-Vorlagen: drei Schriftplätze | Sonnet |
| V2 | Latein ergänzen: Haken, Horn, Stapelakzente, ʻ; 78 vietnamesische und 8 Pinyin-Zeichen, alle Schnitte, Variable, Kursive (`latein-erweiterung-2026-12-08.md`) | Opus |
