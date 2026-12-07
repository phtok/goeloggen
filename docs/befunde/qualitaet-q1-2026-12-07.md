# Qualität Q1: für den Dauerbetrieb

Stand 7. 12. 2026. Plan: `docs/befunde/schriftsysteme-3.0-2026-11-26.md`,
Etappe Q1. Geprüft: Fassung 3.0 nach V1 (#835).

## Ergebnis

- **Zwei Fehler behoben** in den Office-TTF (`build_office_ttf.py`, zwei
  Läufe bytegleich, ZIP neu gepackt):
  1. **STAT in Ruhig und Deutlich** verwies auf Namen, die es in der flachen
     Familie nicht gibt (269, 275). OTS verwarf die Tabelle, fontbakery
     meldete `ttx_roundtrip`. STAT entfällt jetzt in den flachen Familien.
  2. **Dropout-Kontrolle** fehlte (`prep` leer): Windows kann die dünnen
     Striche von Leise auf kleinen Graden aufreissen lassen. Neu: `prep`
     SCANCTRL 511 / SCANTYPE 4 und `gasp` 0xFFFF → 15, wie
     `gftools fix-nonhinting`. Weiterhin ungehintet.
- **Einbettbar:** alle acht Office-TTF `fsType 0` (installierbar). Word
  (‹Schriftarten in der Datei einbetten›) und PowerPoint dürfen sie ganz
  einbetten. LibreOffice bettet alle Hausschnitte ins PDF ein.
- **Zwei Lücken für Russisch und Ukrainisch** (Entscheid Inhaber, siehe unten).
- **OTS** (Sanitizer von Chrome und Firefox): alle acht Office-TTF fehlerfrei.

## Font-Validierung

fontbakery 1.1.0, `check-universal`, über Office-TTF, Variable 3.0 und
Goetheanum Arabisch. Nach den Fixen bleiben FAILs, die zur Bauart gehören:

| Meldung | Datei | Warum es so bleibt |
|---|---|---|
| `consistent_family_name`, `typographic_family_name`, `vertical_metrics`, `underline_thickness` | Office | Acht Dateien, sechs Familien (Trio, Ruhig, Deutlich, Kursiv, Icons, Pfeile); fontbakery liest sie als eine |
| `STAT/ital_axis` | Office Trio | Leise ist das Kursiv des Trios (⌘I), kein echter Kursivschnitt |
| `no_mac_entries` | alle | Mac-Namen gewollt, für ältere Office-Fassungen auf dem Mac |
| `monospace` | Icons, Pfeile | Symbolschriften, Leerzeichen anders breit |
| `whitespace_glyphs` | Pfeile | kein festes Leerzeichen in der Pfeilschrift; braucht es nicht |
| `case_mapping` | Pfeile, Kursiv, Arabisch | Pfeile belegen Buchstaben-Tasten; Kursiv und Arabisch tragen einzelne vietnamesische Versalien ohne Gemeine aus ihren Vorlagen |
| `win_ascent_and_descent` | Kursiv | Ǻ (1125) und Ằ (1135) ragen über usWinAscent 1114, siehe unten |
| `fvar/regular_coords_correct`, `bold_wght_coord`, `fsselection`, `italic_angle`, `mac_style` | Variable | Hausachse 190–725 statt 400/700; die Kursiv-Variable ist kursiv, fontbakery erwartet ‹Regular› im Namen |
| `family_and_style_max_length` | Variable | über 31 Zeichen nur mit STAT-Namen; die Variable ist nicht fürs Office |
| `arabic_spacing_symbols` | Arabisch | aus Cairo übernommen, nur Hilfsglyphen |

**Kursiv Ǻ Ằ:** Windows kann die Spitze dieser zwei Zeichen abschneiden.
usWinAscent anheben würde den Zeilenabstand der Kursive in Word erhöhen,
und jede Zeile mit einem Werktitel würde höher. Darum so gelassen.

## Office

In der Sandbox gibt es kein Word oder PowerPoint. Geprüft mit LibreOffice
(`proof_q1_office.py`):

- Trio richtig: Fett = Laut, Kursiv = Leise, Ruhig, Deutlich und Kursiv
  als eigene Familien im Menü
- Arabisch verbunden und rechts nach links, Fett = Arabisch Laut
- PDF: nur Hausschnitte eingebettet, keine Ersatzschrift
- Bilder: `qualitaet-q1-office-word.png`, `qualitaet-q1-office-powerpoint.png`

### Prüfliste für den Inhaber (Word und PowerPoint, Mac und Windows)

Je Gerät einmal, mit installiertem Office-Set 3.0:

1. Schriftmenü: ‹Goetheanum Schrift›, ‹… Ruhig›, ‹… Deutlich›,
   ‹Goetheanum Kursiv›, ‹Goetheanum Icons›, ‹Goetheanum Pfeile› erscheinen
   je einmal.
2. In ‹Goetheanum Schrift›: ⌘B/Strg+B gibt Laut, ⌘I/Strg+I gibt Leise,
   beides zugleich wird nicht schräg gerechnet.
3. Satz eintippen: `Съешь ещё булок. Ґанок, Їжак, Єва — 40 ₴. Œuvres, GROẞE`;
   kein Zeichen springt in eine andere Schrift.
4. Leise auf 8 pt, Zoom 100 %: keine Lücken in den Strichen (Windows).
5. Word: Datei > Optionen > Speichern > ‹Schriftarten in der Datei einbetten›;
   PowerPoint ebenso. Speichern, auf einem Rechner **ohne** die Schrift
   öffnen: der Text steht in der Hausschrift.
6. Als PDF exportieren: im PDF stehen nur Goetheanum-Schnitte
   (Acrobat: Dokumenteigenschaften > Schriften).

## Sprachenprobe DE EN FR RU UK AR

Gegen die Zeichensätze von CLDR (`gflanguages`), dazu gesetzt im Browser
(`proof_q1_sprachen.py`, Bilder `qualitaet-q1-sprachen-1280.png` und
`-375.png`).

| Sprache | Grundzeichen | Fehlt |
|---|---|---|
| Deutsch | vollständig | ſ (nur Fraktur-Umschrift) |
| Englisch | vollständig | ʻ (nur hawaiische Namen) |
| Französisch | vollständig | ſ |
| Russisch | vollständig | № in den aufrechten Schnitten |
| Ukrainisch | **ʼ U+02BC fehlt** | № in den aufrechten Schnitten |
| Arabisch | vollständig | Maghreb-Zeichen ڢ ڧ ڨ, ◌ (nur Hilfszeichen) |

## Entscheid des Inhabers

**№ und ʼ in 3.0 aufnehmen?**

- **ʼ** (Apostroph als Buchstabe) gehört zur ukrainischen Rechtschreibung:
  пʼять, мʼята. Er sähe aus wie ’ und bekäme nur eine zweite Nummer
  (keine neue Form).
- **№** wurde in 2.9 bewusst weggelassen (‹im deutschen Satz gilt Nr.›,
  `build_v29_pro.py`). Mit Kyrillisch ist er Alltag: auf der russischen
  und der ukrainischen Tastatur liegt er auf Umschalt+3. Fehlt er, setzt
  Word ihn in einer fremden Schrift. Die Kursive hat ihn schon.

Empfehlung: beide aufnehmen, als kleine Etappe vor R1 (Bau-Skript wie
K3, alle Schnitte, Office, Web).

## Am Rand

- Release `schrift-installer` trägt die Setup-Apps auch als
  `Goetheanum-Schriften-2.9-Mac.pkg` / `-Windows.exe` (7. 12., nach #835).
- Goetheanum Arabisch steht intern noch auf Version 2.0; für R1 auf 3.0 heben.
- `schrift-v29.html` vergleicht v2.8 mit v2.9 und lädt v2.9-Adressen, die
  jetzt 3.0 liefern. Bei R1 umschreiben oder als Archiv kennzeichnen.
- Variable und Webfonts tragen `fsType 8` (bearbeitbar einbetten), Office `0`.
  Für Browser ohne Belang, InDesign bettet beides ins PDF ein.

## Werkzeug

    python3 -m venv /tmp/fb && /tmp/fb/bin/pip install fontbakery gflanguages
    /tmp/fb/bin/fontbakery check-universal assets/fonts/goetheanum/Office/*.ttf
    python3 tools/goetheanum-fontfix/proof_q1_office.py      # python-docx, python-pptx, LibreOffice
    python3 tools/goetheanum-fontfix/proof_q1_sprachen.py    # Playwright
