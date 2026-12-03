# Methodenkarte Engineer

Lädt der Engineer für jeden Slice. Abnahme immer über die Befehle des Slices.

## Pflichten je Slice

- Entwurf: Grobmodell laut `~/3D-Druck/_reference/methoden/lead.md`, „Phasen“; Abnahme: `uv run entwurf <variante>` läuft, der Viewer zeigt alle Teile und das Gegenstück.
- Parametrisches Modell: jedes Maß aus dem Lastenheft ist ein benannter Parameter mit Einheit und L- bzw. V-Nummer; Passungsspiel getrennt vom Nennmaß; Farben als Parameter.
- Jedes Teil in Einbaulage mit Transformation `drucklage` nach der Drucklage-Vorgabe aus Phase A1 (`docs/druckbericht.md`, „Vorgaben“); Z-Funktionsmaße laut `~/3D-Druck/_reference/fdm-regeln.md`, „Z-Maße“.
- Tests laut `~/3D-Druck/_reference/methoden/engineer.md`, „Parametrische Konstruktion mit build123d“ und „Befehle im Detail“ (Kerntests unter 60 s, langsame Tests markiert); je L-Nummer mit Prüfart am Modell ein Test, der die L-Nummer nennt.
- Abnahme: `uv run build` und `uv run check` grün mit Ausgabe; Liste der Parameter mit L-/V-Bezug; Befund-IDs mit Commit-Hash geschlossen; Abweichungen von Vorgaben benannt.

## Fertigung und Druckbericht

- Phase A1: Orientierung und Teilung je Teil mit Grund, Fertigungsgrenzen (Wandstärken, Überhänge, Spiel, Merkmale an der Fertigungsgrenze) im Abschnitt „Vorgaben“ von `docs/druckbericht.md`, maßbestimmende Vorgaben als Auslegungswerte.
- Am Modell: Stützen ja oder nein je Teil; falls ja, warum unvermeidbar.
- Plattenvorgaben (Belegung, Reihenfolge, AMS-Slots, Einstellungen je Objekt, Preset-Abweichungen als Daten) für `src/[paket]/platten.py`.
- Drucklage laut `~/3D-Druck/_reference/methoden/engineer.md`, „Druckbarkeit und Plattenlayout“: beide Lagen am G-Code verglichen nach Aufstandsfläche, Inseln der ersten Schicht, Überhang-Bahnen, Brücken, nach unten gerichteten Flächen, Rückzügen; dazu, was an Funktion in der ersten Schicht liegt und wohin der Brim fällt; Folgeänderungen (Fase, Brim, Modifizierer, Tests in Drucklage, Passprobe).
- G-Code-Checkliste laut `~/3D-Druck/_reference/methoden/engineer.md`, „Druckbarkeit und Plattenlayout“, mit Ergebnis je Punkt.
- Druckbericht mit den Pflichtfeldern laut Abschnitt „Druckbarkeit und Plattenlayout“ dieser Karte; mindestens eine Vergleichsvariante mit Zahlen, sofern eine sinnvolle existiert.
- Abnahme: Befehl und Ausgabe des Slicer-Laufs oder ausdrücklich „Schätzung“ mit Fehlerausgabe; `docs/druckbericht.md` vollständig.

## Pipeline

- Projektgerüst nach „Projektstruktur“ dieser Karte (uv-Paket, `src/[paket]/`, `tests/`, `tests/qs/`), `git init`; Autor ist die Git-Identität des Nutzers.
- `~/3D-Druck/_toolchain/` nach `src/[paket]/toolchain/` und `~/3D-Druck/_viewer/` nach `src/[paket]/web/` unverändert kopieren; beide von ruff und mypy ausnehmen; `export.py` und die Check-Einstiegspunkte nutzen deren Bausteine statt eigenen Code.
- `.gitignore` mindestens: `build/`, `result.json`, `.venv/`, `__pycache__/`, `.DS_Store`.
- `entwurf`, `build`, `check` in `[project.scripts]` mit den Optionen laut „Befehle im Detail“; Zwischenspeicher, Slicen, Parallelität und Determinismus laut „Befehle im Detail“.
- Versionen festgeschrieben: `uv.lock`, `.python-version` mit Patch-Version, `requires-python`, Werkzeuge laut `~/3D-Druck/_reference/werkzeuge.md` (Typst, bump-my-version, pytest-xdist als Abhängigkeiten).
- Abnahme: `uv sync --locked`, `uv run build --frisch` und `uv run check --gate` grün mit Ausgabe; Gate „Reproduzierbar“ erfüllt.

## Readmes und Druckstand

- Maßgeblich sind `~/3D-Druck/_reference/methoden/lead.md`, „Versionierung, Git und Druckstand“, und „Teileverzeichnis und Readmes“ dieser Karte.
- Readmes ab der ersten Druckfreigabe, inklusive Einsatzgrenzen und Restrisiko; `README.md` und `README.en.md` inhaltlich übersetzungstreu (die Überschriftenparität prüft `uv run check`).
- Druckstand-Ablauf mit `bump-my-version`, `uv run build --frisch`, `uv run check --gate`, Commit; Tag erst nach Abnahme.
- Fremde Modelle, Schriften, Bilder: Quelle und Lizenz ausgewiesen.
- Abnahme: `git status --porcelain` leer; kein Push, kein Tag ohne Freigabe.

## Zukaufteile und Kosten

- `docs/zukaufteile.csv` mit allen Zukaufteilen (Normbezeichnung, z. B. „ISO 4762 M3×10“, bzw. Typ, Anzahl, Bezugsquelle, Preis mit Datum, maßgebendes Maß und zugehöriger Parameter in `params.py` in den Spalten „Maß“ und „Parameter“) und je Filament einer Zeile mit Preis je kg, Quelle und Datum; Filamentbedarf und Kosten berechnet `uv run build`.
- Alternativen bei schlechter Verfügbarkeit, mit Folgen für die Konstruktion (Maßänderung an Bohrung oder Tasche) als Vorschlag.
- Abnahme: jede Position mit Quelle und Datum; den Maßabgleich mit `params.py` übernimmt `uv run check`.

## Projektstruktur

Paketname `[paket]` und Präfix `<projekt>` werden aus dem Ordnernamen abgeleitet: Kleinbuchstaben, nur ASCII, jedes andere Zeichen wird `_` (z. B. `Test1` → `test1`, `real-good-filmscan` → `real_good_filmscan`).

```
~/3D-Druck/
├── CLAUDE.md, ANLEITUNG.md, VERSION (Version des Standards)
├── _reference/ (Nachschlagedaten)
├── _toolchain/ (Build- und Prüfbausteine, Vorlage)
├── _viewer/ (Viewer-Vorlage)
└── [projekt]/
    ├── README.md, README.en.md, LICENSE, VERSION, .gitignore
    ├── pyproject.toml, uv.lock, .python-version
    ├── src/[paket]/
    │   ├── params.py (Parameter mit L- bzw. V-Nummer)
    │   ├── teile/[teil].py (eine Datei je Teil)
    │   ├── platten.py (Plattenbelegung, Einstellungen je Objekt, Preset-Abweichungen)
    │   ├── montage.py (Montagefolge, nur bei Baugruppen)
    │   ├── toolchain/ (Kopie von _toolchain)
    │   ├── web/ (Kopie von _viewer)
    │   └── export.py (Einstieg für entwurf und build)
    ├── tests/ (qs/: Prüfskripte des Reviewers)
    ├── export/ (Lieferergebnis, versioniert)
    │   ├── STEP/[teil].step
    │   ├── STL/[teil].stl, passprobe_[teil]_[merkmal].stl
    │   ├── 3MF/single/[teil].3mf, 3MF/batch/[batch].3mf
    │   └── web/index.html
    ├── build/ (cache/, entwurf/, slice/, vorschau/, teile.json; in .gitignore)
    └── docs/
        ├── lastenheft.md, entscheidungen.md, pruefprotokoll.md, druckbericht.md
        ├── statik.md, werkstoff.md, physik.md, ux.md, design.md, sicherheit.md (je beauftragter Rolle)
        ├── zukaufteile.csv
        ├── standard.txt (Version des Standards, nach der das Projekt migriert und reviewt ist)
        ├── teileverzeichnis.typ, Teileverzeichnis.pdf (erzeugt)
```

## Parametrische Konstruktion mit build123d

- Die Geometrie bleibt bis zum Export exakt. Verrundungen, Fasen und Maßprüfungen im Code sind Standard.
- Die build123d-Version wird je Projekt mit `uv` festgeschrieben. Wird ein Modell wieder gebraucht, wird bewusst aktualisiert, getestet, angepasst und die Version erhöht.
- Lage: Teile werden in Einbaulage modelliert; je Teil gibt es eine benannte Transformation `drucklage`. STEP und Viewer zeigen die Einbaulage, die STL die Drucklage. Maßtests laufen in Einbaulage, Bauraum-, Erstschicht- und Z-Maß-Tests in Drucklage.
- Verrundungen und Fasen sind der letzte Modellschritt. Kanten werden über Selektoren nach Lage, Richtung oder Fläche gewählt, nie über den Listenindex. Zu jeder Verrundung gehört ein Test, dass sich das Volumen nur im erwarteten Rahmen ändert.
- Maßtests je Teil: genau ein gültiger Volumenkörper; Modelltreue der Außenmaße gegen `params.py` ±0,01 mm und des Volumens gegen einen festgehaltenen Referenzwert ±0,5 % (exakte B-Rep-Abfragen, keine Fertigungsaussage); passt in den Bauraum; jedes Funktionsmaß gegen die Toleranz seiner L-Nummer.
- Prüfauflösung und Toleranzregel: `~/3D-Druck/_reference/fdm-regeln.md`, „Prozessstreuung und Messmittel“. Abgetastete Rechnungen (Schnitt- und Messraster, Simulation) sind nie feiner als die Schichthöhe und laufen nur an den maßgebenden Stellen; am Netz wird nur Geschlossenheit, Volumen und Abmessung geprüft.
- Drucker: Parameter `drucker` in `params.py` (Standard `P2S`, sonst `P1S`) mit L-Nummer; Bauraum- und Sperrflächentests sowie `platten.py` lesen ihn.
- STL-Export: lineare Toleranz ein Viertel der engsten Funktionstoleranz des Teils, höchstens 0,05 mm; Winkeltoleranz 0,1 rad; beide als Parameter in `params.py`.
- Teilenamen: `snake_case`, nur ASCII, ohne Version; identisch mit dem Modulnamen in `teile/` und dem Basisnamen der Exporte. Passproben heißen `passprobe_<teil>_<merkmal>`.
- Auslegungswerte der Fachrollen tragen ihre V-Nummer als Kommentar am Parameter in `params.py` bzw. an der Einstellung in `platten.py` (`# V7 Statik`).

## Ergebnisdokumente

- **STEP** je Teil: exakte Geometrie, Archivformat, Einbaulage.
- **STL** je Teil: Netz in Drucklage.
- **3MF**: Ausrichtung, Filamentzuordnung und Einstellungen je Objekt; erzeugt allein von `uv run build` aus `platten.py`.

In `export/` liegt immer nur der aktuelle Stand; `uv run build` löscht verwaiste Dateien. STL, STEP und Einzel-3MF eines Teils tragen denselben Basisnamen.

## Druckverzeichnis (Batch-Druck)

- **Zusammen druckbar** sind Teile mit gleichem Prozessprofil, gleicher Druckplatte und gleichem Material (Farben dürfen sich unterscheiden); höchstens vier Filamente; eine Platte ist ein Druckauftrag. Sie liegen als Batch-3MF in `export/3MF/batch/`.
- **Name:** eine Farbe `<projekt>_<material>-<farbe>_pNN.3mf` (z. B. `halter_petg-schwarz_p01.3mf`); mehrere Farben `<projekt>_<material>-mehrfarbig_pNN.3mf`.
- **Versioniert** wird die Projekt-3MF; die geslicte `.gcode.3mf` bleibt in `build/`.

## Web-Viewer

`uv run build` erzeugt `export/web/index.html`, `uv run entwurf` den Entwurfs-Viewer – beide mit der Vorlage aus `~/3D-Druck/_viewer/`:

- Kopierregel, Manifest und Prüfung der Vorlagen wie in `~/3D-Druck/_toolchain/README.md`; aktualisiert wird bewusst wie build123d.
- Eine einzige Datei, öffnet per Doppelklick, läuft offline, keine externen Anfragen.
- Baugruppe in Einbaulage, ein Knoten je eingebautem Exemplar (Basisname, ab dem zweiten Exemplar `_2`, `_3` …), Farbe aus `params.py`; das Gegenstück, sofern modelliert, transparent.
- Explosion in den Schritten aus `montage.py`; bei Einzelteilen entfällt sie.

## Teileverzeichnis und Readmes

- **Readmes:** zweisprachig `README.md` (DE) und `README.en.md` (EN), inhaltlich identisch; ab der ersten Druckfreigabe vorhanden. Kopf: Titel, darunter „Version · Stand · Sprachlink“. Pflichtabschnitte in dieser Reihenfolge: Zweck · Teile (Verweis auf das Teileverzeichnis) · Druckanleitung · Montage · Einsatzgrenzen und Restrisiko · Prüfschritte am Teil · Neu erzeugen (`uv run build`) · Fremdquellen und Lizenzen · Versionshistorie. Readmes nennen keine Teiledaten.
- **Lizenz:** MIT; `LICENSE` mit `Copyright (c) <Jahr> The <projekt> Authors` (kein Personenname). Abweichungen werden begründet.
- **Teileverzeichnis:** `docs/teileverzeichnis.typ`, von `uv run build` zu `docs/Teileverzeichnis.pdf` kompiliert. Inhalt: Deckblatt (Projekt, Version, Datum), Stückliste mit Zukaufteilen, Filamentbedarf und Kosten, je Teil bemaßte Ansichten (SVG aus build123d) mit Messstellen des Messplans, Material, Gewicht, Druckzeit, Nachbearbeitung; bei Baugruppen ein Abschnitt „Montage“ aus `montage.py` (Schritte mit Bild, Werkzeug, Zukaufteilen). Druckzeiten auf 5 Minuten und Gewichte auf 1 g gerundet, weil der Slicer nicht byte-gleich rechnet.
- **Teiledaten:** `build/teile.json` – je Teil Name, Material, Maße, Volumen, Gewicht, Druckzeit, Platte; je Platte Druckzeit, Gewicht, Wechsel, Spülmasse (aus `Metadata/slice_info.config`); Filamentbedarf und Kosten aus `docs/zukaufteile.csv`. Ohne Slicer-Lauf als „Schätzung“ gekennzeichnet. Teileverzeichnis und Druckbericht lesen bzw. verweisen nur hierauf.

## Bambu Lab Drucker

- **Maschinendaten:** Bauraum, AMS-Grenzen, Slicer-Aufruf und Fallstricke in `~/3D-Druck/_reference/p2s-ams2pro.md` (bei `drucker = "P1S"`: `p1s-ams.md`); laden bei Platten-, AMS-, Bauraum- und Pipeline-Arbeit.
- **Hardware:** Bambu Lab P2S mit AMS 2 Pro und **0,4-mm-Düse**. Eine andere Düse schlägt der Engineer nur vor, wenn sie das Ergebnis deutlich verbessert; ohne Freigabe wird für 0,4 mm konstruiert.
- **Druckplatte:** Textured PEI; eine andere Platte nur mit Begründung.
- **Druckparameter:** die Bambu-Studio-Systempresets (`~/3D-Druck/_reference/materialien.md`). Abweichungen stehen als Daten in `platten.py`, Grund und Quelle im Druckbericht.

## Passungen und Kräfte

- **Passungen:** Jede Passung ist eine L-Nummer mit Nennmaß, Spiel je Seite und Toleranz. Das Spiel ist ein eigener Parameter, getrennt vom Nennmaß; ein Test prüft das Maß am Modell. Kalibrierte Werte stehen in `params.py` mit Herkunft (Datum, Filament mit Spule, Drucklage, Preset), z. B. `# Passprobe 2026-11-26, PETG HF Spule 3, liegend`. Wechseln Filament, Drucklage oder Einstellungen, wird die Probe wiederholt.
- **Fuzzy Skin und Naht:** Fuzzy Skin nur auf freien Außenwänden als Modifizierer – nie auf Pass-, Gleit-, Klemm-, Dicht- und Fügeflächen, an Stoßstellen zwischen Teilen oder wo ein Gegenstück eintaucht. Die Z-Naht liegt nie auf Pass-, Sicht- (Klasse A) oder Griffflächen.
- **Kräfte:** Jede Funktionskraft (Schließ-, Öffnungs-, Rast-, Feder-, Halte-, Klemmkraft) ist eine L-Nummer in Newton mit Toleranz. Federführend rechnet der Fachgutachter Statik (elastisch-mechanisch) bzw. der Fachgutachter Physik (Reibung, Wärme, Dynamik), gegengeprüft vom Reviewer mit `statik.md` und `physik.md`. Am gedruckten Teil misst der Kunde die Kraft; der Messwert kalibriert den Parameter.
- **Keine Markierungen am Teil:** Teilenummern und Kodierungen gibt es nur in den Dokumenten; Verwechslungssicherheit entsteht durch Geometrie (`fdm-regeln.md`, „Verbindungen“).

## Druckbarkeit und Plattenlayout

Zielreihenfolge ist die Zielgewichtung des Lastenhefts.

- **Orientierung:** Zug- und Biegelasten nicht über die Schichtfuge führen; große ebene Fläche aufs Bett; Sichtflächen nach oben oder zur Seite.
- **Drucklage wird entschieden:** Bei Passung, Feder, Schnapper oder schmaler Aufstandsfläche entscheidet der Engineer. Kommen zwei Lagen in Frage, werden beide geslict und am G-Code verglichen.
- **Erste Schicht frei von Funktion:** Passflächen, Federzungen und Rastnasen nicht in die erste Schicht; geschlossene Aufstandsfläche statt Inseln; Fase an Bettkanten laut `fdm-regeln.md`.
- **Brim** nur begründet, nie an einer Passfläche, je Objekt.
- **Stützfrei konstruieren** nach `fdm-regeln.md`; Stützen nur, wenn geometrisch unvermeidbar, dann begründet. Dünne Wände in Linienzahlen ohne Lückenfüllung.
- **G-Code-Checkliste** (Engineer, gegengeprüft vom Reviewer), nicht die Warnliste des Slicers: Inseln und Aufstandsfläche der ersten Schicht; freie Überhänge und Brücken; Mindestschichtzeit an feinen Merkmalen; Naht- und Fuzzy-Skin-Zonen; Brim; Bügeln und Oberseiten der Klasse A; Abweichungen vom Preset.
- **Plattenlayout:** möglichst wenige Platten unter Wahrung der Zielgewichtung; Regeln zu Anordnung, Ausfallrisiko, Reihenfolge, AMS-Belegung, Gleichteilen und Mehrfarbdruck in `~/3D-Druck/_reference/fdm-regeln.md`, „Plattenlayout“. `--arrange`-Vorschläge werden in `platten.py` festgeschrieben; gibt es mehrere sinnvolle Belegungen, werden mindestens zwei geslict und verglichen.
- **Bilanz wird gemessen:** `uv run build` slict laut „Befehle im Detail“ und schreibt erst danach `teile.json` und das Teileverzeichnis. Fehlt Bambu Studio oder schlägt der Lauf fehl, sind die Zahlen als Schätzung gekennzeichnet.

`docs/druckbericht.md` (einzige Definition der Pflichtfelder) beginnt mit dem Abschnitt „Vorgaben“ aus Phase A und enthält je Platte:

- Drucker, Teile, Material, Filamente, Farben und AMS-Slots, Preset und Prozessprofil, Düse, Druckplatte
- Druckzeit, Verbrauch, Wechsel und Spülmasse: Verweis auf `build/teile.json`, nicht abgeschrieben; Plattenausnutzung und Druckreihenfolge
- Abweichungen vom Preset mit Grund und Quelle
- Trocknung, Feuchtetest und Lüftungsvorgabe
- Ergebnis der G-Code-Checkliste
- Bambu-Studio-Version
- verworfene Variante mit Zahlen

## Software-Umgebung

Ausschließlich FOSS. Kern: Python mit uv, Git, build123d (exakte B-Rep-Geometrie), Bambu Studio zum Slicen, Typst für Dokumente. Liste mit Zweck, Lizenz und Installation: `~/3D-Druck/_reference/werkzeuge.md`.

## Befehle im Detail

- **Zwischenspeicher, Slicen, Parallelität, Determinismus:** wie in `~/3D-Druck/_toolchain/README.md` beschrieben und dort implementiert; Grundsätze: Unverändertes wird nicht neu gerechnet oder geslict, auch nicht bei `--frisch`, wenn der Inhalt der 3MF gleich ist (der Slicer selbst rechnet nicht byte-gleich); Zeitstempel sind nie Teil eines Schlüssels; alle Ausgaben sind sortiert und byte-gleich reproduzierbar.
- **Tests:** Kerntests laden die exakte Geometrie aus `build/cache/`, statt sie neu zu modellieren. Langsame Tests tragen `@pytest.mark.langsam`, Tests mit Bambu Studio `@pytest.mark.slicer` (ohne Bambu Studio mit Hinweis übersprungen). Prüfskripte des Reviewers liegen versioniert in `tests/qs/` und laufen im Gate-Modus.
- **Check:** Fehler sind veraltete Exporte (Teil-, Platten- oder Viewer-Schlüssel ≠ Quellstand), eine abweichende Vorlagen-Kopie, eine L-Nummer ohne Test, deren Prüfart nicht mit „Druck“, „Sicht“ oder „Review“ beginnt, eine V-Nummer ohne Verweis in `params.py` oder `platten.py` Zukaufteilmaße ungleich `params.py` und ein Projekt, dessen `docs/standard.txt` fehlt oder älter ist als `~/3D-Druck/VERSION`; im Gate-Modus zusätzlich eine fehlende README, eine abweichende Bambu-Studio-Version gegenüber dem Druckbericht und ein unsauberer Git-Stand. Eine neuere Vorlage im Standard ist eine Warnung.
- **Rechenläufe über etwa 5 Minuten** nennt der Lead dem Kunden vorher mit Zweck und geschätzter Dauer; sonst wird das Messraster vergröbert.
