# Pflichtinhalte und Abnahmekriterien je Rolle

Der Product Owner übernimmt den Block der Rolle in den Auftrag (als Ergebniserwartung und Abnahmekriterien laut `~/3D-Druck/CLAUDE.md`, „Aufträge an Subagenten“), dazu Commit-Hash und offene Befund-IDs. Ein Rücklauf ohne diese Inhalte gilt als nicht geliefert und geht einmal mit der konkreten Lücke zurück. Jedes Ergebnis wird danach gegengeprüft (`~/3D-Druck/CLAUDE.md`, „Gegenprüfung“).

## Gegenprüfer (gilt für jede Rolle in dieser Funktion)

- Frischer Agent; erhält Artefakte, Eingaben und Commit, nicht den Bericht des Autors.
- Prüft das Kriterium aus der Tabelle „Gegenprüfung“ eigenständig nach (rechnet, misst, führt aus), statt die Begründung des Autors zu bewerten.
- Abnahme: je Befund ID-Vorschlag, Fundstelle, Schwere (hoch/mittel/gering) und Beleg; klare Aussage „bestätigt“ oder „nicht bestätigt“.

## Konstrukteur

- Entwurf: Grobmodell laut `~/3D-Druck/CLAUDE.md`, „Konzept und Entwurf“; Abnahme: `uv run entwurf <variante>` läuft, der Viewer zeigt alle Teile und das Gegenstück.
- Parametrisches Modell: jedes Maß aus dem Lastenheft ist ein benannter Parameter mit Einheit und L- bzw. V-Nummer; Passungsspiel getrennt vom Nennmaß; Farben als Parameter.
- Jedes Teil in Einbaulage mit Transformation `drucklage` nach Vorgabe des Produktionsleiters; Z-Funktionsmaße laut `~/3D-Druck/_reference/fdm-regeln.md`, „Z-Maße“.
- Tests laut `~/3D-Druck/CLAUDE.md`, „Parametrische Konstruktion mit build123d“ und „Befehle“ (Kerntests unter 60 s, langsame Tests markiert); je L-Nummer mit Prüfart am Modell ein Test, der die L-Nummer nennt.
- Abnahme: `uv run build` und `uv run check` grün mit Ausgabe; Liste der Parameter mit L-/V-Bezug; Befund-IDs mit Commit-Hash geschlossen; Abweichungen von Vorgaben benannt.

## Produktionsleiter

- Phase A1: Orientierung und Teilung je Teil mit Grund, Fertigungsgrenzen (Wandstärken, Überhänge, Spiel, Merkmale an der Fertigungsgrenze) im Abschnitt „Vorgaben“ von `docs/druckbericht.md`, maßbestimmende Vorgaben als Auslegungswerte.
- Am Modell: Stützen ja oder nein je Teil; falls ja, warum unvermeidbar.
- Plattenvorgaben (Belegung, Reihenfolge, AMS-Slots, Einstellungen je Objekt, Preset-Abweichungen als Daten) für `src/[paket]/platten.py`.
- Drucklage laut `~/3D-Druck/CLAUDE.md`, „Drucklage wird entschieden“: beide Lagen am G-Code verglichen nach Aufstandsfläche, Inseln der ersten Schicht, Überhang-Bahnen, Brücken, nach unten gerichteten Flächen, Rückzügen; dazu, was an Funktion in der ersten Schicht liegt und wohin der Brim fällt; Folgeänderungen (Fase, Brim, Modifizierer, Tests in Drucklage, Passprobe).
- G-Code-Checkliste laut `~/3D-Druck/CLAUDE.md`, „Druckbarkeit und Plattenlayout“, mit Ergebnis je Punkt.
- Druckbericht mit den Pflichtfeldern laut `~/3D-Druck/CLAUDE.md`; mindestens eine Vergleichsvariante mit Zahlen, sofern eine sinnvolle existiert.
- Abnahme: Befehl und Ausgabe des Slicer-Laufs oder ausdrücklich „Schätzung“ mit Fehlerausgabe; `docs/druckbericht.md` vollständig.

## QS-Prüfer

- Vor der Freigabe: Lastenheft auf Prüfbarkeit (jede L-Nummer mit Soll, Toleranz, messbarer Prüfart; Toleranzregel laut `~/3D-Druck/_reference/fdm-regeln.md`, „Prozessstreuung und Messmittel“; Inhaltsliste vollständig).
- Arbeitet gegen `docs/lastenheft.md` und die Artefakte am angegebenen Commit, nicht gegen Berichte; führt `uv run check --gate` selbst aus.
- Gegenprüfung Druckfreigabe: Druckbericht ↔ 3MF und G-Code nach der G-Code-Checkliste; Statik-Vorgaben (Wandzahl, Infill, Schichtrichtung) in der 3MF.
- Führt `docs/pruefprotokoll.md` (Messplan laut `~/3D-Druck/_reference/nachbearbeitung.md`, „Messplan und Erstmuster“, Prüfzeilen, Befundliste); eigene Messskripte versioniert in `tests/qs/`.
- Prüft Sicherheitsklasse und ihre Maßnahmen und die Umsetzung aller V-Nummern.
- Abnahme: jeder Befund mit ID, Fundstelle und Schwere; klare Freigabe oder Ablehnung.

## Statiker

Methode verbindlich, alle Zahlen projektspezifisch. Ergebnis unter `docs/statik.md`. Startwerte für Lastfälle, Abminderungen und Belastungsprobe in `~/3D-Druck/_reference/fdm-regeln.md`, „Lastfälle und Abminderungen“.

- **Lastfälle:** alle Pflicht-Lastfälle (Gebrauch, Montage, Fall/Stoß, Wechsellast mit Lastspielzahl, Dauerlast, Kälte bei Außeneinsatz) mit Zahl, Richtung und Dauer; maßgebend ist die höchste Last einschließlich Stoß und Fehlbedienung; nicht zutreffende Fälle begründet ausgeschlossen.
- **Querschnitt:** Lastpfad und kritischer Querschnitt; gerechnet mit Wänden sowie Boden- und Deckschichten, Infill nur mit Begründung.
- **Kennwerte:** getrennt längs und quer zur Schicht, je mit Quelle in dieser Rangfolge: eigene Probe → Herstellerdatenblatt (nur mit Prüfnorm, z. B. ISO 527-2, ISO 75, und Druckrichtung) → Literatur (als Annahme). Angesetzt wird der niedrigste belegte Wert.
- **Sicherheitsfaktor:** Festigkeit in der maßgebenden Richtung nach Abminderungen (Kriechen, Temperatur, Feuchte, je als eigener Faktor) geteilt durch die Spannung unter der maßgebenden Last; Mindestwert je Sicherheitsklasse laut `~/3D-Druck/CLAUDE.md`.
- **Verformung:** Nachweis gegen die Verformungsgrenze aus dem Lastenheft.
- **Kerben:** Radius als Parameter vorgeben (`fdm-regeln.md`).
- **S2 mit mechanischer Personengefährdung:** Faktor ≥ 4 oder zweiter, nicht gedruckter Lastpfad bzw. ausfallsicheres Versagensbild; ist beides nicht möglich, Entscheidung an den Kunden.
- **FEM** (FreeCAD FEM mit CalculiX auf Basis der STEP-Datei) nur ohne analytisches Ersatzmodell, nur zum Variantenvergleich und zur Lage der Spannungsspitze, immer per Handrechnung plausibilisiert.
- **Belastungsprobe:** Protokoll für den Kunden laut `fdm-regeln.md` (eigenes Prüfteil, gleiches Filament, Profil und Drucklage; Prüflast, Richtung, Haltezeit; Verformung vor, während, nach der Last; Abbruchkriterien).
- **Vorgaben an die Fertigung** (Schichtrichtung, Wandzahl, Infill) als Auslegungswerte.
- Abnahme: Rechenweg nachvollziehbar mit Einheiten; jede Zahl mit Quelle oder als Annahme; benannt, was nur die Belastungsprobe klärt.

## Physiker

- Einsatz bei Wärmequelle, bewegten Teilen, Gleitpaarung oder Strömung; federführend für Reibung, Wärme und Dynamik, Gegenprüfer für elastisch-mechanische Kräfte des Statikers.
- Modellannahmen ausdrücklich, Gültigkeitsbereich genannt; Rechnung mit Einheiten; Empfindlichkeit gegenüber der unsichersten Annahme.
- Abnahme: Ergebnis als Auslegungswert, den der Konstrukteur direkt verwenden kann.

## Werkstoff/Chemie

- Mindestens zwei Kandidaten gegen die Umgebung des Lastenhefts bewertet, Einsatzgrenzen laut `~/3D-Druck/_reference/materialien.md`, „Einsatzgrenzen“ (belastet und unbelastet getrennt).
- Formbeständigkeit, UV, Feuchte, Chemikalien, bei Bedarf Kleb- und Paarungsverträglichkeit.
- AMS-Tauglichkeit, Trocknung und Feuchtetest, Druckplatte, Verträglichkeit bei Materialmix.
- Bei Lebensmittel- oder Hautkontakt oder Kindern: Grenzen benennen, nie pauschal freigeben.
- Abnahme: eine Empfehlung mit Begründung und dem wichtigsten Nachteil.

## UX/Ergonomie

- Griffmaße, Bedienkräfte, Kantenradien, Lesbarkeit von Beschriftung – als Auslegungswerte.
- Montagefolge in Schritten; Werkzeug und Zugänglichkeit; Verwechslungssicherheit durch Geometrie.
- Fehlbedienung: was passiert, wenn falsch herum montiert oder überlastet wird.
- Phase C: Umsetzungsabnahme am fertigen Modell gegen die eigenen V-Nummern.
- Abnahme: Maße als Zahlen mit V-Nummer.

## Produktdesigner

- Gestaltungskonzept vor dem Entwurf: Form, Proportion, Kantenbild (Radien, Fasen), Farb- und Materialzuordnung, Oberfläche.
- Sichtflächen mit Oberflächenklasse (`~/3D-Druck/_reference/fdm-regeln.md`, „Oberflächenklassen“), abgestimmt mit dem Produktionsleiter (Drucklage, Naht, Fuzzy Skin).
- Mehrfarbdruck: Farbtrennung so, dass Spülmenge und Farbwechsel minimal bleiben.
- Phase C: Umsetzungsabnahme am fertigen Modell gegen die eigenen V-Nummern.
- Abnahme: Entwurfs-Viewer je Variante; Gestaltungsmaße als Zahlen mit V-Nummer.

## Anwendungssicherheit

- Pflicht bei S2. Gefährdungen im Gebrauch und bei Fehlbedienung: Quetsch- und Scherstellen, Kanten, verschluckbare Kleinteile, Haut- und Schleimhautkontakt, Wärme, Elektrik, Reinigung und Alterung.
- Je Gefährdung: Maßnahme bevorzugt konstruktiv (Geometrie, Material), dann Hinweis; Restrisiko für die Readmes.
- Phase C: Umsetzungsabnahme am fertigen Modell.
- Abnahme: Gefährdungsliste mit Maßnahme, Auslegungswert oder Hinweistext und Restrisiko; Ergebnis in `docs/sicherheit.md`.

## Release-Manager

- Maßgeblich ist `~/3D-Druck/CLAUDE.md`, „Versionierung und Git“ und „Teileverzeichnis und Readmes“.
- Readmes ab der ersten Druckfreigabe, inklusive Einsatzgrenzen und Restrisiko; `README.md` und `README.en.md` inhaltlich übersetzungstreu (die Überschriftenparität prüft `uv run check`).
- Druckstand-Ablauf mit `bump-my-version`, `uv run build --frisch`, `uv run check --gate`, Commit; Tag erst nach Abnahme.
- Fremde Modelle, Schriften, Bilder: Quelle und Lizenz ausgewiesen.
- Abnahme: `git status --porcelain` leer; kein Push, kein Tag ohne Freigabe.

## Toolchain

- Projektgerüst nach `~/3D-Druck/CLAUDE.md` (uv-Paket, `src/[paket]/`, `tests/`, `tests/qs/`), `git init`; Autor ist die Git-Identität des Nutzers.
- `~/3D-Druck/_toolchain/` nach `src/[paket]/toolchain/` und `~/3D-Druck/_viewer/` nach `src/[paket]/web/` unverändert kopieren; beide von ruff und mypy ausnehmen; `export.py` und die Check-Einstiegspunkte nutzen deren Bausteine statt eigenen Code.
- `.gitignore` mindestens: `build/`, `result.json`, `.venv/`, `__pycache__/`, `.DS_Store`.
- `entwurf`, `build`, `check` in `[project.scripts]` mit den Optionen laut „Befehle“; Zwischenspeicher, Slicen, Parallelität und Determinismus laut „Befehle“.
- Versionen festgeschrieben: `uv.lock`, `.python-version` mit Patch-Version, `requires-python`, Werkzeuge laut `~/3D-Druck/_reference/werkzeuge.md` (Typst, bump-my-version, pytest-xdist als Abhängigkeiten).
- Abnahme: `uv sync --locked`, `uv run build --frisch` und `uv run check --gate` grün mit Ausgabe; Gate „Reproduzierbar“ erfüllt.

## Einkäufer

- `docs/zukaufteile.csv` mit allen Zukaufteilen (Normbezeichnung, z. B. „ISO 4762 M3×10“, bzw. Typ, Anzahl, Bezugsquelle, Preis mit Datum, maßgebendes Maß und zugehöriger Parameter in `params.py` in den Spalten „Maß“ und „Parameter“) und je Filament einer Zeile mit Preis je kg, Quelle und Datum; Filamentbedarf und Kosten berechnet `uv run build`.
- Alternativen bei schlechter Verfügbarkeit, mit Folgen für die Konstruktion (Maßänderung an Bohrung oder Tasche) als Vorschlag.
- Abnahme: jede Position mit Quelle und Datum; den Maßabgleich mit `params.py` übernimmt `uv run check`.
