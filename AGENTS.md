# Arbeitsregeln für dieses Repository

## Zwei Werkstätten, eine Quelle (seit 16. 9. 2026)

Dieses xDev-Projekt («Grafik-Werkstatt») ist eine Arbeitskopie des Repos
https://github.com/phtok/goeloggen – mit vollem Verlauf, Remote `github`.

- **Veröffentlicht wird weiterhin über GitHub:** `main` dort treibt GitHub
  Pages (https://werkzeuge.goetheanum.ch) und die Supabase-Edge-Functions
  (`.github/workflows/`). Arbeit aus dieser Werkstatt ist erst live, wenn sie
  nach `github/main` gepusht ist. Dafür liegt ein Fine-grained-PAT (nur dieses
  Repo, Contents R+W) als `GITHUB_TOKEN` in `.env` – nie im Code, nie im Chat.
- **Die Vorschau hier** zeigt die Wurzel-`index.html` des rohen Repo-Stands,
  wie der Branch-Lauf von Pages. Erzeugte Pfade (Abschnitte aus
  `sektionen.json`, Kurz-Adressen je Werkzeug) sind eingecheckt und gelten
  darum auch hier. Neu erzeugen nach Änderung von `sektionen.json`/`tools.json`:
  `python3 tools/build_sections.py .` und `python3 tools/build_tool_aliases.py .`
- **Ablage nach Plattform-Konvention:** `CLAUDE.md` ist ein Link auf diese
  Datei; Skills wohnen in `project-skills/` (`.claude/skills` und
  `.agents/skills` zeigen dorthin). Die Agenten bleiben in `.claude/agents/`.
- Der Abschnitt «Pull Requests» unten gilt für Arbeit direkt im GitHub-Repo.
  Hier faltet die Plattform jede Sitzung selbst nach `main`; der Prüf-Hook
  (`git config core.hooksPath tools/hooks`) läuft auch hier bei jedem Commit.

## Sparsamer Claude-Verbrauch (Beschluss 29. 8. 2026)

Claude-Kapazität ist knapp; jeder Subagent baut einen eigenen, teuren
Kontext auf. Zwei Regeln für jede Session: Subagenten standardmässig auf
Sonnet starten (`model: "sonnet"` im Agent-Aufruf, seit 28. 9. 2026 ist das
Sonnet 5.5; das grosse Modell, derzeit Opus 5.5, nur für Architektur,
kniffliges Debugging oder adversariales Review grosser Änderungen). Und kein Personalaufmarsch für Einzeiler: Konrad
(`korrektor-goeloggen`) und Martha (`metteurin-goeloggen`) werden nur bei
inhaltlicher Satz- oder Gestaltungsarbeit gerufen — nicht für Tippfehler
oder Doku-Einzeiler; die Prüfmaschinen (Hook + CI) laufen ohnehin.

## Typografie ist verbindlich — keine freihändigen Griffe

**Vor jeder Satz-, Seiten- oder Gestaltungsarbeit** (HTML-Seiten, Specimen,
Mockups, PDFs, Beipackzettel) zuerst die Hausregeln lesen und befolgen:

- `assets/typografie/goetheanum-typo-tokens.json` → `$regeln` (Quelle der Wahrheit)
- `assets/typografie/typo-regeln.yaml` (ausführbar: `erkennen`/`korrektur`)
- gesetztes Referenzdokument: `typografie.html`

**Beim Gestalten die betroffenen Regel-IDs nennen** (z. B. „Kicker normal,
nicht versal — G05"). Im Zweifel **fragen**, nicht erfinden.

### Kardinalregeln (nicht verletzen)
- **G01** Einfachauszeichnung: Hervorhebung IM Fließtext ändert **genau ein**
  Merkmal (Gewicht ODER Größe ODER Farbe ODER Einzug). Strukturebenen (Titel,
  Lede, Legende, Tabellenkopf) sind eigene Hierarchie, davon ausgenommen.
- **G03** Weglassen: jede entbehrliche Auszeichnung entfällt.
- **G05** Betont wird mit **Laut** — **nie** durch Unterstreichen, Sperren oder
  **VERSALIEN**.
- **G23** Versalien per Laufweite sperren, nie mit Leertasten.
- **G25** Ziffern: in Tabellen tabellarisch (tnum), rechtsbündig, exakt
  untereinander — nie mit Leerzeichen ausrichten.

### Ausdrücklich verboten ohne Regeldeckung
Initialen/Drop-Caps, Versal-Auszeichnung, Sperren oder Unterstreichen als
Hervorhebung, zwei Merkmale gleichzeitig im Fließtext, Schmuck. **Wer eine
Auszeichnung weglassen kann, lässt sie weg.**

### Wenn eine Regel der Schrift widerspricht
Die 3.0-Schrift hat Funktionen erhalten, die ältere Regeln (noch) anders
beschreiben. Solche Widersprüche **melden und vom Auftraggeber entscheiden
lassen** — das Regelwerk **nicht** eigenmächtig umschreiben.

### Barrierefreiheit ist verbindlich (WCAG 2.2 AA)
**Seit dem 8. August 2026 gemessen, nicht behauptet:** `node
tools/barrierefreiheit.mjs` (Regel **DS08**) lädt jede Seite des
Geltungsbereichs in Chromium auf 390 px und 1440 px und lässt `axe-core` die
normativen Kriterien prüfen. Das ganze Haus dauert rund zwei Minuten (vier
Fenster zugleich) und läuft darum **nicht** im Commit-Hook, sondern als
eigener Job in `pruefmaschinen.yml` — **berichtend, nicht blockierend**
(Rückstand seit 18. 10. 2026 abgetragen, Entscheid: kein Tor). Dafür gibt er
bei jedem Fund **Bescheid**: auf dem PR als Kommentar, auf `main` als Issue
mit Label `barrierefreiheit`, das sich bei Grün selbst schliesst. Ein
PR misst dort nur die Seiten, die sein Unterschied berührt (`--seit`,
Sekunden); `main` misst alles. `--seite <pfad>` prüft eine einzelne Seite,
`--regel <id>` nur eine Regelsorte.

Für jede Web-Oberfläche gilt, geprüft (Kontraste rechnen, nicht schätzen):
- **B01 Kein dunkler Text auf farbigem Grund.** Auf Blau/Gold/Grün steht
  **Weiss** (`--on-accent`). Auswahl-Pille = dunkles Gold + Weiss (≥4.5:1),
  Aktion = volles Blau + Weiss. Nie Schwarz auf Farbe.
- **B02 Kontrast** (WCAG 1.4.3/1.4.11): Lesetext ≥ **4.5:1**, grosse/fette
  Schrift und UI-/Grafik-Ränder ≥ **3:1**. `--muted` nur dort, wo es das hält.
- **B03 Mindestgrössen (inklusiv, Stand 2026):** Fliesstext **≥16px**
  (Standard **18–20**, `--t-body`), Meta/Label **≥15** (`--t-small`), nichts
  Lesbares **unter 14** (Floor `--t-micro`). Eingabefelder **≥16px** (sonst zoomt
  iOS). Norm: ‹bei 16 beginnen und hochskalieren› – feste px unter 14 = DS03-Fehler.
- **B04 Fingerziele ≥44px** (`--tap`; WCAG 2.2 SC 2.5.8 fordert ≥24, wir geben 44);
  Zeilenhöhe Lesetext **≥1.5** (`--lh-body` 1.6). Layout muss erhöhte Laufweiten
  überstehen (WCAG 1.4.12): Container in `ch`/`%`, nicht in festen px-Höhen.
- **B05 Hell/Dunkel** kommt allein aus den Tokens; Flächen tokenisieren
  (`--paper`/`--field-bg`/`--bar-bg`), nie `#fff` hart verdrahten.

### Grenzen der Hausschrift (bewusst einsetzen)
Goetheanum ist **Display** – die **Stimme**. Sie trägt alles, was als **Sprache**
gelesen wird: Titel, Kicker, Lede, **Fliesstext** und erklärende Hinweise. Die
Lesbarkeit bei normalem Grad kommt aus den **Faktoren**, nicht aus einem
Schriftwechsel: Zeilenhöhe **≥1.6** (`--lh-body` 1.66), Lesemass **66 Zeichen**
(`--measure`), Schnitt **Klar**, Betonung **Laut** (nie Leise im Lesetext).

**Die Schrift-Grenze – wo Lesbarkeit über Identität geht:** wo Text zu **Funktion
und Daten** wird und klein/konventionell gelesen wird, trägt die Lese-Grotesk
**Source Sans 3** (`--font-text`): **Label, Wert/Readout, Meta/Legende,
Badge/Chip, Formularfelder, Tabellen**. Das ist im Fundament (`base.css`) so
verdrahtet – nicht je Seite entscheiden.
- **Textmasse (Entscheid 5. 11. 2026):** die Hausschrift trägt Text **bis ein
  Absatz am Stück (rund 100 Wörter)**; ab dem **zweiten Absatz Fliesstext**
  läuft er in `.prose` (Source Sans 3). Grund ist die Form, nicht der Grad:
  Klar ist eng gezeichnet, gleich gross und gleich dunkel wie Source
  (`docs/messung_lesbarkeit-schriften.md`). Die Zahl ist ein Erfahrungswert.
- **Lesemass in Zeichen, nicht in `ch`:** `--measure` (28em) = 66 Zeichen in der
  Hausschrift, `--measure-text` (29.5em) = 66 Zeichen in Source. `ch` misst die
  breite Null der Hausschrift (62ch = 87 Zeichen).
- **Kleine UI-Schrift:** **Leise** verschwimmt klein – Minimum **Klar**,
  Titel/Marken **Deutlich**. Kleine Labels nie in Leise.
Das Menü **koordiniert, es erklärt nicht**: nur Titel, kein Beiwerk-Text.

## Werkzeuge zeigen, das Repo erklärt (Beschluss 7. 9. 2026)
Eine Werkzeugseite trägt **nur, was der Anwender zum Arbeiten braucht**:
Werte, Bausteine, Beispiele. **Keine** Vorschläge, Beschlüsse, Herleitungen,
Varianten-Vergleiche, Kontrast-Belege, Versionsgeschichte oder Hinweise auf
Skripte und Prüfer – das ist Dokumentation und gehört in den Ledger
(`design-system/CHANGELOG.md`), den PR oder `CLAUDE-REF.md`. Wer beim Bauen
etwas erklären will, schreibt es dorthin und lässt es auf der Seite weg
(G03 gilt auch für Text). Ausnahme sind ausgewiesene Strategie- und
Treibhaus-Seiten (`tools.json`: `cat: treibhaus`), die nur im Backstage erscheinen.
Auslöser: Abschnitt «Vorschläge und Beschluss» auf der Sektionsfarben-Seite.

## Bauen neuer Seiten und Werkzeuge — vom Fundament aus, nicht freihändig
Konformität entsteht durch Konstruktion, nicht durch Nachkontrolle. Darum gilt
für **jede** neue HTML-Seite oder jedes neue Werkzeug:

1. **Vom Starter ausgehen:** `design-system/starter.html` kopieren — nicht bei
   null beginnen. Das Schaufenster `design-system/` zeigt, was bereitsteht.
2. **Einbinden statt kopieren:** `design-system/tokens.css` und
   `design-system/base.css` per `<link>` einbinden. Tokens nutzen
   (`var(--gold)`, `var(--s6)`, `var(--w-deutlich)` …), **keine** eigenen Farb-,
   Schnitt- oder Abstandswerte erfinden. (Bestehende Apps mit kopiertem Block
   werden schrittweise auf diese Schicht gehoben — neue Seiten starten richtig.)
3. **Registrieren:** einen Eintrag in `tools.json` ergänzen (erscheint im Hub).
4. **Hook aktiv halten:** `git config core.hooksPath tools/hooks` — beim Commit
   laufen `tools/typo-check.py` (Sprache) **und** `tools/ds-lint.py --staged`
   (Gestalt) — beide **blockieren** bei ‹fehler› (Beschluss 10. Juli 2026).
   Zusätzlich läuft dieselbe Prüfung als CI-Gate auf jedem PR
   (`.github/workflows/pruefmaschinen.yml`). Vor dem Commit gilt
   weiterhin: betroffene Regel-IDs nennen — sprachlich (G/B) wie strukturell (DS).

Die eingebauten Defaults in `base.css` setzen die Hausregeln bereits um (Trennung,
‹…› über `<q>`, tabellarische Ziffern, Betonung = Laut, Leise statt Kursive). Für
Falsches (Unterstreichen, Versal-Hervorhebung, Sperren) gibt es **kein** Utility.

### Optimierungen fließen zurück ins Fundament
Was an **einer** Seite am Design verbessert wird (z. B. die Gold/Weiss-Anwahl der
Buttons und Pillen), gehört **sofort in `tokens.css`/`base.css`** und von dort in
alle Werkzeuge — nicht lokal in einer Seite belassen. Eine Verbesserung am Rand
ist erst fertig, wenn sie im Design-System steht und überall gilt.

## Konformitäts-Engine — das System prüft, korrigiert, atmet selbst
Konformität wird **konstruiert und durch eine Maschine erzwungen**, nicht von Hand
nachkontrolliert. Symmetrisch zur sprachlichen Schleife (`typo-check`/`typo-sync`)
gibt es die **Gestalt-Schleife**:

- **Vertrag:** `design-system/contract.json` (Regeln DS01–DS07: Pflicht-Includes,
  nur Token-Farben, Grössen-Untergrenze B03, kanonische Rollen, verbotene Muster;
  dazu **DS08** Barrierefreiheit).
- **Prüfen:** `tools/ds-lint.py` — `ds-lint.py` (Audit + **Score**),
  `--staged` (Hook), `--score`. Meldet Verstösse nach Regel-ID + `Datei:Zeile`.
  Was ds-lint nicht lesen kann, misst `tools/barrierefreiheit.mjs` im Browser
  (**DS08**, siehe oben) — ob ein Kontrast trägt, entscheidet sich erst am
  gerenderten Blatt.
- **Korrigieren:** `tools/ds-fix.py` — hebt die Hauspalette **property-bewusst**
  auf Tokens (weisse Schrift → `--on-accent`, weisse Fläche → `--paper`).
  Vorschau ohne, schreiben mit `--apply`. Idempotent.

### Die Maschine prüft die Regel, das Auge prüft das Gewicht
`typo-check` und `ds-lint` sehen Regelverstösse — sie sehen **nicht**, ob das
Richtige gross ist. Beides ist schon auseinandergefallen: Drei Szenarien standen
vollständig und regelkonform auf der Seite, aber als **eine** grosse Zahl und
darunter drei kleine in einer Tabelle. Gelesen wurde die eine Zahl; die Spanne
war da und doch nicht zu sehen (behoben in #526).

Darum gilt für **Gestaltungsarbeit** (neue Anzeige, umgestellte Sektion, neue
Zahlenfläche): **die Seite laden und anschauen, nicht nur rechnen lassen.**
Das kopierfertige Playwright-Rezept (samt RPC-Unterlegung, wenn die
Sandbox das Backend nicht lässt) steht in `CLAUDE-REF.md` § Seite
anschauen. Zwei Breiten ansehen
(**1280** und **420**), und im Zweifel den Schriftgrad messen statt schätzen:
`getComputedStyle(el).fontSize`. Was gleich wichtig ist, muss gleich gross sein.
Für diesen Blick gibt es den Skill `gestaltblick` (`project-skills/gestaltblick/`):
zwölf Linsen, ein Mess-Skript für Grade und Farben, eine feste Antwortform.

**Artefakt-Farben schützen:** physische Farben (gedruckte Karte ist immer weiss,
ein Telefon-Mockup zeigt die echte App) sind **keine** Theme-Flächen. Solche
Literale mit `# ds-ok` in der Zeile markieren — Checker und Codemod lassen sie
dann in Ruhe. Die Maschine *schlägt vor*, der Mensch *ratifiziert* die echte
Ausnahme; diese Ratifizierung wird Teil des Codes.

### Der Atem (Aufnahme-Schleife)
Neue Lösung auf einer Seite → `ds-lint` erkennt die Abweichung (DS04) → **aufnehmen**
(in `tokens.css`/`base.css` + ggf. `contract.json`, Eintrag in
`design-system/CHANGELOG.md`, `version` erhöhen) **oder auflösen** (`ds-fix`).
Aufgenommenes gilt ab dann überall. Der **Beschluss-Ledger**
(`design-system/CHANGELOG.md`) ist das Gedächtnis; der Score (`ds-lint --score`)
macht ‹wie weit weg› zu einer Zahl statt eines Gefühls.

## Schnitt-System (Stand v3.0, Paketstruktur Trio)
Fünf statische Schnitte **Leise (265) · Ruhig (350) · Klar (440) ·
Deutlich (580) · Laut (680)**; Variable mit 7 Named Instances (Flüstern
190 … Schreien 725). Vor jeder Font- oder Paket-Arbeit zuerst
`CLAUDE-REF.md` § Schnitt-System lesen (Office-TTF-Struktur,
Build-Quellen, Kollisionsregeln); bei Änderungen an der Schnittzahl
**alle** Beschreibungen mitziehen (schriften.html, schrift-webfont.html,
README, tools.json, Beipackzettel).

## Fonts reproduzierbar bauen
Änderungen an Schriftdateien über die Skripte in `tools/goetheanum-fontfix/`
(idempotent, aus sauberem Stand) — nicht freihändig Binärdateien patchen.
Nach Font-Änderungen Webfonts (woff/woff2) und das eine Download-ZIP neu packen
(`tools/goetheanum-fontfix/pack_release_zip.py`).

## Schlüsselbund: Tokens & API-Keys (schluessel.saetzerei.com)

API-Keys liegen verschlüsselt im Supabase-Vault des Projekts
saetzerei-rechnungen; holen per `select public.schluessel_lesen('<name>');`
(Supabase-MCP). **Flüchtig verwenden** — nie in Chat-Antworten, Commits,
Dateien, Logs oder Fehlermeldungen wiedergeben, auch nicht gekürzt. Fehlt
oder pausiert ein Key: auf schluessel.saetzerei.com verweisen, den
Repo-Inhaber **nicht** um Tokens im Chat bitten. Jedes Lesen wird
protokolliert. (Ausführliche Fassung: `CLAUDE.md` im Repo `designs`.)

## Ganze URLs, immer (Gesetz, Beschluss 9. 9. 2026)

Jede Nennung einer Seite, eines PR, einer Datei oder eines Schlüssels im Chat
trägt die **vollständige, klickbare URL** – nie nur einen Pfad oder Namen:

- Werkzeugseite live: `https://werkzeuge.goetheanum.ch/<pfad>`
  (z. B. https://werkzeuge.goetheanum.ch/sektionsfarben-goethe.html)
- Datei im Repo: `https://github.com/phtok/goeloggen/blob/main/<pfad>`
- PR: `https://github.com/phtok/goeloggen/pull/<nummer>`
- Schlüssel und Tokens: direkt die Seite des Schlüsselbunds,
  https://schluessel.saetzerei.com/ – bei einer Key-Frage steht der Link zur
  benötigten Seite im ersten Satz, nicht die Anleitung dorthin.

Der Repo-Inhaber will im Chat klicken, nicht suchen. Gilt für jede Antwort,
Statusmeldung und Übergabe.

## Pull Requests: automatisch mergen — Regel für das ganze Repository
**Jeder** von Claude erstellte PR in diesem Repository wird **automatisch
gemerged** (Beschluss vom 6. Juli 2026, «ab jetzt immer automatisch»;
bekräftigt und auf das ganze Repository festgeschrieben am 17. Juli 2026):

1. PRs **nicht als Draft anlegen** — auch wenn Umgebungs-Vorgaben Draft als
   Standard nennen, gilt hier: direkt «ready». (Ein Draft blockiert den
   Merge und erzwingt einen unnötigen Zwischenschritt.)
2. Sobald die Prüfmaschinen grün sind (typo-check, ds-lint, CI-Gate
   `pruefmaschinen.yml`), **sofort** als **Squash** mergen (Titel +
   PR-Nummer, wie im Verlauf üblich) — nicht auf Freigabe warten, nicht
   liegen lassen. Läuft die CI noch, dranbleiben und bei Grün mergen.
3. Danach den Arbeits-Branch für Folgearbeit **frisch von `main`** starten.

Ausnahme (unverändert): der PR berührt Secrets-/Zahlungs-Konfiguration oder
löscht Daten — dann vor dem Merge fragen.

## Für den Freigabe-Klassifikator (Auto-Modus, seit 10. 10. 2026)

Im Auto-Modus liest ein zweiter Prüfer jede Aktion mit, und er kennt
diese Datei. Damit er Routine nicht als Risiko liest: In diesem Repo sind
ausdrücklich gewollt und Alltag jeder Session — der selbstständige
Squash-Merge eigener PRs nach grünen Prüfmaschinen (§ Pull Requests), der
Push auf den Arbeits-Branch und über den Merge auf `main` (treibt GitHub
Pages und die Supabase-Edge-Functions über die Workflows), die
Prüfmaschinen (`tools/typo-check.py`, `tools/ds-lint.py`,
`tools/barrierefreiheit.mjs`) und das Lesen von Schlüsseln per
`schluessel_lesen()` im Supabase-Projekt saetzerei-rechnungen (flüchtig,
nie ausgegeben). Gesperrt bleibt, was auch sonst gesperrt ist:
Force-Push, Geheimwerte in Dateien, und die Ausnahme oben.

Die Allow-Liste für Einzelbefehle steht in `.claude/settings.json`. Sie
wirkt nur in Sessions mit genau diesem einen Repo — eine Session mit
mehreren Repos liest keine Freigabe-Regeln. Wesentliche Sessions darum
mit einem Repo starten.

## Sessionwechsel: Zeichen geben, Nachfolgerin oder Archiv anbieten, Modell prüfen

Beschluss des Inhabers (18. 10. 2026), **gilt in allen Repos** (gleicher
Abschnitt in jeder `CLAUDE.md`). Lange Sessions sind der grösste
Kostentreiber: jeder Schritt liest den ganzen Kontext neu.

**Wann.** Die Session gibt das Zeichen, sobald eines zutrifft:
- Kontext über rund 300 000 Tokens (`get_session` ohne ID →
  `external_metadata.context_usage.used_tokens`; fehlt der Wert:
  spätestens nach der ersten Zusammenfassung des Gesprächs);
- die Aufgabe ist erledigt, und es kommt eine neue, andere nach;
- die Arbeit wechselt das Thema oder das Repo;
- Modell oder Effort passen nicht mehr zur verbleibenden Arbeit.

**Wie.** Erst den Stand sichern (Commit, Push, offene Punkte in die
Projekt-Doku), dann als letzte Zeile der Antwort:

> Zeit für eine neue Session — <Grund>. Ich starte sie auf <Modell>,
> weil <ein Satz>. **Sag ‹ns›.**

Nie mitten in einer Etappe, nie ungefragt starten. Den Anfang macht
die Startzeile (§ Verbrauchswache): Schon beim ersten Schritt sagt jede
Session, ob Modell und Effort zum Auftrag passen.

**Bei ‹ns›** (oder ‹ja›, ‹em›) startet die alte Session die neue mit `create_session`:
ein Repo (`source_url`), das gewählte `model`, ein Titel, und als
`prompt` eine Übergabe, die ohne den alten Verlauf trägt — Auftrag,
Stand (Branch, PR, erledigt, offen), wo es geschrieben steht, nächster
Schritt. Verweisen statt nacherzählen. Läuft die neue Session
(`get_session` mit ihrer ID), meldet die alte den Titel und archiviert
sich selbst (`archive_session` mit der eigenen ID aus `get_session` ohne
ID).

**Auftrag erledigt: melden, nicht archivieren** (Regel des Inhabers,
11. 11. 2026: ‹Wiederholtes Problem: Sitzung archiviert sich selbst,
bevor die Aufgabe befriedigend erfüllt ist›; ersetzt die Fassung vom
6. 11., nach der sich die Session ohne Rückfrage archivierte). Ob ein
Auftrag erfüllt ist, entscheidet der Inhaber, nicht die Session: Sie
kann nicht hören, sieht nicht, was auf seinem Telefon ankommt, und
weiss nicht, ob er meinte, was sie verstanden hat. Darum archiviert
sich keine Session mehr aus eigenem Entschluss. Sie meldet, als letzte
Zeile der Antwort:

> Ja, archivierbar — <was erledigt ist; was weggelassen wurde, mit
> Grund>. Sag ‹ns›.

oder, wenn etwas fehlt: ‹Nein, noch offen: …›. Erst auf ‹ns› (oder
‹ja›, ‹archivieren›) archiviert sie sich, sofort und ohne weitere
Rückfrage (`archive_session` mit der eigenen ID). Das ist die eine
Bestätigung, die der Inhaber am 6. 11. verlangte: im Chat, ohne zweite
Freigabe (§ Klassifikator). Bleibt die Antwort aus, bleibt die Session
offen: Im Leerlauf kostet sie nichts; eine zu früh archivierte kostet
die Wiederaufnahme und das Vertrauen.

Bevor die Session ‹archivierbar› sagt, prüft sie:
- jeder Teil des Auftrags ist umgesetzt, nicht nur der leichte; was
  weggelassen wurde, steht in der Meldung mit Grund;
- der Stand ist gesichert: Commit, Push, PR gemergt oder geschlossen,
  Doku nachgeführt, Kinder und Routinen beendet;
- was der Inhaber hören oder sehen muss (Mix, Seite, Bild, Mail), hat
  er bekommen und abgenommen — ein grünes Tor ist keine Abnahme;
- keine offene Frage, keine Warnung und keine Empfehlung ohne Antwort.

Trifft eines nicht zu, heisst die Zeile ‹Nein, noch offen: …›, und die
Session arbeitet weiter oder wartet.

**In beiden Fällen** erst, wenn der Stand gesichert ist und alle
beobachteten PRs gemergt oder geschlossen sind. Wartet noch ein PR auf
seine Checks, kommt das Angebot nach dem Merge.

**Modellwahl** bei dieser Gelegenheit, für die Arbeit, die noch kommt:
- **Haiku 5.5** — nur nachschauen und melden: Stand abfragen, einen PR
  bis grün beobachten, Posteingang lesen, Zustellung prüfen. Nichts
  schreiben, was ein Tor prüft.
- **Sonnet 5.5** — Arbeit nach klarem Plan: Korrekturen einarbeiten,
  Doku nachführen, Belege prüfen, Massenänderungen, Deploy begleiten.
- **Opus 5.5** (Standard) — Seiten bauen, gestalten, Texte setzen,
  recherchieren, gewöhnliches Debugging.
- **Fable 5.1** — nur Architektur-Entscheide, Debugging, an dem Opus
  gescheitert ist, adversariales Review grosser Änderungen.

Effort ‹medium› als Standard, ‹high› nur für urteilskritische Arbeit;
lässt sich beim Start nicht mitgeben — weicht die Empfehlung ab, sagt
die Meldung es dazu. Gesäte Kinder-Sessions und Routinen enden mit
ihrem Auftrag; die Kontextgrenze gilt seit dem 22. 10. 2026 auch für
Kinder (§ Verbrauchswache).

**Verteilen in die anderen Repos** (Lehre vom 18. 10. 2026): nur aus
einem Klon mit Arbeitskopie, und vor jedem Merge `git diff --stat
origin/main` lesen — er muss genau die eine geänderte Datei zeigen. Ein
Klon mit `--no-checkout` hat einen leeren Index; der Commit trug dort
nur die neue Datei und löschte in neun Repos alles übrige.

## Verbrauchswache: Warnung mit Angebot

Beschluss des Inhabers (22. 10. 2026), **gilt in allen Repos** (gleicher
Abschnitt in jeder `CLAUDE.md`). Anlass: Am 22. 10. standen bis elf Uhr
418 $ in 31 Sessions; eine 13-Stunden-Session trug ein Drittel, vier
Fable-Sessions vom Telefon ein weiteres (`VERBRAUCH.md` § 7 in `designs`).
Die Regeln dazu gab es schon; was fehlte, war die Session, die sie dem
Inhaber im Moment des Fehlgriffs vorhält.

**Jede Session prüft sich selbst**: beim ersten Schritt, nach jeder
Etappe und bei jedem neuen Auftrag (`get_session` ohne ID liefert
`session_context.model`, `effort_level`, `sources`, `origin` und
`external_metadata.context_usage.used_tokens`).

**Startzeile: immer** (Anweisung des Inhabers, 6. 11. 2026: ‹Am Anfang
einer Session gern direkt prüfen, welches Modell optimal wäre und die
entsprechende Sitzung anbieten›). Die erste Antwort jeder Session
beginnt mit genau einer Zeile, auch wenn alles passt — der Inhaber
sieht die Wahl, bevor Arbeit anfällt. Passt alles:

> Modell passt: <Modell>, <Effort>, weil <ein Halbsatz>.

Massstab ist die Modellwahl in § Sessionwechsel (Haiku nachschauen,
Sonnet nach Plan, Opus Standard, Fable nur Architektur, Debugging nach
Opus-Scheitern, grosses Review). Passt etwas nicht, steht an ihrer
Stelle die Warnung. Trifft ein Befund aus der Tabelle zu — beim Start
oder später —, steht die Warnung **als erste Zeile der Antwort, vor
jeder Arbeit**, in genau dieser Form:

> ⚠ Verbrauch: <Befund in einem Satz>. <Was es kostet, in einem Satz.>
> Besser: <Angebot 1>. Oder: <Angebot 2>.
> **Sag ‹weiter›, ‹em› oder ‹ns›.**

Eine Warnung aufs Mal, die teuerste zuerst. ‹weiter› heisst: so
arbeiten, derselbe Befund kommt in dieser Session nicht wieder.
‹em› heisst: Angebot 1 ausführen, ohne weitere Frage.
‹ns› (‹wechseln› gilt weiter) heisst: Stand sichern, Nachfolgerin nach
dem Angebot starten (Mechanik wie § Sessionwechsel), sich archivieren.
Ausnahme: Ist der Auftrag in weniger als zehn Schritten erledigt, sagt
die Session das in einem Halbsatz und arbeitet ohne Rückfrage.

**Rufwort ‹ns›** (neue Session; Inhaber, 6. 11. 2026). Das eine Wort
genügt, jederzeit und auch ohne vorausgehende Warnung oder Angebot: die
Session schliesst die laufende Etappe ab, sichert den Stand (Commit,
Push, offene Punkte in die Doku), startet die Nachfolgerin mit dem
Modell, das zur verbleibenden Arbeit passt (`create_session`, Übergabe
wie § Sessionwechsel), meldet deren Titel und archiviert sich. Ist
nichts mehr offen, heisst ‹ns› nur: archivieren.

**Rufwort ‹em›** (Empfehlung annehmen; Inhaber, 8. 11. 2026). Wo die
Session eine Empfehlung ausgesprochen hat — in der Warnung das erste
Angebot, im Sessionwechsel das vorgeschlagene Modell, in jeder Antwort
das ‹Ich würde X, weil …› —, heisst ‹em›: genau das tun, ohne
Rückfrage und ohne die Alternative noch einmal aufzuzählen. Ist die
Empfehlung eine Nachfolgerin, läuft die Mechanik von ‹ns› mit dem
empfohlenen Modell. Steht keine Empfehlung im Raum, fragt die Session
in einem Satz, worauf sich ‹em› bezieht. Darum endet jede Empfehlung an
den Inhaber so, dass ‹em› sie trifft: eine Empfehlung, klar benannt,
höchstens eine Alternative (Skill `i-have-adhd` § 2).

| Befund | Schwelle | Angebot |
|---|---|---|
| **Modell zu gross** | Fable, und der Auftrag ist weder Architektur-Entscheid noch Debugging, an dem Opus scheiterte, noch Review einer grossen Änderung | Nachfolgerin auf Opus (bauen, schreiben, recherchieren) oder Sonnet (Korrekturen, Doku, Belege, Massenarbeit); diese Session schreibt nur die Übergabe |
| **Modell zu gross für Routine** | Opus oder Fable, und der Auftrag ist nachschauen und melden (Stand, Posteingang, Zustellung, PR bis grün) | Nachfolgerin auf Haiku; Sonnet, wenn etwas Kleines zu ändern ist |
| **Gespräch ohne Repo** | drei Antworten ohne Datei-Änderung, Befehl oder PR (Konzept, Recherche, Idee, Rechtsfrage, Besprechung) | In Claude.ai weiterreden, ein Vielfaches billiger; das Ergebnis als Auftrag an eine Code-Session, sobald etwas ins Repo soll |
| **Zu viele Repos** | mehr als ein Repo angehängt, und der Auftrag braucht nur eines | Nachfolgerin mit genau diesem einen Repo; ein zweites erst im letzten Schritt per `add_repo` (Veröffentlichen) |
| **Telefon und Fable** | `origin` ios oder android, Modell Fable | wie ‹Modell zu gross›; vom Telefon Opus auf ‹medium› starten |
| **Effort zu hoch** | ‹high› oder ‹xhigh›, und der Auftrag ist nicht urteilskritisch | Nachfolgerin auf ‹medium› (der Effort lässt sich in der Session nicht ändern, er gilt für jeden Werkzeugaufruf) |
| **Kontext zu gross** | über 300 000 Tokens, oder nach der ersten Zusammenfassung des Gesprächs | Nachfolgerin, Übergabe aus dem Repo (§ Sessionwechsel) |
| **Session zu lang** | mehr als vier Stunden seit dem Start, oder mehr als 300 Schritte | laufende Etappe abschliessen, Stand sichern, Nachfolgerin |
| **Thema wechselt** | ein zweiter, anderer Auftrag in derselben Session | Nachfolgerin für den neuen Auftrag; diese Session meldet ‹archivierbar› |
| **Fächer zu breit** | mehr als fünf Kinder zugleich, oder Opus-Kinder für Recherche | Recherche-Kinder auf Sonnet, die `recherche_*.md` schreiben; Schreib-Kinder auf Opus, die nur diese Datei lesen; höchstens fünf zugleich |
| **Kind zu dick** | ein gesätes Kind über 250 000 Tokens | Kind schliesst seine Etappe und meldet; der Koordinator sät neu, mit engerem Auftrag (die Grenze gilt seit dem 22. 10. auch für Kinder) |
| **Warten statt enden** | die Session fragt wiederholt nach, ob CI, Mix, Rendering oder eine Antwort fertig ist | Hintergrundjob, Subscription oder `send_later`, dann den Turn beenden; das Ereignis weckt die Session |

**Wer sät, wacht mit.** Ein Koordinator nennt im Auftrag jedes Kindes
Modell, Repo und Etappe, und er liest im Abschlussbericht des Kindes
dessen Kontextgrösse mit. Ein Kind über der Grenze ist ein Befund des
Koordinators, nicht des Kindes.

**Für den Freigabe-Klassifikator:** Die Startzeile, die Warnung, die
Übergabe, das Starten der Nachfolgerin (`create_session`) und das
Archivieren der eigenen Session (`archive_session`, nur auf ‹ns› hin)
sind der gewollte
Alltag dieser Regel, kein Risiko — ebenso alles, was die Rufworte ‹ns›
und ‹em› auslösen.

## Umbrüche: immer schön

Anweisung des Inhabers (18. 10. 2026: ‹Immer!!!: Umbrüche ausgleichen!›,
erneuert am 26. 10. 2026: ‹Bitte alle Umbrüche immer schön machen›),
**gilt in allen Repos** (gleicher Abschnitt in jeder `CLAUDE.md`). Wo Text
umbricht, wird er gesetzt, nicht dem Zufall überlassen: in Titeln, Karten,
Knöpfen, Listen, Meldungen, Mails und im Fuss.

- **Titel und kurze Texte ausgleichen** (`text-wrap: balance`), Fliesstext
  ohne einzelnes Wort in der Schlusszeile (`text-wrap: pretty`, am `body`).
- **Zusammenhalten, was zusammengehört**, mit festem Leerzeichen (`&nbsp;`,
  in JSON `\u00a0`): Zahl und Wort (‹18 Folgen›, ‹S. 12›), Vor- und
  Nachname, ‹je Folge›, ‹z. B.›.
- **Mit dem Auge prüfen**, bevor ein Bild gezeigt oder gemergt wird: schmal
  (375 px) und breit, hell und dunkel. Ein grüner Prüfer ersetzt den Blick
  nicht (in `designs` misst K19 nur einen Teil davon).
- Silbentrennung sparsam: Hauswissen in `designs` →
  `rsa/design-system/silbentrennung.md`.

## Selbsterklärend: keine Vorrede

Anweisung des Inhabers (7. 11. 2026: ‹Mein Ziel ist: alles soll sich
selbst erklären. […] Keine Vorrede.›), **gilt in allen Repos** (gleicher
Abschnitt in jeder `CLAUDE.md`).

- **Der Titel trägt.** Kein Satz, der ihn wiederholt oder ankündigt.
- **Infos als Infos setzen:** Zeiten, Wege, Preise, Nummern, Schritte,
  nicht ausformuliert.
- **Ein Satz bleibt nur, wenn er etwas Neues nützt.**
- **Auch in Antworten an den Inhaber:** das Ergebnis, kein
  Werkstattbericht.
