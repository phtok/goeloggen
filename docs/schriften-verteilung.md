# Schriften für alle: Verteilung, Begleitschriften, Lesegrenze

Stand 8. 11. 2026 (Setup-Apps für Windows und Mac). Auftrag des Inhabers (30. 10.): die Installation der
Schriften für alle Nutzenden so einfach wie möglich machen. Gedächtnis der
Session `session_01T4o46dFfUS14G6XEbxFo2k`; die Folge-Sessions lesen hier.

## Erledigt

- **Installer-Skripte** (PR #722): `assets/fonts/goetheanum/Installer/`
  (`windows.ps1`, `mac.sh`, `README.md`). Entfernen jede alte
  Goetheanum-Schrift, installieren das Office-Set v2.8 inkl. Icons und Pfeile,
  die variable Schrift auf Wunsch. IT-Variante `-AlleBenutzer`/`--alle`.
  Getestet nur simuliert (pwsh unter Linux mit nachgebauter Registry, bash mit
  umgebogenen Ordnern), **nicht auf echtem Windows/Mac**.
- **Begleitschriften** (8. 11.): `assets/fonts/goetheanum/Begleitschriften/`,
  Bau `tools/goetheanum-fontfix/build_begleitschriften.py` (zweiter Lauf
  bitgleich), auch im Paket-ZIP.
  - Source Sans 3 statisch, Adobe 3.052R unverändert: Regular, It, Bold,
    BoldIt (Familie «Source Sans 3») und Semibold, SemiboldIt (bei Adobe schon
    eigene Familie «Source Sans 3 Semibold»). Im Installer **Standard**.
  - ~~Goetheanum Kyrillisch~~ (Regular, Bold, aus Titillium Web [RUS]):
    **entfallen mit Fassung 2.97** (7. 12., Etappe K3). Kyrillisch steckt in
    der Hausschrift; die Installer räumen die alte Begleitschrift ab,
    `-Kyrillisch`/`--kyrillisch` wird angenommen und ist ohne Wirkung.
  - **Goetheanum Arabisch** (27. 11., Etappe A1, `build_arabisch.py`): aus
    Cairo variabel auf der Hausachse (Flüstern 190 bis Schreien 725, `avar`
    nach Stamm), fünf Office-Schnitte im Trio wie das Haus: Klar, Laut als
    Fett, Leise als Kursiv; Ruhig und Deutlich eigene Familien. Die Installer
    legen die fünf mit `-Arabisch`/`--arabisch` ab, die variable dazu mit
    `-Variabel`/`--variabel`. Die alten `GoetheanumArabisch-Regular/-Bold.ttf`
    räumt das Aufräumen ab (Muster `*goetheanum*`).
  - Aufräumen erfasst jede Kopie von Source Sans 3 (auch die variable und die
    fehlerhaft benannte `Fallback/SourceSans3-Regular.ttf`, intern
    «ExtraLight»), Source Sans Pro nicht. Systemweite Source Sans 3 ohne
    Adminrechte bleibt stehen.
  - Simuliert wie oben, je vier Fälle; nicht auf echten Geräten.

- **Setup-Apps** (8. 11.): Windows `.exe` (Inno Setup,
  `tools/schrift-installer/windows.iss`) und Mac `.pkg` (pkgbuild/productbuild,
  `tools/schrift-installer/mac/`), gebaut von
  `.github/workflows/schrift-installer.yml`, Schriften aus dem Repo-Stand.
  Beide rufen die Skripte auf (Windows `-OhneRueckfrage -Quelle`, Mac
  `--alle --quelle`). Jeder Lauf installiert die frische App zweimal auf dem
  Runner (mit Zusatz, dann ohne) und prüft Dateien, Registry, Entfernen der
  alten Fassung und Behalten des Zusatzes. Auf `main` ins Release
  `schrift-installer`; `deploy-pages.yml` legt sie nach
  `assets/fonts/goetheanum/Installer/`. Seite:
  https://werkzeuge.goetheanum.ch/schriften-installieren.html (erkanntes
  System zuerst), verlinkt aus `schriften.html` § Download.
  - Windows: pro Benutzer ohne Adminrechte; fragt vor dem Installieren nach
    offenen Programmen (WMI); Code 2 (alte Fassung für alle Benutzer) und 1
    erscheinen als Meldung.
  - Mac: für alle Benutzer (`/Library/Fonts`), braucht das Passwort eines
    Admins. Zusätze als Auswahl; je Zusatz ein leeres Paket, das eine Marke
    in `/var/root` setzt, das unsichtbare letzte Paket liest sie und ruft
    `mac.sh` auf.
  - **Unsigniert:** SmartScreen bzw. Gatekeeper warnen; die Seite sagt, wo
    man trotzdem öffnet. Nach der Signatur diese Schritte von der Seite
    nehmen.

## Entschieden (Inhaber, 30./31. 10.)

- Terminal-Einzeiler taugen **nicht** für die Mitarbeitenden. Sie kennen nur
  Knöpfe und Apps. Die Skripte bleiben Werkzeug der IT und Motor der Installer.
- **Weg 2: echte Installer** (Windows `.exe`, Mac `.pkg`), signiert, mit einer
  Seite auf werkzeuge.goetheanum.ch, die das System erkennt und einen Knopf
  zeigt. Mac-Signatur: ein Kollege hat ein Apple-Developer-Konto (Hinweis:
  zeigt seinen Namen als Entwickler, wenn es ein persönliches Konto ist).
  Windows-Signatur offen (Vorschlag: Microsoft Trusted Signing).
- **Weg 1 (M365 Brand Center) und Weg 3 (IT-Verteilung über MDM):** Der Inhaber
  fragt bei der EDV nach (Mail entworfen, 31. 10.). Einige Rechner werden eng
  betreut, andere gar nicht.
- **Variable Schrift** nicht im Standard, nur als Zusatz für die Gestaltung.
- **Source Sans 3 fest ins Paket**, damit die Vorlagen sie verwenden können.
  Statische Schnitte aus dem Netz holen: Adobe-Release `3.052R`
  (`TTF-source-sans-3.052R.zip` auf github.com/adobe-fonts/source-sans).
- **Kyrillisch und Arabisch zur Auswahl im Installer** (Kyrillisch seit 2.97 in
  der Hausschrift, siehe oben), repariert und in unser
  Namenssystem eingebaut: **Goetheanum Kyrillisch** (aus Titillium Web [RUS]),
  **Goetheanum Arabisch** (aus Cairo, statisch instanziiert). Rechtlich ok:
  OFL, kein Reserved Font Name bei Titillium und Cairo, fsType 0; Copyright und
  Lizenz bleiben, Herkunft im Namens-Eintrag vermerken.

## Entschieden (Inhaber, 31. 10.)

- **Source Sans 3 wird nicht umbenannt.** Sie bleibt unverändert (Adobe-Dateien
  3.052R); der fremde Name hält sie davon ab, die Hausschrift zu ersetzen.
- **Office-Regel** im Grundsatz ja, aber noch **nicht** ins Regelwerk: erst den
  Noto-Vergleich (Vergleichsseite Schriftsysteme) abwarten. Entwurf:
  «In Office-Dokumenten trägt die Goetheanum Schrift alles, was als Sprache
  gelesen wird: Titel, Lede, Fliesstext. Source Sans 3 steht nur, wo Text zu
  Daten wird: Tabellen, Formularfelder, Legenden, Fussnoten. Die Vorlagen geben
  das über Formatvorlagen vor.» Die genaue Fliesstext-Grenze liefert der
  Lesetest.

## Befunde

- **3.0 (26. 11.):** Entscheidvorlage Kyrillisch in die Hausschrift,
  Arabisch als variable Schwesterdatei, Griechisch offen:
  `docs/befunde/schriftsysteme-3.0-2026-11-26.md`.

- Die Hausschrift deckt **kein** Griechisch (1/57), Kyrillisch, Hebräisch,
  Arabisch; Vietnamesisch nur 4/90. Source Sans 3 deckt Griechisch und
  Kyrillisch für den Lesetext.
- Titillium Web hat nur Latein; die einzige Erweiterung ist Kyrillisch
  (Daymarius). Für Hebräisch, Georgisch, Armenisch, Griechisch gibt es keine
  Titillium-Fassung.
- Landwirte-Vorlage `apps/lt-reader/vorlage/LT27-Reader.idml`: Chinesisch in
  PingFang HK/SC (49 Stellen, Apple-Systemschrift, fehlt auf Windows, nicht
  weitergebbar), Source Han Sans (2 Stellen). Empfehlung: **Source Han Sans**
  (Adobe, OFL, Schwester von Source Sans 3), im Installer zur Auswahl.

## In Arbeit (eigene Sessions, 31. 10.)

1. **Vergleichsseite Schriftsysteme** (Treibhaus) — **steht**, wartet auf die
   Wahl des Inhabers: https://werkzeuge.goetheanum.ch/begleitschriften.html
   Je Kandidat Titel (Schnitt nächst Deutlich 580) und Absatz, neben
   lateinischem Titel in der Hausschrift und Absatz in Source Sans 3.
   Subsets selbst gehostet unter `assets/fonts/schriftsysteme/` (Bau:
   `tools/schriftsysteme-probe.py`, nach Text-Änderung neu laufen lassen);
   Lizenz und Reserved Font Name je Kandidat in
   `assets/fonts/schriftsysteme/LIZENZEN.md`.

   | System | Kandidaten | Empfehlung (Session, 31. 10.) |
   |---|---|---|
   | Griechisch | Source Sans 3, Fira Sans, Commissioner, IBM Plex Sans | Titel **Fira Sans** (schmal, technisch, trägt wie die Hausschrift), Lesetext Source Sans 3 |
   | Hebräisch | Assistant, Heebo, IBM Plex Sans Hebrew, Noto Sans Hebrew | **Assistant** für Titel und Text (Latein = Source Sans); Heebo, falls der Titel kräftiger sein soll |
   | Georgisch | Noto Sans Georgian, FiraGO, Google Sans | **FiraGO** (eine Familie mit Fira Sans; Georgisch von Akaki Razmadze) |
   | Armenisch | Noto Sans Armenian, Mardoto, Google Sans | **Noto Sans Armenian** |
   | Chinesisch | Source Han Sans SC, Source Han Serif SC, ZCOOL XiaoWei | **Source Han Sans SC** |
   | Japanisch | Source Han Sans JP, Zen Kaku Gothic New, IBM Plex Sans JP, BIZ UDPGothic | **Source Han Sans JP**; BIZ UDPGothic, wenn proportionale Kana gewünscht |
   | Koreanisch | Source Han Sans KR, IBM Plex Sans KR, Gothic A1 | **Source Han Sans KR** |

   Begründungen und Vorbehalte:
   - Source Han Sans deckt alle drei CJK-Sprachen in einer Familie (als
     Super-OTC eine Datei) und ist die Schwester von Source Sans 3.
   - Google Sans ist OFL, trägt aber sichtbar Googles Markenbild — für das
     Goetheanum nur als Notlösung.
   - Mardoto (Apache 2.0, Roboto-Latein) zeichnet das grosse Հ wie Յ; von
     Armenisch-Lesenden prüfen lassen, bevor es infrage kommt.
   - ZCOOL XiaoWei hat nur einen Schnitt und setzt westliche Satzzeichen —
     Displayschrift, kein Lesetext.
   - Reserved Font Names: «Source» (Source Sans 3, Assistant, Source Han Sans
     SC/JP/KR), «Plex» (alle IBM Plex). Im Installer darum nur unveränderte
     Originaldateien; die Probe-Subsets heissen intern «Probe …».
   - **Mustertexte** (Übersetzung von ‹Goetheanum – Freie Hochschule für
     Geisteswissenschaft› und einem Satz über Sitz und Veranstaltungen) sind
     von der Session übersetzt, **nicht** von Muttersprachlern geprüft. Vor
     jeder Verwendung ausserhalb der Probe gegenlesen lassen, besonders
     Georgisch und Armenisch.
2. **Lesetest Hausschrift vs. Source Sans 3** (Treibhaus, gebaut 31. 10.):
   `apps/lesetest/` – Test (`index.html`), Druckbogen (`druck.html`),
   Auswertung (`auswertung.html`, mit `?demo` Beispieldaten). Speicher:
   `services/lesetest/schema.sql` (Tabelle `lesetest_durchgang`, RPCs
   `lesetest_beginnen`/`_abgeben`/`_ergebnisse`), angewandt vom Workflow
   `lesetest-schema.yml`; Tabelle vom Inhaber freigegeben (31. 10.).
   - **Entscheid Inhaber (31. 10.):** Längen ≈80/250/500/1000 statt
     80/250/600/1500, damit es etwa zehn Minuten bleibt (sonst ≈15).
   - **Texte:** acht Kurzprosa-Stücke von Franz Kafka (gemeinfrei), je zwei
     pro Länge mit ähnlichem LIX (33–49): Kleine Fabel (76 Wörter) /
     Zerstreutes Hinausschaun (86); Der Fahrgast (232) / Eine kaiserliche
     Botschaft (320); Die Sorge des Hausvaters (472) / Vor dem Gesetz (585);
     Ein Besuch im Bergwerk (875) / Kinder auf der Landstraße (1071).
     Vorlagen Project Gutenberg (eBooks 21989, 23532) und Wikisource. Wortlaut
     und Schreibweise (ß) wie Vorlage, Anführung ‹…› und Striche nach G16/G18.
     Je Text drei Fragen; dazu ‹Kannte ich schon› (z. B. Vor dem Gesetz), die
     Auswertung lässt solche Texte wahlweise weg.
   - **Plan:** acht Gruppen (`plan.js`). Längen kurz → lang, je Person zwei
     Texte in jeder Schrift; jede Kombination Text × Schrift je Länge kommt
     über die Gruppen gleich oft vor. Bildschirm: die Datenbank gibt die
     am wenigsten belegte Gruppe. Papier: Bogennummer = Gruppe; die Person
     drückt am Telefon Start und Ende und beantwortet dort die Fragen.
   - **Gleich gemacht:** Grad `--t-body`, Zeilenhöhe `--lh-body`, Laufweite
     wie `body`; Gewicht Klar 440 ↔ Source 400 (Stamm 33 ↔ 34 px bei 400 px
     gemessen); x-Höhe gleich über `size-adjust` in `tokens.css`.
   - **Abweichung, Befund fürs Fundament:** gleiches Mass in **Zeichen**, nicht
     `--measure`. 62ch ergeben in der Hausschrift **89 Zeichen** je Zeile
     (ihre Null ist breit, `ch` misst die Null), in Source 70. Der Test setzt
     beide auf 70 Zeichen (Klar 29 em, Source 31.5 em). Folge fürs Haus:
     `--measure` ist für Fliesstext in der Hausschrift rund ein Viertel zu
     breit. Nicht geändert, wartet auf den Inhaber.
   - Auf dem Telefon füllen beide die Breite; dort fasst die Zeile in Klar
     etwa 50, in Source etwa 46 Zeichen.
   - **Ausschluss in der Auswertung:** unter 40 oder über 800 Wörter je
     Minute, oder mehr als ein Fünftel der Lesezeit im verborgenen Tab.
   - **Offen:** Einladung verschicken (Text im PR), Bogen 1–8 drucken für die
     Papiergruppe, nach 20–30 Durchgängen auswerten und dem Inhaber eine
     Regel «ab etwa N Wörtern Source Sans 3» vorschlagen (nicht ins
     Regelwerk ohne Freigabe).
3. **Noto als Lesetext für alle Schriftsysteme** (Treibhaus, Frage des
   Inhabers 31. 10.): https://werkzeuge.goetheanum.ch/lesetext-noto.html
   Köpfe in der Hausschrift, darunter Lesetext in Source Sans 3 und Noto,
   gleicher Grad, zehn Systeme (Latein, Griechisch, Kyrillisch direkt
   nebeneinander; sonst Latein-Source neben dem Noto-System).
   - **Befund Abdeckung:** Noto (Google, seit 2012) deckt rund 150
     Schriftsysteme; Source Sans 3 nur Latein, Griechisch, Kyrillisch
     (und Vietnamesisch). Noto Sans CJK **ist** Source Han Sans (Adobe und
     Google gemeinsam), also für CJK keine Wahl zwischen beiden.
   - **Befund Bild:** Noto Sans ist keine Einzelzeichnung, sondern eine
     Sippe vieler Entwerfer mit abgestimmten Massen. Das Latein läuft
     beim gleichen Grad sichtbar **grösser und breiter** als Source Sans 3
     (höhere x-Höhe, offenere Weiten): derselbe deutsche Absatz in 18 px
     ist in einer Zeile 1775 statt 1573 px lang, **13 % mehr Platz**
     (gemessen 31. 10.). Noto Sans Arabic wirkt dagegen klein.
   - **Empfehlung der Session:** Source Sans 3 bleibt die Lese-Grotesk für
     Latein, Griechisch, Kyrillisch (schmaler, näher an der Hausschrift,
     schon im Fundament). Noto ist die Reserve für jedes System, das
     Source nicht hat (Hebräisch, Arabisch, Georgisch, Armenisch …), und
     für CJK ohnehin dasselbe wie Source Han Sans. Entscheid beim Inhaber.
   - Neue Probeschnitte: `notosans`, `notoarabic` (OFL, kein RFN laut
     google/fonts), in `LIZENZEN.md` nachgetragen.

3. **Schriftgrenze** (Treibhaus, gebaut 31. 10.): Blick-Werkzeug ohne Test
   und ohne Datenbank, Anschauungsmittel für das Lesbarkeits-Skillset:
   https://werkzeuge.goetheanum.ch/apps/schriftgrenze/
   Goetheanum (Ruhig/Klar/Deutlich) und Source Sans 3 nebeneinander, gleich
   gesetzt wie im Lesetest. Pillen: Länge (Satz, Absatz, ≈250/500/1000
   Wörter, Texte aus `apps/lesetest/texte.js`), Grösse (14–24 px, Haus =
   `--t-body`), Mass (70 Zeichen oder `--measure`), Grund (hell/dunkel).
   Je Spalte gemessen: Zeichen je Zeile (Median der vollen Zeilen). Zustand
   steht in der Adresse (`?laenge=…&grad=…&mass=…&schnitt=…`), ein Blick ist
   so teilbar. Druck: A4 quer, dasselbe Paar in 9/10/11/12 pt.
   - **Gegenüber** wählbar (31. 10., Wunsch Inhaber): Source Sans 3, Noto
     Sans oder Noto Serif (Regular, Latein-Subset, OFL, selbst gehostet in
     `assets/fonts/vergleich/`, nur für diese Seite). x-Höhe auf Goetheanum
     geglichen (536 → 500: `size-adjust` 93.3 %). Je Zeichen gemessen über
     alle acht Texte: Klar 0.415 em, Source 0.451, Noto Sans 0.464, Noto
     Serif 0.473; das 70-Zeichen-Mass rechnet damit.
   - Auf 1280 px reicht die Breite bei Grösse Haus für das 70-Zeichen-Mass
     gerade (Klar 70, Source 67); bei 24 px und beim Hausmass begrenzt die
     Spalte, die Ablesezeile zeigt es ehrlich.

## Nächste Schritte hier (Installer-Strang)

1. ~~Begleitschriften bauen und in die Skripte~~ (erledigt 8. 11.).
2. ~~Installer-Apps über GitHub Actions~~ (erledigt 8. 11., unsigniert).
3. ~~Installationsseite mit einem Knopf je System~~ (erledigt 8. 11.).
4. Auf echten Geräten von Mitarbeitenden ausprobieren lassen (ein Windows
   ohne Adminrechte, ein Mac mit altem Stand).
5. Signieren, sobald die Konten geklärt sind: Mac Developer ID Installer
   (`productsign`) und Notarisierung, Windows Trusted Signing. Braucht
   Secrets → vor dem Merge fragen. Danach die Warn-Schritte von der Seite.
6. ~~Mac-Paket auch «nur für mich»~~ (erledigt 25. 11., Entscheid des
   Inhabers): `enable_currentUserHome` neben «für alle Benutzer». Der Weg
   läuft als Benutzer, ruft `mac.sh --nur-ich` und installiert nach
   `~/Library/Fonts`. Grenze: eine alte Fassung in `/Library/Fonts` kann er
   nicht entfernen; `mac.sh` meldet sie und lässt sie stehen (auf
   https://werkzeuge.goetheanum.ch/schriften-installieren.html gesagt). Im
   CI geprüft als dritter Lauf (`installer -target CurrentUserHomeDirectory`).
