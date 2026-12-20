# Auftrag Mac-Test 2–4: Word, Pages, InDesign

Für eine Session in der Claude-Desktop-App am Mac **mit Computer-Steuerung**.
Testplan: `docs/befunde/schriftsysteme-weitere-2026-12-07.md` § Testplan Mac.
Spickzettel (Soll): https://werkzeuge.goetheanum.ch/schriften-mischen.html

Arbeitsordner: `~/Documents/Mac-Test` (anlegen). Alles, was entsteht,
dort ablegen. Nichts löschen, nichts in `~/Library` ausser Schriften.

## 0. Schriften prüfen, fehlende ergänzen

Schriftsammlung öffnen oder `system_profiler SPFontsDataType | grep -i <name>`.

| Muss da sein | Woher, wenn nicht |
|---|---|
| Goetheanum Schrift (Klar, Laut, Leise), Goetheanum Schrift Deutlich, Fassung 3.0 | https://github.com/phtok/goeloggen/raw/main/assets/fonts/goetheanum/Goetheanum-Schriften.zip, darin `Office/` |
| Noto Sans Hebrew Regular, Medium, SemiBold | https://fonts.google.com/noto/specimen/Noto+Sans+Hebrew (Download) |
| Noto Sans Georgian Regular, Medium, SemiBold | https://fonts.google.com/noto/specimen/Noto+Sans+Georgian |
| PingFang, Hiragino Sans, Apple SD Gothic Neo | im System, nichts tun |

Fehlt etwas: per Doppelklick und ‹Installieren› in der Schriftsammlung
(nur für diesen Benutzer, ohne Adminrechte). Ältere Goetheanum-Fassungen
nicht anfassen, nur melden. Danach Word, Pages, InDesign neu starten.

## Mustersätze

```
Goetheanum, Dornach. Landwirtschaftliche Tagung 2026.
歌德馆（Goetheanum）位于瑞士多纳赫。2026年农业大会：每天9点开始。
歌德館（Goetheanum）位於瑞士多納赫。2026年農業大會：每天9點開始。
ゲーテアヌム（Goetheanum）は、スイスのドルナッハにあります。2026年農業会議。
괴테아눔(Goetheanum)은 스위스 도르나흐에 있습니다. 2026년 농업 회의.
הגתאנום (Goetheanum) בדורנאך שבשווייץ. כנס החקלאות 2026.
გოეთეანუმი (Goetheanum) დორნახში, შვეიცარიაში. 2026 წელი.
```

Zeile 2 `lang` zh-Hans, Zeile 3 zh-Hant, 4 ja, 5 ko (wo das Programm eine
Sprache je Absatz kennt, setzen).

## Mustersätze Latein erweitert (V2c, Prüfung der neuen Zeichen)

Zusätzlich in Word und Pages (je eigener Absatz, Familie ‹Goetheanum› in
Leise, Klar, Laut und ‹Goetheanum Kursiv›, 28 pt, Zeilenabstand einfach):

```
Tiếng Việt có sáu thanh: ma, mà, má, mả, mã, mạ. Ở Hà Nội, ngày đẹp trời.
ẤẦẨẪẬ ẮẰẲẴẶ ẾỀỂỄỆ ỐỒỔỖỘ ỚỜỞỠỢ ỨỪỬỮỰ ǕǗǙǛ
Zhōngguó rén ài hē chá. Lǜsè de shù, nǚ’ér, lǘ, lüè.
Ɖevi aɖe ɖe ŋku ɖe ɔ̃. Ɣe ɖe ʋu ƒe nu. Ɔ Ɖ Ɛ Ƒ Ɣ Ʋ
Hawaiʻi, ʻōlelo, ʻohana, Oʻahu
```

Prüfen: (a) jedes Zeichen in der Goetheanum-Schrift, keine Ersatzschrift;
(b) die Akzent-Stapel der Zeile 2 oben nicht abgeschnitten; (c) a + ^ + ´
setzt sich zu ấ zusammen. Das schiefe ɔ̃ in der Kursive ist bekannt.
Ergebnis je Programm und Schnitt als Zeile in `befund.md`, dazu
Bildschirmfotos. Hintergrund:
`docs/befunde/latein-v2c-2026-12-09.md` § 5.

## Soll Latein (Entscheid 10. 12.)

In der Mischung mit Chinesisch, Japanisch, Koreanisch und Hebräisch steht
das Latein auf **variabel 380**, mit Georgisch auf **Klar 440**, damit es
nicht schwerer wirkt als die Fremdschrift. Prüfen: Lässt sich in Word, Pages
und InDesign die variable Schrift auf 380 stellen (Wert oder benannte
Schnitte), und bleibt das Gewicht im PDF erhalten? Festhalten, welcher
benannte Schnitt am nächsten liegt, falls nicht.

## Soll (Spickzettel, gemessen 9. 12.)

| Hausschnitt | Chinesisch | Japanisch | Koreanisch | Hebräisch | Georgisch |
|---|---|---|---|---|---|
| Klar | PingFang Regular | Hiragino Sans W4 | Apple SD Gothic Neo Regular | Noto Sans Hebrew Regular | Noto Sans Georgian Regular |
| Deutlich | PingFang Medium | Hiragino Sans W5 | Apple SD Gothic Neo SemiBold | … Medium | … Medium |
| Laut | PingFang Semibold | Hiragino Sans W6 | Apple SD Gothic Neo Bold | … SemiBold | … SemiBold |

## 2. Word

1. Neues Dokument, drei Formatvorlagen: ‹Text› (Klar), ‹Titel›
   (Deutlich), ‹Auszeichnung› (Laut). Je Vorlage unter Format › Schriftart:
   Latein = Hausschrift, Asiatischer Text = Systemschrift nach Tabelle,
   Komplexe Skripts = Noto Sans Hebrew. Festhalten, ob ‹Asiatischer Text›
   ohne eingeschaltete Systemsprache erscheint.
2. Mustersätze einfügen, je einmal in jeder Vorlage.
3. In ‹Text› eine Zeile markieren, ⌘B: welche Schrift und welcher Schnitt
   kommt für jedes Schriftsystem? (Erwartet: Hausschrift Laut, fremde
   Schrift Bold bzw. Semibold.)
4. Georgisch: welche Schrift setzt Word ohne Zutun? Dann eine eigene
   Vorlage mit Noto Sans Georgian.
5. Als `word.docx` und `word.pdf` sichern. Eingebettete Schriften:
   `pdffonts word.pdf` (falls fehlt: Vorschau › Werkzeuge › Informationen).

## 3. Pages

1. Neues Dokument, Mustersätze, Hausschrift Klar auf alles.
2. Welche Schrift springt je System ohne Zutun ein (Format › Schrift zeigt
   es nicht immer; im PDF nachsehen)?
3. Alles auf Laut (⌘B): welches Gewicht nimmt die eingesprungene Schrift?
4. `pages.pdf` sichern, `pdffonts`.

## 4. InDesign

1. Schrift › Verbundschriften › Neu: ‹Goetheanum + CJK Klar›: Basis
   Hausschrift Klar; Chinesisch/Japanisch/Koreanisch nach Tabelle, Grösse
   100 %. Dasselbe für Deutlich und Laut. Hebräisch und Georgisch, wo
   InDesign sie als eigene Klasse anbietet, mit Noto, Grösse 93 %;
   festhalten, falls nicht.
2. Drei Absatzformate mit diesen Verbundschriften, Mustersätze.
3. Datei › Exportieren › PDF/X-4 als `indesign.pdf`, `pdffonts`.

## Ergebnis

Je Schritt: Bildschirmfoto der Schrift-Einstellungen und der Seite
(`schritt-2-word-*.png` …), die `pdffonts`-Ausgabe, und in
`befund.md` je Frage oben eine Zeile: erwartet / gesehen / passt.
Genauer Wortlaut der Menüpunkte und Knöpfe, wie macOS und die Programme
sie zeigen (für die Anleitung). Fassungen notieren (macOS, Word, Pages,
InDesign).

Abgabe: dem Inhaber melden, wo der Ordner liegt. Ins Repo kommt es über
die Cloud-Session ‹Spickzettel Schriften mischen›
(session_01T4o46eBRzbtX7hVt7bVgLi), nach `docs/befunde/mac-test-2-4/`.
