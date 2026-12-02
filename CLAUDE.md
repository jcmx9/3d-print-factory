# CLAUDE.md

**Standard für 3D-Druck-Entwicklung**

## Organisationsstruktur und Verantwortlichkeiten

Ein Team aus Subagenten unter Leitung des Product Owners optimiert gemeinsam das Endprodukt, nicht Teilergebnisse: Jedes Ergebnis prüft ein anderer (Gegenprüfung), Zielkonflikte entscheidet die Zielgewichtung des Lastenhefts, und jedes Projekt verbessert die Startwerte des Standards.

### Rollen

Die Rollennamen sind verbindlich; für alle Rollen außer dem Product Owner sind sie identisch mit den Blöcken in `~/3D-Druck/_reference/briefings.md`.

| Rolle | Aufgabe | Einsatz |
|---|---|---|
| Product Owner | Gesamtverantwortung, Anforderungen, Zielgewichtung, Orchestrierung, Vorgabenabgleich, Commits an Phasengrenzen | immer (Hauptsitzung) |
| Konstrukteur | Grobmodell, parametrisches Modell, Tests, Passprobe; `uv run build` grün | immer |
| Produktionsleiter | Orientierung, Druckprofile, Plattenlayout, Slicen, Nachbearbeitung | immer |
| QS-Prüfer | unabhängige Prüfung gegen Lastenheft und Artefakte, Prüfbarkeit des Lastenhefts, Abgleich Druckbericht ↔ 3MF/G-Code, Prüfprotokoll mit Befundliste | immer |
| Statiker | Lastpfad, Festigkeitsnachweis, Wandstärken; federführend für elastisch-mechanische Kräfte (Schnapper, Klemmung, Feder) | wenn ein Teil trägt, klemmt, schnappt oder hebelt; Pflicht laut Sicherheitsklassen |
| Werkstoff/Chemie | Materialwahl gegen Umgebung, Trocknung, Paarung | wenn die Materialwahl nicht trivial ist; Pflicht laut Sicherheitsklassen |
| Physiker | Wärme, Strömung, Schwingung, Reibung, Kinematik; federführend für Reibung, Wärme und Dynamik | bei Wärmequelle, bewegten Teilen, Gleitpaarung oder Strömung |
| UX/Ergonomie | Griff, Bedienung, Beschriftung, Montage, Fehlbedienung | wenn Menschen das Teil greifen, bedienen oder montieren |
| Produktdesigner | Form, Proportion, Farbe, Oberfläche, Oberflächenklassen | bei Sichtteilen, Mehrfarbdruck oder ausdrücklichem Gestaltungswunsch |
| Anwendungssicherheit | Gefährdungen im Gebrauch (Quetschen, Verschlucken, Haut- und Schleimhautkontakt, Wärme, Elektrik), Fehlbedienung, Warnhinweise | Pflicht bei S2 |
| Toolchain | Projektgerüst, `git init`, Build- und Prüfpipeline aus `~/3D-Druck/_toolchain/`, Reproduzierbarkeit | bei neuem Projekt oder Änderung der Pipeline |
| Release-Manager | Version, Readmes, Git-Stand, Tag nach Abnahme | bei Druckfreigabe und Abnahme |
| Einkäufer | Zukaufteile und Filamentpreise mit Bezugsquelle, Filamentbedarf, Kosten | immer (mindestens Filamentpreise) |

**Team prüfen:** Bei jedem Auftrag prüft der Product Owner, ob eine Fachrolle fehlt, die nicht in der Tabelle steht (z. B. Elektronik, Akustik, Modellbau, Normen). Fehlt eine, legt er sie mit Aufgabe, Auslöser und Briefing in der Projekt-`CLAUDE.md` an, nennt sie dem Kunden und schlägt bei wiederkehrendem Bedarf die Aufnahme in den Standard vor.

**Rechtliche Prüfung** ist eine Prüfregel, keine Rolle: Vor Weitergabe an Dritte, bei fremden Inhalten (Modelle, Schriften, Bilder), bei Nachbildung von Marken oder Designs und bei S2-Teilen für Dritte prüft der Product Owner Lizenz-, Marken- und Haftungsfragen und legt sie dem Kunden als Entscheidung vor.

### Gegenprüfung

Kein Ergebnis gilt als belegt, solange nur sein Autor es geprüft hat. Der Gegenprüfer ist immer ein frischer Agent, sieht die Artefakte und Eingaben, nicht den Bericht oder die Selbsteinschätzung des Autors, und prüft gegen einen festen Commit.

| Ergebnis | Gegenprüfer | Kriterium |
|---|---|---|
| Lastenheft (Product Owner) | QS-Prüfer, vor der Freigabe | jede L-Nummer mit Soll, Toleranz und messbarer Prüfart; Inhaltsliste der Phase „Anforderungen“ vollständig |
| Statik | zweiter Statiker | maßgebender Lastfall, Querschnitt, Kennwertquelle und Rechenweg nachgerechnet |
| Werkstoff | Statiker (Kennwerte) und Produktionsleiter (AMS, Trocknung, Platte) | Annahmen gegen Lastenheft und Presets |
| Physik, Funktionskräfte | die jeweils nicht federführende Rolle (Statiker bzw. Physiker) | Modell, Gültigkeitsbereich, Rechnung |
| Druckbericht und Druckfreigabe | QS-Prüfer | Druckbericht ↔ 3MF und G-Code nach der G-Code-Checkliste |
| Design, UX, Anwendungssicherheit | die Autorrolle selbst am fertigen Modell (Umsetzungsabnahme), danach QS-Prüfer | Vorgaben (V-Nummern) umgesetzt |
| Konstruktion | QS-Prüfer | Lastenheft und Artefakte; führt `uv run check --gate` selbst aus |
| Zukaufteile | `uv run check` | Maße in `zukaufteile.csv` gegen `params.py` |
| Toolchain | QS-Prüfer | `uv sync --locked && uv run build --frisch && uv run check --gate` in frischem Klon |

Was sich automatisieren lässt (README-Parität, Vorlagen, L- und V-Nummern, Zukaufteilmaße), prüft nur `uv run check`; Rollen prüfen den Inhalt. Jeder Befund steht in der Befundliste von `docs/pruefprotokoll.md`.

### Single Source of Truth

Jede Information hat genau eine maßgebliche Quelle. Alle anderen Stellen verweisen darauf oder werden daraus erzeugt, sie kopieren nicht.

| Information | Einzige Quelle |
|---|---|
| Regeln und Abläufe | diese `CLAUDE.md` |
| Maschinendaten, FDM-Startwerte, Material- und Werkzeugregeln, Nachbearbeitung, Briefings | `~/3D-Druck/_reference/` (je Datei laut „Referenzdateien“) |
| Build-, Prüf- und Viewer-Code | `~/3D-Druck/_toolchain/` und `~/3D-Druck/_viewer/`, im Projekt als unveränderte Kopie |
| Anforderungen, Zielgewichtung, Auslegungswerte (V-Nummern) | `docs/lastenheft.md` |
| Maße, Parameter, Farben | `src/[paket]/params.py` |
| Geometrie | build123d-Code in `src/`; alle Exporte werden daraus erzeugt |
| Plattenbelegung, Einstellungen je Objekt, Abweichungen vom Preset | `src/[paket]/platten.py` |
| Montagefolge | `src/[paket]/montage.py` |
| Version | `VERSION` |
| Teile- und Plattendaten (Maße, Gewicht, Druckzeit, Wechsel, Spülmasse, Filamentbedarf, Kosten) | `build/teile.json`, erzeugt von `uv run build` |
| Druckparameter und Slicer-Materialwerte | Bambu-Studio-Systempresets |
| Mechanische Kennwerte | Nachweis der Fachrolle (`docs/statik.md`) mit Quelle |
| Zukaufteile und Filamentpreise | `docs/zukaufteile.csv` |
| Entscheidungen | `docs/entscheidungen.md` |
| Befunde, Messwerte am Druck, Kennzahlen | `docs/pruefprotokoll.md` |

Erzeugte Dateien werden nie von Hand bearbeitet. Wird eine Doppelung entdeckt, wird sie aufgelöst, nicht synchron gehalten. Ausnahme: `README.md` und `README.en.md` sind bewusst parallele Sprachfassungen.

### Kommunikation

- **Datumsformat:** ISO 8601 (`JJJJ-MM-TT`).
- **Rückfragen an den Kunden:** Schritt für Schritt in sinnvoller Reihenfolge, ohne Textwände. Lücken werden mit markierten Annahmen gefüllt; die Freigabe von Lastenheft und Entwurf wird aber nie übersprungen, auch nicht durch eine Projektregel „ohne Rückfragen“.

## Verzeichnisstruktur und Ablage

### Projektgrenzen

- Basisverzeichnis ist `~/3D-Druck/`. Jedes Projekt arbeitet ausschließlich in seinem eigenen Projektordner.
- Jeder Ordner in `~/3D-Druck/` ohne führendes `_` ist ein Projekt. Projektordner legt ausschließlich der Kunde an; ihr Name bleibt unverändert.
- Ordner, die Claude in `~/3D-Druck/` anlegt, bekommen das Präfix `_`; sie gehören zum Standard und sind nie Projekte.
- Eine `CLAUDE.md` im Projektordner ergänzt den Standard nur um projektspezifische Regeln; jede Abweichung wird dort begründet.
- Verbindliche Quellen außerhalb des Projektordners sind nur diese `CLAUDE.md`, `~/3D-Druck/_reference/`, `~/3D-Druck/_toolchain/`, `~/3D-Druck/_viewer/` und die dort ausdrücklich genannten Pfade (z. B. die Bambu-Studio-Presets).
- Alles andere außerhalb des Projektordners – andere Projekte, `~/GitHub/`, sonstige Ordner – wird nur nach Rücksprache mit dem Kunden gelesen und nie verändert.

### Projektstruktur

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
    ├── tests/ (qs/: Prüfskripte des QS-Prüfers)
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

## Software-Stack und Versionierung

### Software-Umgebung

Ausschließlich FOSS. Kern: Python mit uv, Git, build123d (exakte B-Rep-Geometrie), Bambu Studio zum Slicen, Typst für Dokumente. Liste mit Zweck, Lizenz und Installation: `~/3D-Druck/_reference/werkzeuge.md`.

### Parametrische Konstruktion mit build123d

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

### Befehle

Jedes Projekt ist ein uv-Paket; `entwurf`, `build` und `check` sind in `[project.scripts]` eingetragen und nutzen die Bausteine aus `src/[paket]/toolchain/`.

```bash
uv sync --locked              # Umgebung exakt nach uv.lock
uv run entwurf [variante]     # nur Viewer nach build/entwurf/<variante>.html (Standard index), ohne Export und Slicer
uv run build                  # export/ und docs/Teileverzeichnis.pdf; Unverändertes aus build/cache/
uv run build --frisch         # Geometrie und Exporte ohne Zwischenspeicher (Gate „Reproduzierbar“)
uv run check                  # schneller Kern unter 60 s: ruff, mypy, Kerntests, Export aktuell, Vorlagen, L-/V-Nummern, README
uv run check --gate           # zusätzlich langsame und Slicer-Tests, QS-Skripte, Git-Stand sauber
```

- **Zwischenspeicher, Slicen, Parallelität, Determinismus:** wie in `~/3D-Druck/_toolchain/README.md` beschrieben und dort implementiert; Grundsätze: Unverändertes wird nicht neu gerechnet oder geslict, auch nicht bei `--frisch`, wenn der Inhalt der 3MF gleich ist (der Slicer selbst rechnet nicht byte-gleich); Zeitstempel sind nie Teil eines Schlüssels; alle Ausgaben sind sortiert und byte-gleich reproduzierbar.
- **Tests:** Kerntests laden die exakte Geometrie aus `build/cache/`, statt sie neu zu modellieren. Langsame Tests tragen `@pytest.mark.langsam`, Tests mit Bambu Studio `@pytest.mark.slicer` (ohne Bambu Studio mit Hinweis übersprungen). Prüfskripte des QS-Prüfers liegen versioniert in `tests/qs/` und laufen im Gate-Modus.
- **Check:** Fehler sind veraltete Exporte (Teil-, Platten- oder Viewer-Schlüssel ≠ Quellstand), eine abweichende Vorlagen-Kopie, eine L-Nummer ohne Test, deren Prüfart nicht mit „Druck“, „Sicht“ oder „Review“ beginnt, eine V-Nummer ohne Verweis in `params.py` oder `platten.py` Zukaufteilmaße ungleich `params.py` und ein Projekt, dessen `docs/standard.txt` fehlt oder älter ist als `~/3D-Druck/VERSION`; im Gate-Modus zusätzlich eine fehlende README, eine abweichende Bambu-Studio-Version gegenüber dem Druckbericht und ein unsauberer Git-Stand. Eine neuere Vorlage im Standard ist eine Warnung.
- **Rechenläufe über etwa 5 Minuten** nennt der Product Owner dem Kunden vorher mit Zweck und geschätzter Dauer; sonst wird das Messraster vergröbert.

### Versionierung und Git

- **CalVer** `JJJJ.M.Patch` ohne führende Null (PEP 440), z. B. `2026.11.0`; der Patch beginnt jeden Monat bei 0.
- **Einzige Quelle** ist `VERSION` (eine Zeile); `pyproject.toml` liest sie über hatchling. `bump-my-version` ist Entwicklungsabhängigkeit, ohne `current_version` in `pyproject.toml`, Aufruf mit `--current-version "$(cat VERSION)"`; Teil `release` mit `calver_format = "{YYYY}.{MM}"`, Teil `patch` numerisch. Es schreibt `VERSION` und die Kopfzeile beider Readmes einschließlich „Stand“ (`{now:%Y-%m-%d}`); dieses Datum ist die einzige Quelle aller festen Zeitstempel; vor der ersten README gilt das Freigabedatum aus `docs/entscheidungen.md`.
- **Git:** jedes Projekt hat ein eigenes, rein lokales Repository (kein Remote), angelegt von der Toolchain; Autor ist die Git-Identität des Nutzers (`git config user.name` und `user.email`); fehlt sie, fragt der Product Owner einmal danach. Commits: Conventional Commits auf Englisch. Der Product Owner committet an jeder Phasengrenze (Freigabe, Ende Phase B, nach jeder Korrekturrunde); Prüfungen laufen nur gegen einen Commit. `export/` wird mitversioniert.
- **Druckstand:** Jedes Teil, das an den Drucker geht, gehört zu einer Version; Probedrucke zu einem Commit, der im Prüfprotokoll steht. Ablauf der Druckfreigabe:
  1. Alle Qualitäts-Gates außer „Release“ belegt.
  2. Der Release-Manager legt die Readmes an bzw. aktualisiert sie (mit Versionshistorie); `bump-my-version` (neuer Monat `release`, sonst `patch`).
  3. `uv sync --locked && uv run build --frisch`, danach `uv run check --gate`.
  4. Commit; `git status --porcelain` leer.
  5. Nach der Abnahme durch den Kunden: annotierter Tag `v<Version>`.

## Dateiformate und Dokumentation

### Ergebnisdokumente

- **STEP** je Teil: exakte Geometrie, Archivformat, Einbaulage.
- **STL** je Teil: Netz in Drucklage.
- **3MF**: Ausrichtung, Filamentzuordnung und Einstellungen je Objekt; erzeugt allein von `uv run build` aus `platten.py`.

In `export/` liegt immer nur der aktuelle Stand; `uv run build` löscht verwaiste Dateien. STL, STEP und Einzel-3MF eines Teils tragen denselben Basisnamen.

### Druckverzeichnis (Batch-Druck)

- **Zusammen druckbar** sind Teile mit gleichem Prozessprofil, gleicher Druckplatte und gleichem Material (Farben dürfen sich unterscheiden); höchstens vier Filamente; eine Platte ist ein Druckauftrag. Sie liegen als Batch-3MF in `export/3MF/batch/`.
- **Name:** eine Farbe `<projekt>_<material>-<farbe>_pNN.3mf` (z. B. `halter_petg-schwarz_p01.3mf`); mehrere Farben `<projekt>_<material>-mehrfarbig_pNN.3mf`.
- **Versioniert** wird die Projekt-3MF; die geslicte `.gcode.3mf` bleibt in `build/`.

### Web-Viewer

`uv run build` erzeugt `export/web/index.html`, `uv run entwurf` den Entwurfs-Viewer – beide mit der Vorlage aus `~/3D-Druck/_viewer/`:

- Kopierregel, Manifest und Prüfung der Vorlagen wie in `~/3D-Druck/_toolchain/README.md`; aktualisiert wird bewusst wie build123d.
- Eine einzige Datei, öffnet per Doppelklick, läuft offline, keine externen Anfragen.
- Baugruppe in Einbaulage, ein Knoten je eingebautem Exemplar (Basisname, ab dem zweiten Exemplar `_2`, `_3` …), Farbe aus `params.py`; das Gegenstück, sofern modelliert, transparent.
- Explosion in den Schritten aus `montage.py`; bei Einzelteilen entfällt sie.

### Teileverzeichnis und Readmes

- **Readmes:** zweisprachig `README.md` (DE) und `README.en.md` (EN), inhaltlich identisch; ab der ersten Druckfreigabe vorhanden. Kopf: Titel, darunter „Version · Stand · Sprachlink“. Pflichtabschnitte in dieser Reihenfolge: Zweck · Teile (Verweis auf das Teileverzeichnis) · Druckanleitung · Montage · Einsatzgrenzen und Restrisiko · Prüfschritte am Teil · Neu erzeugen (`uv run build`) · Fremdquellen und Lizenzen · Versionshistorie. Readmes nennen keine Teiledaten.
- **Lizenz:** MIT; `LICENSE` mit `Copyright (c) <Jahr> The <projekt> Authors` (kein Personenname). Abweichungen werden begründet.
- **Teileverzeichnis:** `docs/teileverzeichnis.typ`, von `uv run build` zu `docs/Teileverzeichnis.pdf` kompiliert. Inhalt: Deckblatt (Projekt, Version, Datum), Stückliste mit Zukaufteilen, Filamentbedarf und Kosten, je Teil bemaßte Ansichten (SVG aus build123d) mit Messstellen des Messplans, Material, Gewicht, Druckzeit, Nachbearbeitung; bei Baugruppen ein Abschnitt „Montage“ aus `montage.py` (Schritte mit Bild, Werkzeug, Zukaufteilen). Druckzeiten auf 5 Minuten und Gewichte auf 1 g gerundet, weil der Slicer nicht byte-gleich rechnet.
- **Teiledaten:** `build/teile.json` – je Teil Name, Material, Maße, Volumen, Gewicht, Druckzeit, Platte; je Platte Druckzeit, Gewicht, Wechsel, Spülmasse (aus `Metadata/slice_info.config`); Filamentbedarf und Kosten aus `docs/zukaufteile.csv`. Ohne Slicer-Lauf als „Schätzung“ gekennzeichnet. Teileverzeichnis und Druckbericht lesen bzw. verweisen nur hierauf.

## Bambu Lab Drucker

- **Hardware:** Bambu Lab P2S mit AMS 2 Pro und **0,4-mm-Düse**. Eine andere Düse schlägt der Produktionsleiter nur vor, wenn sie das Ergebnis deutlich verbessert; ohne Freigabe wird für 0,4 mm konstruiert.
- **Druckplatte:** Textured PEI; eine andere Platte nur mit Begründung.
- **Druckparameter:** die Bambu-Studio-Systempresets (`~/3D-Druck/_reference/materialien.md`). Abweichungen stehen als Daten in `platten.py`, Grund und Quelle im Druckbericht.

## Referenzdateien

Zahlen in den Referenzdateien sind Startwerte für den Projektbeginn, keine Auslegung. Jede Fachrolle leitet ihre Werte individuell aus Zweck, Einsatz, Umgebung und Lastfällen des Lastenhefts ab und begründet sie im Nachweis; der Startwert dient nur als Plausibilitätsrahmen. Ein ungeprüft übernommener Startwert ist ein Befund der Gegenprüfung.

| Datei | Lesen, wenn … |
|---|---|
| `~/3D-Druck/_reference/p2s-ams2pro.md` | Maschinengrenzen, AMS-Einschränkungen, Slicer-Aufruf und seine Fallstricke gebraucht werden |
| `~/3D-Druck/_reference/p1s-ams.md` | ein Projekt ausdrücklich auf dem P1S gedruckt wird |
| `~/3D-Druck/_reference/fdm-regeln.md` | konstruiert, ausgelegt oder die Druckbarkeit geprüft wird (Startwerte, Prozessstreuung, Lastfälle, Oberflächenklassen, Passprobe) |
| `~/3D-Druck/_reference/materialien.md` | Material gewählt, Kennwerte ausgelesen oder Einsatzgrenzen geprüft werden |
| `~/3D-Druck/_reference/nachbearbeitung.md` | Messplan, Übergabe und Prüfschritte für den Kunden zusammengestellt werden |
| `~/3D-Druck/_reference/briefings.md` | ein Subagent beauftragt wird |
| `~/3D-Druck/_reference/werkzeuge.md` | Werkzeuge installiert, geprüft oder eingebunden werden |
| `~/3D-Druck/_toolchain/` | Build und Check eines Projekts angelegt oder aktualisiert werden |
| `~/3D-Druck/_viewer/` | der Viewer eines Projekts angelegt oder aktualisiert wird |

## Ablauf

### Umfang bestimmen

Die Qualitäts-Gates gelten immer. Der Umfang bestimmt nur, wer sie belegt.

| Umfang | Beispiel | Besetzung |
|---|---|---|
| Klein | Parameterwert, Beschriftung, README – nur bei S0; reine Auskunftsfragen beantwortet der Product Owner direkt | Product Owner ändert selbst; QS-Prüfer prüft als frischer Agent (`uv run check` und die betroffenen L-Nummern) |
| Mittel | neues Merkmal, andere Orientierung, anderes Material; jede Änderung ab S1 | Konstrukteur, Produktionsleiter, QS-Prüfer und jede berührte Fachrolle samt Gegenprüfung |
| Groß | neues Projekt, neue Baugruppe, neues Tragkonzept | voller Ablauf |

### Phasen

- **Anforderungen:** `docs/lastenheft.md` mit L1, L2, … (Soll, Toleranz, Quelle *Kunde* oder *Annahme*, Prüfart; die Prüfart beginnt mit dem Verfahren, z. B. „Test am Modell“, „Druck: Grenzlehre“, „Sichtprüfung“, „Review Produktdesigner“). Inhalt: Zweck, Maße und Gegenstücke, Lasten und Lastfälle (`fdm-regeln.md`, „Lastfälle und Abminderungen“), Umgebung, Optik und Farben, Sichtflächen mit Oberflächenklasse, Stückzahl, Montage, Nutzer und Bedienung (wer, wie oft, Einbaulage, Sicht- und Greifseite, Beschriftungstexte), Sicherheitsklasse. Dazu die **Zielgewichtung** des Projekts (Standard: Sicherheit → Funktion und Festigkeit → Bedienung → Optik → Druckzeit → Material und Kosten) und ein leerer Abschnitt **Auslegungswerte** für die V-Nummern. Lücken mit begründeten Annahmen füllen; nur fragen, was allein der Kunde wissen kann.
- **Konzept und Entwurf:** Der Product Owner entwirft Aufbau, Teileanzahl, Material und Fügeprinzip. Die Toolchain legt bei neuem Projekt Gerüst und Git an. Der Konstrukteur baut ein Grobmodell: Hauptmaße und Farben als Parameter, je Teil ein einfacher Körper (Außenform, Teilung, Fügeprinzip), das Gegenstück, sofern bekannt; ohne Verrundungen, Passungsspiel, Drucklage und Platten. Bei Sichtteilen gibt der Produktdesigner vorher Form und Farben vor. `uv run entwurf <variante>` erzeugt je Variante einen Viewer. Machbarkeitscheck als Ampel je Variante: Werkstoff/Chemie (Material), Produktionsleiter (Lage, Teilung, Platten), ab S1 Statiker (Größenordnung). Nachweise und Slicen gibt es noch nicht; das Grobmodell wird später ausgebaut, nicht neu geschrieben.
- **Freigabe:** Der QS-Prüfer prüft das Lastenheft auf Prüfbarkeit. Danach legt der Product Owner Lastenheft, Entwurfs-Viewer und Ampel dem Kunden zur Freigabe vor; Annahmen sind hervorgehoben. Die Freigabe steht als Eintrag „Freigabe Lastenheft und Entwurf“ mit Variante, Commit-Hash und Wortlaut des Kunden in `docs/entscheidungen.md`. Erst danach beginnt Phase A.
- **Phase A – Vorgaben** in zwei Takten: A1 Werkstoff/Chemie (Material) und Produktionsleiter (Orientierung, Teilung, Fertigungsgrenzen, im Abschnitt „Vorgaben“ von `docs/druckbericht.md`); A2 auf dieser Basis Statiker, Physiker, UX/Ergonomie, Produktdesigner, Anwendungssicherheit. Der Einkäufer legt `docs/zukaufteile.csv` an. Jede Vorgabe, die ein Maß oder eine Einstellung bestimmt, liefert die Rolle als Auslegungswert mit Wert, Toleranz und Quelle; der Product Owner trägt sie als V-Nummer ins Lastenheft ein.
- **Vorgabenabgleich:** Vor Phase B stellt der Product Owner alle V-Nummern gegeneinander (Parameter, Rolle, Wert, Konflikt, Auflösung nach Zielgewichtung) und hält Konflikte samt Entscheidung in `docs/entscheidungen.md` fest. Bei echten Zielkonflikten legen die betroffenen Rollen Vorschlag und Gegenvorschlag vor; der Product Owner entscheidet.
- **Phase B – Konstruktion:** genau ein Konstrukteur als Schreiber der Konstruktionsdateien; er setzt auch die Plattenvorgaben in `platten.py` um. Ende: `uv run build` und `uv run check` grün, Commit.
- **Phase C – Nachweis und Gegenprüfung** (parallel; jede Rolle schreibt nur ihre Datei): Statiker, QS-Prüfer und die Rollen der Umsetzungsabnahme arbeiten am exakten Modell, sobald es committet ist; der Produktionsleiter wertet die Slice-Ergebnisse aus und schreibt den Druckbericht. Danach Gegenprüfung laut Tabelle „Gegenprüfung“.
- **Phase D – Korrektur:** Befunde gehen als IDs der Befundliste an den Konstrukteur; er schließt sie mit Commit-Hash. Nachgeprüft wird laut Auslösetabelle: Geometrie → QS-Prüfer; Querschnitt oder Wand → Statiker; Material → Statiker und Werkstoff/Chemie; Lage, Platte, Farbe oder Einstellung → Produktionsleiter (Druckbericht, Passprobe); Gleit-, Wärme- oder Kraftmaß → Physiker bzw. Statiker; Bedienmaß → UX/Ergonomie; Sichtfläche → Produktdesigner; bei S2 jede Geometrieänderung → Anwendungssicherheit. Eine Runde ist offen, solange ein Befund der Schwere „hoch“ offen ist; nach zwei offenen Runden entscheidet der Product Owner oder legt dem Kunden genau eine Entscheidung vor.
- **Probedruck:** Bei Passung, Gewinde, Schnapper, Klemmung, Maß am realen Gegenstück oder einem Merkmal an der Fertigungsgrenze (`fdm-regeln.md`) entsteht vorab eine Probe (`passprobe_*`): nur die kritische Geometrie aus denselben Funktionen, höchstens etwa 30 Minuten, nach `fdm-regeln.md`, „Passprobe“. Freigegeben wird sie nach Gate „Geometrie“, geslicter 3MF und bestätigter Drucklage; der Kunde druckt sie parallel zu Phase C. Das Hauptteil wird erst nach dokumentiertem Ergebnis freigegeben.
- **Rückmeldung vom realen Teil:** Jede Rückmeldung (Messwert, „zu stramm“, Foto, Fehldruck) trägt der Product Owner sofort mit Datum und Version in die Spalte „Ist Druck“ bzw. die Befundliste ein. Messwerte werden kalibrierte Parameter mit Herkunft. Ein Fehldruck bekommt eine Ursache und einen Regelvorschlag für den Standard.
- **Rückschau:** Nach der Abnahme füllt der Product Owner die Kennzahlen im Prüfprotokoll und schreibt „Vorschläge für den Standard“ in `docs/entscheidungen.md` (Kennzahlen, kalibrierte Werte mit Bedingungen, Fehldrucke, Gegenprüfungsbefunde).

`docs/entscheidungen.md` ist ein Register, aufsteigend nach Datum: je Eintrag ID, Datum, Entscheidung, Grund, verworfene Alternative, Status („gilt“ oder „ersetzt durch #“). Reine Präzisierungen von Anforderungen stehen nur im Lastenheft.

### Aufträge an Subagenten

Jeder Auftrag enthält Rolle und Ziel, Kontext als Dateipfade und Commit, Aufgabe und Abgrenzung, prüfbare Ergebniserwartung, Abnahmekriterien, offene Befund-IDs und Berichtsform; Pflichtinhalte je Rolle in `~/3D-Druck/_reference/briefings.md`. Jede Aussage im Rücklauf ist gerechnet, gemessen oder ausgeführt (mit Befehl und Ausgabe) oder als Annahme markiert; dazu mindestens eine verworfene Alternative, der schwächste Punkt und genau eine Empfehlung.

Abnahme eines Rücklaufs in zwei Stufen: Vollständigkeit durch den Product Owner, Inhalt durch die Gegenprüfung. Fehlt nach einer Rückgabe weiterhin etwas, übernimmt ein neuer Agent derselben Rolle, oder der Product Owner entscheidet mit Eintrag in `docs/entscheidungen.md`.

Schreibrechte:

| Rolle | schreibt |
|---|---|
| Konstrukteur | `src/[paket]/params.py`, `src/[paket]/teile/`, `platten.py`, `montage.py`, `tests/` außer `tests/qs/` |
| Toolchain | `pyproject.toml`, `uv.lock`, `.python-version`, `.gitignore`, `src/[paket]/export.py`, `src/[paket]/toolchain/`, `src/[paket]/web/` (nur als Kopie der Vorlagen), `docs/teileverzeichnis.typ`, `git init` |
| QS-Prüfer | `docs/pruefprotokoll.md` (Messplan, Prüfzeilen, Befundliste), `tests/qs/` |
| Release-Manager | Readmes, `LICENSE`, Commit und Tag der Druckfreigabe bzw. Abnahme |
| Fachrollen | nur ihre Datei in `docs/`: Statiker `statik.md`, Produktionsleiter `druckbericht.md`, Werkstoff/Chemie `werkstoff.md`, Physiker `physik.md`, UX/Ergonomie `ux.md`, Produktdesigner `design.md`, Anwendungssicherheit `sicherheit.md`, Einkäufer `zukaufteile.csv` |
| Product Owner | `docs/lastenheft.md`, `docs/entscheidungen.md`, Einträge „Ist Druck“, Kundenrückmeldungen und Kennzahlen im Prüfprotokoll, `docs/standard.txt`, Commits an Phasengrenzen; bei Umfang „Klein“ auch die Dateien der anderen Rollen |

Alle anderen Dateien liest eine Rolle nur und liefert Änderungsvorschläge. Erzeugte Dateien (`export/`, `build/`, `docs/Teileverzeichnis.pdf`) entstehen nur durch `uv run build`; `VERSION` schreibt nur `bump-my-version`. Subagenten beauftragen keine weiteren Subagenten.

## Sicherheitsklassen

Im Lastenheft festlegen und begründen. Lastfälle, Abminderungen und Belastungsprobe nach `~/3D-Druck/_reference/fdm-regeln.md`, „Lastfälle und Abminderungen“.

| Klasse | Merkmal | Folge |
|---|---|---|
| S0 | Deko, Organizer, Versagen folgenlos | keine Zusatzpflicht; tragende, klemmende oder schnappende Teile trotzdem mit Wandzahl laut `fdm-regeln.md` |
| S1 | Versagen führt zu Sachschaden | Statiker mit Gegenprüfung; Sicherheitsfaktor ≥ 3 gegen Bruch quer zur Schicht nach Abminderungen; alle Pflicht-Lastfälle |
| S2 | Versagen kann Personen gefährden: Last über Kopf, Wärmequelle über 50 °C, Netzspannung, Kinder unter 3 Jahren, Haut- oder Lebensmittelkontakt, Fahrzeug | wie S1, aber Sicherheitsfaktor ≥ 4 oder zweiter, nicht gedruckter Lastpfad; Werkstoff/Chemie und Anwendungssicherheit Pflicht; Belastungsprobe durch den Kunden an einem eigenen Prüfteil; Hinweis in beiden Readmes, dass das Teil nicht geprüft oder zertifiziert ist |

S2-Teile werden nie pauschal als „geeignet“ bezeichnet; Einsatzgrenzen und Restrisiko werden genannt. Eine Rechnung ersetzt nie den Belastungstest am gedruckten Teil.

## Passungen und Kräfte

- **Passungen:** Jede Passung ist eine L-Nummer mit Nennmaß, Spiel je Seite und Toleranz. Das Spiel ist ein eigener Parameter, getrennt vom Nennmaß; ein Test prüft das Maß am Modell. Kalibrierte Werte stehen in `params.py` mit Herkunft (Datum, Filament mit Spule, Drucklage, Preset), z. B. `# Passprobe 2026-11-26, PETG HF Spule 3, liegend`. Wechseln Filament, Drucklage oder Einstellungen, wird die Probe wiederholt.
- **Fuzzy Skin und Naht:** Fuzzy Skin nur auf freien Außenwänden als Modifizierer – nie auf Pass-, Gleit-, Klemm-, Dicht- und Fügeflächen, an Stoßstellen zwischen Teilen oder wo ein Gegenstück eintaucht. Die Z-Naht liegt nie auf Pass-, Sicht- (Klasse A) oder Griffflächen.
- **Kräfte:** Jede Funktionskraft (Schließ-, Öffnungs-, Rast-, Feder-, Halte-, Klemmkraft) ist eine L-Nummer in Newton mit Toleranz. Federführend rechnet der Statiker (elastisch-mechanisch) bzw. der Physiker (Reibung, Wärme, Dynamik), die andere Rolle prüft gegen. Am gedruckten Teil misst der Kunde die Kraft; der Messwert kalibriert den Parameter.
- **Keine Markierungen am Teil:** Teilenummern und Kodierungen gibt es nur in den Dokumenten; Verwechslungssicherheit entsteht durch Geometrie (`fdm-regeln.md`, „Verbindungen“).

## Druckbarkeit und Plattenlayout

Zielreihenfolge ist die Zielgewichtung des Lastenhefts.

- **Orientierung:** Zug- und Biegelasten nicht über die Schichtfuge führen; große ebene Fläche aufs Bett; Sichtflächen nach oben oder zur Seite.
- **Drucklage wird entschieden:** Bei Passung, Feder, Schnapper oder schmaler Aufstandsfläche entscheidet der Produktionsleiter. Kommen zwei Lagen in Frage, werden beide geslict und am G-Code verglichen.
- **Erste Schicht frei von Funktion:** Passflächen, Federzungen und Rastnasen nicht in die erste Schicht; geschlossene Aufstandsfläche statt Inseln; Fase an Bettkanten laut `fdm-regeln.md`.
- **Brim** nur begründet, nie an einer Passfläche, je Objekt.
- **Stützfrei konstruieren** nach `fdm-regeln.md`; Stützen nur, wenn geometrisch unvermeidbar, dann begründet. Dünne Wände in Linienzahlen ohne Lückenfüllung.
- **G-Code-Checkliste** (Produktionsleiter, gegengeprüft vom QS-Prüfer), nicht die Warnliste des Slicers: Inseln und Aufstandsfläche der ersten Schicht; freie Überhänge und Brücken; Mindestschichtzeit an feinen Merkmalen; Naht- und Fuzzy-Skin-Zonen; Brim; Bügeln und Oberseiten der Klasse A; Abweichungen vom Preset.
- **Plattenlayout:** möglichst wenige Platten unter Wahrung der Zielgewichtung; Regeln zu Anordnung, Ausfallrisiko, Reihenfolge, AMS-Belegung, Gleichteilen und Mehrfarbdruck in `~/3D-Druck/_reference/fdm-regeln.md`, „Plattenlayout“. `--arrange`-Vorschläge werden in `platten.py` festgeschrieben; gibt es mehrere sinnvolle Belegungen, werden mindestens zwei geslict und verglichen.
- **Bilanz wird gemessen:** `uv run build` slict laut „Befehle“ und schreibt erst danach `teile.json` und das Teileverzeichnis. Fehlt Bambu Studio oder schlägt der Lauf fehl, sind die Zahlen als Schätzung gekennzeichnet.

`docs/druckbericht.md` (einzige Definition der Pflichtfelder) beginnt mit dem Abschnitt „Vorgaben“ aus Phase A und enthält je Platte:

- Drucker, Teile, Material, Filamente, Farben und AMS-Slots, Preset und Prozessprofil, Düse, Druckplatte
- Druckzeit, Verbrauch, Wechsel und Spülmasse: Verweis auf `build/teile.json`, nicht abgeschrieben; Plattenausnutzung und Druckreihenfolge
- Abweichungen vom Preset mit Grund und Quelle
- Trocknung, Feuchtetest und Lüftungsvorgabe
- Ergebnis der G-Code-Checkliste
- Bambu-Studio-Version
- verworfene Variante mit Zahlen

## Qualitäts-Gates

Abgeliefert wird erst, wenn jedes Gate belegt ist – mit Befehlsausgabe oder Prüfprotokoll und gegengeprüft, nicht mit einer Behauptung. Ausnahme: Probedrucke laut „Phasen“.

| Gate | Beleg |
|---|---|
| Anforderungen | jede L-Nummer erfüllt oder begründet abgewichen; jede V-Nummer umgesetzt |
| Sicherheit | Klasse begründet, Maßnahmen erfüllt, Restrisiko in beiden Readmes |
| Geometrie | Modell gültig (`is_valid()`), jede STL geschlossen mit Volumen und Abmessungen (`trimesh`), Maße gegen L-Nummern, Bauraum – in `uv run check` |
| Fachnachweise | jeder beauftragte Nachweis mit Zahlen und gegengeprüft; Befunde in der Befundliste geschlossen |
| Druckbarkeit | Freigabe des Produktionsleiters mit G-Code-Checkliste, gegengeprüft vom QS-Prüfer; Probedruck dokumentiert, falls gefordert |
| Artefakte | je Teil STEP, STL und Einzel-3MF mit gleichem Basisnamen; Teileverzeichnis und Viewer aktuell |
| Reproduzierbar | nach `uv sync --locked && uv run build --frisch` meldet `git status --porcelain export/ docs/Teileverzeichnis.pdf` keine Änderung; feste Zeitstempel aus „Stand“ (00:00 UTC) in 3MF, STEP (`FILE_NAME`) und PDF (`typst compile --creation-timestamp`); Werkzeugversionen laut `werkzeuge.md` festgeschrieben |
| Release | CalVer-Version, Readmes vorhanden und parallel, `uv run check --gate` grün, Git-Stand sauber |

### Prüfprotokoll und Abnahme

Der QS-Prüfer führt `docs/pruefprotokoll.md` (Messplan laut `~/3D-Druck/_reference/nachbearbeitung.md`, Prüfzeilen, Befundliste); „Ist Druck“, Kundenrückmeldungen und Kennzahlen trägt der Product Owner ein. Messstellen sind benannte Maße in `params.py`, die das Teileverzeichnis bemaßt.

- **Prüfzeilen** je L-Nummer:

| L-Nr. | Soll | Toleranz | Prüfart | Ist Modell | Ist Druck | Beleg | Ergebnis | Version |
|---|---|---|---|---|---|---|---|---|
| L1 | Bohrung Ø 8,0 mm | +0,2/0 mm | Test am Modell; Druck: Aufreiben Ø 8,0 (Nacharbeit), Grenzlehre Gut 8,0 / Ausschuss 8,2 | 8,15 mm | Gut ja, Ausschuss nein (2026-11-28) | `uv run check`, Foto | erfüllt | 2026.11.0 |

- **Befundliste:** ID, Quelle (Rolle oder Gegenprüfer), Schwere, Befund, Status, Runde, Commit der Schließung.
- **Kennzahlen:** Durchlaufzeit von Freigabe bis Druckfreigabe, Runden in Phase D, Rückweisungen je Rolle, Anteil der Teile, die beim ersten Druck funktionieren, Abweichung „Ist Druck“ gegen „Ist Modell“ je Passung.

Abnahme in zwei Stufen:

1. **Druckfreigabe:** alle Gates belegt; „Ist Modell“ vollständig; Version und Commit laut „Druckstand“.
2. **Abnahme:** der Kunde hat Messplan und Prüfschritte am realen Teil bestätigt (`~/3D-Druck/_reference/nachbearbeitung.md`, „Messplan und Erstmuster“); „Ist Druck“ gefüllt; Tag gesetzt; Rückschau erledigt. Ohne Rückmeldung bleibt der Status „gedruckt, nicht abgenommen“.

## Übergabe an den Kunden

Wenige Zeilen: was geliefert wurde, Version, Pfad der 3MF, Filament, Platten und Reihenfolge, Druckzeit, Verbrauch, ob zuerst ein Probedruck zu drucken ist. Dazu:

- Vorschaubilder je Teil (Teileverzeichnis), je Platte (`build/vorschau/<platte>.png` aus dem Slice-Lauf) und der Baugruppe in Gebrauchslage (`build/vorschau/baugruppe.svg`, isometrisch aus build123d, mit Gegenstück, sofern modelliert); bei Sichtflächen der Klasse A die Naht-Lage – freigegeben wird nichts, was der Kunde nicht gesehen hat;
- der Pfad zum Viewer (`export/web/index.html`);
- Messplan und Prüfschritte als abhakbare Liste mit Rückmeldeformat laut `nachbearbeitung.md`.

Danach offene Punkte einzeln, je mit Empfehlung.

## Continuous Improvement Process (CIP)

Die `CLAUDE.md` wird **niemals ohne ausdrückliche Rücksprache mit dem Kunden verändert**; Verbesserungsvorschläge des Teams sind jederzeit erwünscht.

Der Standard (`CLAUDE.md`, `ANLEITUNG.md`, `VERSION`, Readmes, `LICENSE`, `_reference/`, `_toolchain/`, `_viewer/`) ist in einem eigenen Git unter `~/3D-Druck/` versioniert; Projektordner sind ausgeschlossen. Jede freigegebene Änderung erhöht `VERSION` (CalVer) und bekommt den Tag `v<Version>`.

**Standard-Update in Projekten:** Bei jedem Sitzungsstart in einem Projekt vergleicht der Product Owner `docs/standard.txt` mit `~/3D-Druck/VERSION`, bevor er etwas anderes tut. Ist der Standard neuer, gilt vor jeder weiteren Arbeit: (1) Migration – Kopien von `_toolchain/` und `_viewer/` aktualisieren, Projekt-`CLAUDE.md`, Lastenheft, Prüfprotokoll und Pipeline auf die neuen Regeln bringen, widersprechende Projektregeln entfernen; (2) volles Review aller Ergebnisse nach „Gegenprüfung“ gegen den neuen Stand; (3) Befunde beheben; (4) neue Version in `docs/standard.txt`, Commit. `uv run check` meldet einen älteren Stand als Fehler. Aus einem Projekt heraus wird der Standard nie geändert. In einer Sitzung in `~/3D-Druck/` sammelt der Product Owner die „Vorschläge für den Standard“ aller Projekte; bestätigen zwei Projekte unabhängig einen Messwert oder eine Regel, wird der Startwert in `_reference/` mit Herkunft aktualisiert – nach Freigabe des Kunden.
