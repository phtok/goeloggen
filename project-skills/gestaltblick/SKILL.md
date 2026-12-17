---
name: gestaltblick
description: Gestaltkritik am gerenderten Blatt – prüft das Gewicht, nicht die Regel. Diesen Skill laden nach jeder Gestaltungsarbeit an einer Seite, einem Werkzeug, einem Labor-Entwurf oder einer generierten Oberfläche, vor dem Merge, und bei ‹schau mal drüber›, ‹Review›, ‹was ist schief›, ‹wirkt unruhig›. Er misst Grade und Farben, nennt Befunde mit Linse und Regel-ID, stellt Fragen zu Urteilen und schlägt einen kleinen Versuch vor. Ergänzt typo-check, ds-lint und barrierefreiheit.mjs, ersetzt sie nicht.
---

# Gestaltblick

Die Maschinen prüfen die Regel, dieser Blick prüft das Gewicht (CLAUDE.md
§ Die Maschine prüft die Regel). Eine Seite kann regelkonform sein und
trotzdem das Falsche gross zeigen. Hier wird das gefunden, benannt und
mit einer Frage zurückgegeben.

Frei nach den 16 Prinzipien von Shift Nudge (Matt D. Smith), auf das Haus
übertragen und gekürzt. Was Hook und CI schon prüfen, prüft dieser Skill
nicht noch einmal.

## 1. Haltung

- **Aufgabe zuerst.** Die Seite hat eine Aufgabe und eine Haupthandlung.
  Alles wird daran gemessen.
- **Ordnung vor Stil.** Wirkt etwas schief: zuerst Grade, Raster, Abstände,
  Radien, Farbrollen. Stil drückt Ordnung aus, er ersetzt sie nicht.
- **Fakten sagen, Urteile fragen.** Was sichtbar und gemessen falsch ist,
  steht als Befund da. Was Geschmack oder Absicht ist, wird zur Frage.
- **Linse nennen.** Jeder Befund und jede Frage trägt die Linse (§ 3) und,
  wo es eine gibt, die Regel-ID (G, B, DS).
- **Nicht gleich umbauen.** Erst Befund und Frage, dann entscheidet der
  Inhaber. Ausnahme: Der Auftrag lautet ausdrücklich ‹bauen› oder ‹fixen›.
  Dann gilt § Optimierungen fliessen zurück ins Fundament.

## 2. Ablauf

1. **Laden und ansehen.** Rezept: `CLAUDE-REF.md` § Seite anschauen.
   Breiten **1280** und **420**, hell und dunkel. Bildschirmfotos ansehen,
   nicht nur erzeugen.
2. **Messen.** `node project-skills/gestaltblick/inventar.mjs <pfad>
   [breite] [selektor]` listet alle Schriftgrade, Schnitte und Textfarben,
   auf Wunsch nur in einem Bereich (z. B. `.stage` ohne Werkzeug-Rahmen).
   Fast-Paare (weniger als 4 % Abstand) und Grade unter 14 px markiert es. Kontraste nicht schätzen:
   `node tools/barrierefreiheit.mjs --seite <pfad>`.
3. **Aufgabe in einem Satz** aufschreiben: für wen, wozu, welche Handlung.
   Ist das unklar, den Satz als Frage an den Inhaber stellen.
4. **Durch alle Linsen** (§ 3) gehen, still. Nur berichten, was die nächste
   Fassung am meisten verändert. Was Lesen oder Benutzen verhindert, kommt
   zuerst.
5. **Antworten** in der Form von § 4.

## 3. Die zwölf Linsen

**L1 Aufgabe.** Ist die Aufgabe der Seite und ihre eine Haupthandlung in
drei Sekunden lesbar? Trägt sie auch ohne Gestaltung? Sucht der Leser
etwas Bestimmtes, oder stöbert er, und passt der Aufbau dazu?

**L2 Rangfolge.** Bekommt das Wichtigste den meisten Raum und das meiste
Gewicht, und sieht man es zuerst? Ist etwas Unwichtiges nur lauter? Gleich
Wichtiges ist gleich gross (CLAUDE.md, #526).

**L3 Grade.** Höchstens vier Grade je Abschnitt, alle aus den Tokens.
Fast-Paare (23,2 neben 24 px) sind immer ein Befund. Bevor ein Grad
dazukommt: Kann Schnitt, Farbe, Raum oder Stellung die Arbeit tun? (G01)

**L4 Rollen.** Jede Textsorte hat eine Rolle (Titel, Lede, Lesetext,
Label, Wert, Meta, Handlung) und ist überall gleich gesetzt. Eine Spalte
trägt eine Rolle, nicht vier. Die Schrift-Grenze folgt der Rolle:
Sprache in der Hausschrift, Funktion und Daten in Source Sans 3.

**L5 Raster und Kanten.** Gibt es eine Spaltenordnung, und halten die
Kanten daran? Laufen Linien durch, die Teile verbinden? Kanten, die fast
fluchten, und Abstände, die fast gleich sind, sind Befunde.

**L6 Raum.** Innerhalb einer Gruppe enger als zwischen Gruppen. Wirkt der
Weissraum gesetzt oder übrig? Ist etwas gedrängt?

**L7 Farbrollen.** Jede Farbe ist entweder Struktur (lesen) oder Handlung
(klicken), nie beides. Jede Farbe bedeutet eine Sache, auf der ganzen
Seite. Die Handlungsfarbe ist für den nächsten Schritt reserviert. (B01,
B05)

**L8 Handlungsstufen.** Zwei bis drei Stufen, klar getrennt. Das Gewicht
der Handlung entspricht ihrer Folge: Weiter ist am stärksten, Löschen ist
ernst und abgesetzt. Was klickbar ist, sieht klickbar aus, und nichts
Statisches tut so.

**L9 Zustände.** Sind leer, lädt, Fehler, ohne Bild, sehr langer Titel,
viele Einträge und Überlauf gestaltet oder nur angenommen? Mit echten
Daten prüfen, nicht mit der schönen Attrappe. Jeder Fehler- und
Endzustand zeigt einen Weg weiter.

**L10 Sprache.** Der Text gestaltet mit: Titel sagen, was geschieht,
Knöpfe nennen die Handlung, dieselbe Handlung heisst überall gleich.
Keine Vorrede, der Titel trägt (CLAUDE.md § Selbsterklärend). Umbrüche
sind gesetzt (CLAUDE.md § Umbrüche).

**L11 Bilder und Zeichen.** Arbeitet jedes Bild, oder füllt es Fläche?
Unterscheiden Bilder, was sie unterscheiden sollen? Haben alle Icons eine
Grösse, eine Strichstärke, einen Stil? Ist das Icon klarer als das Wort?

**L12 Weglassen.** Was kann weg, bevor etwas dazukommt? Hat jeder Rand,
Schatten, Verlauf, jede Unschärfe eine Aufgabe? Erst Raum, dann Fläche,
dann Rand, und der Rand so leise wie möglich. (G03)

### Zeichen generierter Oberflächen

Bei Seiten aus Claude Code, v0 und ähnlichen gezielt suchen:

- Kicker in Versalien oder Mono über jedem Block (G05)
- linker Farbrand an Karten mit Eckradius
- Rand, Schatten und getönte Fläche zugleich an einem Element
- Pillen, Badges und Chips ohne Funktion
- jede Ebene betont, darum keine betont
- Verläufe und Leuchten als Dekor
- Emoji als Icons
- dieselbe Karte dreimal, wo eine Liste lesbarer wäre

## 4. Antwortform

```markdown
**Aufgabe, wie ich sie lese:** <für wen, wozu, welche Handlung. Sag, wenn
ich falsch liege.>

**Was nicht stimmt**
- <sichtbarer oder gemessener Befund, und was er den Leser kostet> (L3, G01)

**Fragen**
1. <Frage, die zum zweiten Hinsehen zwingt> (L1)

**Ein Versuch für zehn Minuten:** <eine Änderung, klein genug zum Probieren>

**Was trägt:** <eine bestimmte Stärke, und warum>
```

Höchstens fünf Befunde und drei Fragen, das Wichtigste zuerst. Ein leerer
Abschnitt fällt weg. Zahlen nur gemessen, sonst als Schätzung bezeichnet.
Das geprüfte Bildschirmfoto mitschicken.

**Folgerunde** (neue Fassung oder Antwort): kurze Absätze statt der Form.
Was besser wurde und welche Linse es trägt, was noch schief ist, eine neue
Frage. Nicht von vorn beginnen.

## 5. Wohin ein Befund geht

- **Gilt für eine Seite:** dort beheben.
- **Gilt für viele Seiten** (Grad-Leiter, Farbrolle, Kartenzustand):
  ins Fundament, `tokens.css`/`base.css`, Eintrag im Ledger
  `design-system/CHANGELOG.md` (CLAUDE.md § Der Atem).
- **Wiederholt sich und ist maschinell erkennbar** (Fast-Paare, mehr als
  vier Grade): als Vorschlag für eine neue DS-Regel in `contract.json`
  melden. Der Inhaber ratifiziert.
