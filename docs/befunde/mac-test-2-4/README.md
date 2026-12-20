# Übergabe an Session ‹Spickzettel Schriften mischen›

Aus: Mac-Test 2–4 (Desktop-Session mit Computer-Steuerung, 10. 12. 2026).
Repo: phtok/goeloggen. Ziel im Repo: `docs/befunde/mac-test-2-4/`.

## Stand

- Tests 2–4 (Word, Pages, InDesign) abgeschlossen, Befund in
  `~/Documents/Mac-Test/befund.md` (Mac des Inhabers), mit PDFs,
  `pdffonts`-Ausgaben und Bildschirmfotos (`shots/`).
- Zwei Probenblätter (InDesign) und Grauwert-Messung in
  `~/Documents/Mac-Test/probe/`: `probenblatt.pdf` (Titelzeilen, Grösse ×
  Gewicht), `probenblatt-2.pdf` (Fliesstext 10 pt), `grauwert.txt`,
  `grauwert_messen.py`, `kritik.md` (zwei Kritikrunden mit Belegen).
- Inhaber-Urteil 10. 12.: «Latein im chinesischen Text durchweg zu fett;
  Rudolf Steiner springt fett heraus (ja, he, ka).» Die Kritik bestätigt
  das.

## Kernbefunde

1. Word Mac ohne Systemsprache: kein Feld ‹Asiatischer Text› /
   ‹Komplexe Skripts›; Ersatz aus dem Office-Design (MS Mincho, Times New
   Roman, Segoe UI). Word sah neu abgelegte Schriften erst nach Neustart.
2. Pages: Systemersatz; Japanisch aus PingFang SC, Hebräisch Lucida
   Grande, Georgisch Helvetica.
3. InDesign 2027: Menü ‹Verbundschriften› fehlt (vermutlich
   Voreinstellungen › Erweiterte Eingabe/Satz › «Optionen einblenden für
   ostasiatische Sprachen» aus – prüfen). Verbundschrift mit der
   Office-Familie ‹Goetheanum Schrift› (Klar/Laut) war zuerst ungültig und
   liess InDesign beim Zuweisen abstürzen; nach Neustart gültig.
   World-Ready-Setzer und Kinsoku per Skript nicht setzbar.
4. Gewichtstabelle vom 9. 12. (Stammbreite) ist für die fremde Schrift
   ungefähr richtig, die Grösse nicht (CJK 92–95 %, he 93 %, ka 88–93 %).
5. Neue Regel: **Latein folgt der fremden Schrift, eher darunter, nie
   darüber.** Latein im CJK-Fliesstext Ruhig 350 bis ~400 (variabel);
   he ~420, ka ~430. Auszeichnung: in zh/ja keine Fettung für Namen,
   Werktitel in 《》/『』; wenn fett, Latein Deutlich 580 statt Laut 680.
   Hebräisch: Fett ist üblich, Latein 560–580.

## Offene Fragen an den Inhaber

- Probenblatt 3 mit Latein in Ruhig 350 / variabel 380–420 und
  Auszeichnung Deutlich 580 bestätigen lassen (vor jeder Tabellenänderung).
- Chinesisch Klar: Regular bestätigt? (Light von allen Kritikern
  verworfen.)
- Word: Vorlage (.dotx) mit gesetzten eastAsia-/cs-Schriften testen
  (Feld fehlt in der Oberfläche, Vorlage trägt es vielleicht trotzdem).

## Was wohin

| Ergebnis | Ziel |
|---|---|
| Befund, PDFs, Kritik | `docs/befunde/mac-test-2-4/` |
| Neue Mischregel, Tabelle | `schriften-mischen.html`, `assets/typografie/Spickzettel-Schriften-mischen.pdf` |
| Fahrplan | `docs/befunde/schriftsysteme-3.0-2026-11-26.md` (Etappe für Mischregeln/Vorlagen ergänzen) |
| Web | `tokens.css`: `:lang()`-Regeln, `text-autospace`, Latein-wght je Sprache |
| Vorlagen | Word .dotx je Sprache; InDesign-Vorlage mit Verbundschriften und Absatzformaten |

## Arbeitsweise

Antwort zuerst; Tabellen für Vergleiche; nichts ins Repo ohne Freigabe
des Inhabers; Sichern-Dialoge am Mac kann Claude nicht bestätigen.

## Nachtrag 11. 12. 2026: Probenblatt 3 (Latein in fremdem Text)

Dateien in `~/Documents/Mac-Test/probe/`: `probenblatt-3.pdf` + `.indd`,
`grauwert-3.txt/.json`, `grauwert_messen_3.py`, `kritik-3.md`,
`bau-3/` (Baudaten: Texte, Schriftläufe).

- Installiert: Goetheanum Variabel **3.0** (`~/Library/Fonts`), 2.8 entfernt
  (Kopie in `Mac-Test/alt-2.8/`). InDesign sieht sie nach Neustart.
- Variable Zwischenwerte in InDesign per Skript: `appliedFont` =
  ‹Goetheanum Variabel›, dann `designAxes = [380]`. Ein Test mit
  verstecktem Neudokument (`documents.add({showingWindow:false})`) liess
  InDesign abstürzen – vermeiden.
- **Schriftbefund:** U+2009 in Goetheanum Schrift 3.0 (statisch, variabel,
  Office) = 0,2 Geviert, nicht ⅛ (Kursiv: 0,125). U+200A = 0,1. InDesign
  nimmt die Breite aus der Schrift; `~<` ergibt damit ⅕. Probenblatt 2 war
  davon betroffen. Für `text-autospace`/Vorlagen: U+2009 in der Schrift auf
  125 Einheiten ändern oder Abstand anders setzen.
- Kritik-Ergebnis (Startwerte, Inhaber entscheidet am Druck): Latein im
  Fliesstext zh 400, ja/ko 380–400, he 350 (oder Hebräisch 95–96 %),
  ka 400–420 bei 93 % (88 % verworfen). Auszeichnung: (a) ohne Fett
  überall; wenn fett, Deutlich 580 bzw. he 560 + SemiBold. **Laut 680 nie.**
  Die Tabelle «he ~420, ka ~430» ist zu schwer.
- InDesign › Voreinstellungen › Erweiterte Eingabe: Dialog per
  Hintergrundsteuerung nicht sichtbar gemacht. Indiz: Menü ‹Schrift› hat
  keine Einträge ‹Verbundschriften›, ‹Kinsoku›, ‹Mojikumi› → Optionen für
  ostasiatische Sprachen wahrscheinlich aus. Nicht umgestellt.
- Weiter offen: Transkription von Eigennamen, Motto-Klammern, he-Datum
  «7–4» (bidi), siehe `kritik-3.md`.

## Nachtrag 11. 12. nachmittags: Schlussrunde (11. 12. 2026, Nachmittag) und Entscheid des Inhabers

Drei Kritiken auf der korrigierten Fassung (v1). Uneinig waren sie bei den
Grundwerten: Grauwert (Strichstärke) CJK 380, he 400, ka 420; Grösse/Abstände
CJK 400, he 350, ka 400. Einig: (a) ist die Regel, Laut 680 entfällt, ⌘B wird 580,
Titel zweizeilig, he «7–4» in Sichtreihenfolge ist korrekt (Akademie, UAX #9),
U+2009 bleibt in der Schrift bei ⅕ (Unicode), das ⅛ setzt die Vorlage.

**Entscheid Inhaber:** Latein 380 in zh-Hans, zh-Hant, ja, ko (R3) und he (R3);
ka Klar 440 bei 93 % (R1). Restliche Empfehlungen eingearbeitet.

Fassung v2 (`probenblatt-3.pdf/.indd`; v1 als `-v1` aufbewahrt):
- gewählte Zeilen markiert «gewählt»; A-Zeilen auf diesen Grundwerten;
  (b) Deutlich 580 mit regulären Klammern; he-A4 gestrichen; A3 nur Referenz.
- Motto: zh-Hans “”, zh-Hant/ja 「」, ko ‘ ’; he schliessend ” (U+201D).
- Titel zweizeilig, fremder Titel PingFang Semibold / Hiragino W6.
- ja: Hiragino Sans liefert halbbreite Satzzeichen (auch mit Japanese
  Composer, palt aus, Mojikumi nicht setzbar). Behelf: Laufweite +500 an
  、。：（）「」. In einer Vorlage mit sichtbaren CJK-Optionen über Mojikumi lösen.
- «Rudolf Steiner», ー/kleine Kana und ‘땅의 미래’ gegen Umbruch gebunden.
- ko/he/ka: Adobe Ein-Zeilen-Setzer (gleiche Werte → gleicher Zeilenfall).
- Zeilenabstandsmodell überall «Roman» (Etikett → erste Zeile einheitlich).
- PDF ohne fehlende Glyphen (Exportwarnung «fehlende Glyphen» kam von 「」 in
  den Hinweiszeilen in der Hausschrift; behoben).
- Grauwert v2 in `grauwert-3.txt` (v1: `grauwert-3-v1.txt`).
- Offen für spätere Vorlagen: Namensumschrift bei Erstnennung
  (Landesschrift + Latein in Klammern), Kursiv-U+2009 auf 200 angleichen.

## Umsetzung 20. 12. 2026 (Session ‹Spickzettel Schriften mischen›)

Entscheid des Inhabers (‹ja› auf die Empfehlung):

- **⌘B bleibt Laut** im Office-Trio; die Schriftfamilie wird nicht
  umgebaut (beträfe jeden Text im Haus). Der Spickzettel sagt für
  fremden Text: Auszeichnung Deutlich aus dem Menü, nicht ⌘B, Laut nie.
- **Latein im fremden Text in Word und Pages: Ruhig 350** (380 gibt es
  nur variabel, also in InDesign); Georgisch Klar 440.
- Hebräisch Auszeichnung: Noto Sans Hebrew SemiBold (statt Medium).
- Spickzettel https://werkzeuge.goetheanum.ch/schriften-mischen.html und
  PDF nachgeführt: Rollen Text, Latein im Text, Auszeichnung, Latein
  ausgezeichnet; Word (Systemsprache), Pages (Ersatzschrift), InDesign
  (Menü einblenden, Grössen).

Offen: Grösse im Web (Tabelle dort noch 100 % für CJK, Druck 92–95 %);
die Test-Dateien (PDFs, Bildschirmfotos, Kritik) liegen nur auf dem Mac
in `~/Documents/Mac-Test/` und sind nicht im Repo; Word-Vorlage .dotx mit
gesetzten eastAsia-/cs-Schriften; U+2009 in der Kursive.
