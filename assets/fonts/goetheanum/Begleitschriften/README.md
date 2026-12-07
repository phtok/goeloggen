# Begleitschriften

Installiert mit den Goetheanum-Schriften (`../Installer/`), gebaut von
`tools/goetheanum-fontfix/build_begleitschriften.py` (Arabisch:
`build_arabisch.py`, von dort aufgerufen).

| Familie in Office | Dateien | Herkunft | Im Installer |
|---|---|---|---|
| Source Sans 3 | `SourceSans3-Regular/-It/-Bold/-BoldIt.ttf` | Adobe 3.052R, unverändert | Standard |
| Source Sans 3 Semibold | `SourceSans3-Semibold/-SemiboldIt.ttf` | Adobe 3.052R, unverändert | Standard |
| Goetheanum Arabisch (Klar, Laut als Fett, Leise als Kursiv) | `GoetheanumArabischKlar/-Laut/-Leise.ttf` | Cairo, Achse auf die Hausachse, umbenannt | `-Arabisch` / `--arabisch` |
| Goetheanum Arabisch Ruhig, Goetheanum Arabisch Deutlich | `GoetheanumArabischRuhig/-Deutlich.ttf` | ebenso | `-Arabisch` / `--arabisch` |
| Goetheanum Arabisch Variabel (Flüstern 190 bis Schreien 725) | `GoetheanumArabisch-Variabel.ttf` | ebenso | Arabisch und Variabel |

Lizenzen: `LICENSE-SourceSans3.md` (SIL OFL 1.1, Reserved Font Name
«Source»: darum unverändert und unter eigenem Namen) und
`OFL-Arabisch.txt` (SIL OFL 1.1, Original ohne Reserved Font Name,
fsType 0).

Goetheanum Kyrillisch (Titillium Web [RUS], umbenannt) ist seit Fassung 2.97
entfallen: Kyrillisch steckt in der Hausschrift. Die Installer räumen die
alte Begleitschrift ab.
