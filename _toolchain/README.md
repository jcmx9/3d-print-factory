# Toolchain-Vorlage

Version 2026.12.8 · Teil des 3D-Druck-Standards (`~/3D-Druck/CLAUDE.md`)

## Zweck

Gemeinsame Bausteine für `uv run build` und `uv run check` aller Projekte: Zwischenspeicher, Slicen, Parallelität, Determinismus und Prüfungen. Diese Datei ist die einzige ausführliche Beschreibung dieser Regeln; `CLAUDE.md` verweist hierher. Bambu-Workarounds mit Belegen: `~/3D-Druck/_reference/p2s-ams2pro.md`, „Bekannte Fallstricke“. Projektinhalte (Teile, Platten, Teileverzeichnis) bleiben im Projekt.

## Kopierregel

- Ordner **ohne `tests/`** unverändert nach `src/<paket>/toolchain/` kopieren, `MANIFEST.sha256` eingeschlossen.
- Die Kopie wird nie bearbeitet. `pruefung.vorlagen_abgleich` meldet jede Abweichung vom Manifest als Fehler, eine neuere Version im Standard als Warnung „veraltet“.
- Im Projekt von ruff und mypy ausnehmen (geprüft wird die Vorlage, nicht die Kopie), z. B. `extend-exclude = ["src/<paket>/toolchain"]` bzw. `exclude`.
- Import relativ: `from .toolchain import anzeige, bambu, cache, deterministisch, parallel, pruefung`.
- Laufzeit: Python ≥ 3.12, Standardbibliothek; `parallel.step_export` und `parallel.occt_begrenzen` brauchen build123d/OCP.

## Zwischenspeicher

Ablage `build/cache/<art>/<name>/<schlüssel[:16]>/`, gültig erst mit Marke `.fertig` (voller Schlüssel); `Cache.ablegen` schreibt atomar über einen Temp-Ordner und entfernt ältere Einträge desselben Namens. Schlüssel sind SHA-256 über Inhalte, nie über Dateidaten oder Zeitstempel.

| Schlüssel | Funktion | Eingang |
|---|---|---|
| Quellen | `quellen_schluessel` | alle Dateien in `src/<paket>/` (rekursiv, Toolchain-Kopie eingeschlossen) außer `platten.py`, `montage.py`, `web/`; `uv.lock`, `.python-version`, Werkzeugversionen (Python, build123d, OCP, ocp-tessellate, numpy) |
| Teil | `teil_schluessel` | Quellen-Schlüssel, Teilename, weitere Parameter |
| Platte (Slicer-Lauf) | `platten_schluessel` | **Inhalt** der Projekt-3MF (sortierte Eintragsnamen und -inhalte, nicht die ZIP-Bytes), Bambu-Version, Preset-Hash (`preset_schluessel` über `preset_kette`), Kommandozeilen-Argumente |

Build-Stand `build/cache/stand.json` (für `pruefung.export_aktuell`), erzeugt mit `stand_schluessel(wurzel, paket, teil_schluessel=None)`, geschrieben mit `Cache.stand_schreiben` erst am Ende eines vollständigen Builds (alle drei Pflicht):

| Stand | Eingang | betrifft |
|---|---|---|
| `teile` | Quellen-Schlüssel | STEP, STL, Einzel-3MF, Ansichten |
| `platten` | `teile`, `platten.py`, `params.py`, Teil-Schlüssel | Batch-3MF, Slicen, `teile.json`, Teileverzeichnis |
| `viewer` | `teile`, `montage.py`, `params.py`, `web/`, Teil-Schlüssel | `export/web/` |

Teil-Schlüssel (Name → `teil_schluessel`) sind optional, müssen in Build und Check aber gleich übergeben werden.

## Slicen

- Geslict werden die **Batch-Platten**; Einzel-3MF nur für Teile ohne Batch-Platte und für Passproben (die übrigen Einzel-3MF sind Lieferformat, ihre Zahlen stehen schon in der Platte).
- Jeder Lauf hat einen eigenen Arbeitsordner `<arbeitsordner>/<platte>/` als `cwd` und `--outputdir` (dort entsteht `result.json`) und ein eigenes `--datadir`. Nie das Projekt- oder Standardverzeichnis als `cwd`.
- Wiederverwendung: gleicher Platten-Schlüssel → Ergebnis aus dem Zwischenspeicher, **auch bei `--frisch`** (der Slicer ist nicht byte-reproduzierbar; reproduzierbar muss die Projekt-3MF sein). Ein Release-Bump ändert nur das ZIP-Datum und slict deshalb nicht neu.
- Plattenbild aus `Metadata/plate_1.png` desselben Laufs; `png_lauf=True` nur, wenn ein eigener `--export-png`-Lauf nötig ist.
- Ohne Bambu Studio oder bei Fehlschlag: `schaetzung()` mit Kennzeichnung „Schätzung“.
- Workarounds (flache Presets, `Application`-Kennung, `PLATTEN_METADATEN`, Zeitlimit mit Wiederholung, SIGSEGV-Diagnose): `p2s-ams2pro.md`.

## Parallelität

Jedes Modell wird so selten wie möglich gerechnet. **Achtung, exportwirksam:** Das Laden aus einer BREP (`import_brep`, `parallel.brep_step_export`) ändert nachweislich letzte Ziffern der STEP und das STL-Netz; bei bestehender Druckfreigabe nur mit neuer Freigabe einführen, in neuen Projekten von Anfang an. Für Ansichten, Baugruppenbild und Viewer ist der BREP-Rundweg **dokumentwirksam, nicht exportwirksam**: STEP, STL und 3MF bleiben unverändert, nur SVG, Teileverzeichnis und Viewer ändern sich geringfügig. Die Druckfreigabe bleibt bestehen; die Änderung wird committet, und „Reproduzierbar“ wird zur nächsten Druckfreigabe belegt. Ohne Exportwirkung: STEP direkt im Teil-Auftrag erzeugen, 3MF die STL-Vernetzung mitnutzen lassen, Ansichten als eigene Pool-Aufträge. OCCT-Threads je Prozess: Standard 1; `parallel.occt_anteil(arbeiter)` (Kernzahl / Arbeiter) beschleunigt Modelle stark, ist aber erst nach belegter Byte-Gleichheit von STEP, STL und 3MF im Projekt zu verwenden. Der Quellen-Schlüssel vergleicht Python-Dateien ohne Kommentare und Docstrings und lässt Prüf- und Dokumentationsdateien (`check.py`, `pruefung.py`, `laufzeit.py`, `*.md`, `*.txt`) aus. Ansichten (SVG) großer Freiformteile werden mit dem Teil-Schlüssel zwischengespeichert.

| Regel | Wert |
|---|---|
| Budget gesamt | `parallel.budget()`: ≤ Kerne, ≤ `TOOLCHAIN_ARBEITER`; gleichzeitige Pools teilen es mit `aufteilen` |
| Geometrie, STL, Ansichten, 3MF | `geometrie_pool`: wiederverwendete `spawn`-Prozesse, OCCT- und BLAS-Threads je Prozess auf 1 |
| STEP | `step_pool`: frischer Prozess je Auftrag (prozessweite STEP-Kennungen) |
| Slicer | Threads, höchstens `SLICE_PARALLEL = 2` und Budget |
| Fehler | `ausfuehren` lässt alle Aufträge zu Ende laufen, dann `Sammelfehler` mit allen |

## Determinismus

- **Release-Datum** (`release_datum`): „Stand JJJJ-MM-TT“ aus der Kopfzeile von `README.md`, 00:00 UTC. Gibt es keine `README.md` (Erstanlage): das Datum der ersten Zeile in `docs/entscheidungen.md` mit „Freigabe“ und ISO-Datum. Sonst – oder bei einer `README.md` ohne „Stand“ – `FehlendesReleaseDatum`. Einzige Quelle aller festen Zeitstempel; nie das Build-Datum.
- **Zeitstempel als Nachschritt:** STEP (`step_zeitstempel`) und 3MF (`zip_normalisieren`) bekommen das Datum erst nach dem Zwischenspeicher; deshalb steckt es in keinem Schlüssel.
- **ZIP/3MF** (`zip_schreiben`): Einträge sortiert, fester `date_time`, Rechte `rw-r--r--`, Deflate Stufe 6, ohne Ordnereinträge.
- **JSON** (`json_text`): sortierte Schlüssel, Gleitkomma auf 4 Stellen gerundet (`-0.0` → `0.0`), UTF-8, Zeilenende.
- **PDF:** `typst compile --creation-timestamp <unix_zeit(datum)>`.
- **Sortierung:** Dateilisten, Manifest, Teile und Platten immer nach Name; `schreiben_wenn_anders` schreibt nur bei geändertem Inhalt.

## Laufzeitbericht

`laufzeit.Uhr` misst jeden Schritt (`with uhr.messen("teil/<name>/<schritt>")`), Dauern aus Pool-Prozessen kommen über `uhr.hinzufuegen`. `uhr.bericht(build/laufzeit.json)` gibt die zehn teuersten Posten mit Anteil aus und warnt ab 5 Minuten Gesamtdauer (`WARNGRENZE_S`). `build` misst Teile, Modellschritte, Exporte, Platten und Viewer; `check` ruft pytest mit `--durations=15` auf. Optimiert wird nur nach diesem Bericht, nie durch Ausprobieren.

## Entwurf öffnen

`uv run entwurf` öffnet jeden frisch erzeugten Entwurfs-Viewer mit `anzeige.oeffnen(datei)` im Standardbrowser: nicht blockierend (`open` auf macOS, sonst `xdg-open`, falls vorhanden; Ein- und Ausgaben auf `DEVNULL`, eigene Sitzung). Rückgabe `False`, wenn die Datei fehlt, kein Öffner da ist oder das Öffnen unerwünscht ist (`anzeige.gewuenscht`): Schalter `--still` auf der Kommandozeile oder Umgebungsvariable `TOOLCHAIN_OHNE_BROWSER` (`anzeige.AUS_VARIABLE`) gesetzt. Tests und Reviewer setzen die Variable immer (die Tests der Vorlage in `tests/conftest.py`).

## Bewährte Beschleunigung (Pilot Vase, 2026-12-02: kalter Build 741 → 130 s, Check 107 → 36 s, Exporte byte-gleich)

Erst mit dem Laufzeitbericht messen, dann in dieser Reihenfolge umsetzen; jede Maßnahme mit einem Lauf bestätigen.

| Maßnahme | Gewinn (Vase) | Wirkung |
|---|---|---|
| Ansichten mit `ansicht.svg_klasse()` statt `ExportSVG` (Pole per Index; Gridfinity: 25 s → 1,5–1,9 s je Ansicht) | größter Posten bei Freiformteilen | keine, byte-gleich |
| Ansichten (SVG) als eigene Pool-Aufträge je Teil und Sicht | ≈ 137 s | keine |
| Ansichten, Baugruppenbild und Viewer aus der BREP statt Neuaufbau, mit OCCT-Threads | 128 s | dokumentwirksam |
| SVG-Kanten nur einmal in Bézier umwandeln, ohne Probe-Export | ≈ 122 s | keine |
| STEP im Teil-Auftrag aus dem gerechneten Modell | 115 s | keine |
| SVG als Polylinie, Sehnenfehler 0,05 mm | 61 s | dokumentwirksam |
| Check: Netzprüfung parallel zu pytest, Schlüssel nur über die Prüffunktionen | Check −58 s | keine |
| 3MF-Netz nutzt die STL-Vernetzung mit | 40 s | keine |
| Quellen-Schlüssel per AST (ab 2026.12.6) | ≈ 130 s je Kommentaränderung | keine |
| OCCT-Threads per `parallel.occt_anteil` nach belegter Byte-Gleichheit | Modell 122 → 38 s | keine |
| Zwischenspeicher für das Baugruppenbild | ≈ 27 s | keine |

Exportwirksam, nur mit neuer Druckfreigabe: STEP oder STL aus der BREP, Loft-Dichte, STL-Toleranz.

Teileverzeichnis (Typst): Ansichten mit `image(a, width: 100%, height: 95mm, fit: "contain")` einbinden; nur `height` vergrößert flache Ansichten und schneidet sie ab.

## Check-Bausteine

Jede Prüfung liefert `Befund`-Listen; `melden` gibt aus, `exit_code` ist 1 bei mindestens einem Fehler. Gate-Modus (`uv run check --gate`, vor Druckfreigabe und Release) macht aus Hinweis bzw. Warnung einen Fehler, wo die Spalte das nennt.

| Baustein | Fehler | Warnung / Hinweis | Gate |
|---|---|---|---|
| `readme_paritaet(wurzel, gate)` | Überschriften-Anzahl/-Ebene, Kopfzeile (Version, Stand) ungleich | Hinweis: eine Readme fehlt | fehlende Readme = Fehler |
| `vorlagen_abgleich(kopie, standard)` | Datei fehlt, geändert, nicht im Manifest | Warnung: Standard neuer; gleiche Version, anderer Inhalt | – |
| `export_aktuell(stand, aktuell)` | kein Stand; `teile`, `platten` oder `viewer` veraltet oder fehlt (Meldung nennt welcher) | – | – |
| `git_stand(wurzel, gate)` | – | Hinweis: nicht committet | Fehler |
| `l_nummern_matrix(lastenheft, tests)` | L-Nummer ohne Test und ohne zulässige Prüfart | Hinweis: Test nennt unbekannte L-Nummer | – |
| `v_nummern(lastenheft, [params, platten])` | `V<n>` unter „Auslegungswerte“ ohne `# V<n>` in einer der Dateien oder umgekehrt | – | – |
| `zukaufteile(csv, params)` | Parameter fehlt oder kein Literal, „Maß“ ohne Zahl, Abweichung > 1e-6 | – | – |
| `bambu_version(druckbericht, installiert, gate)` | – | Warnung: Abweichung, Eintrag oder Druckbericht fehlt; Hinweis: Bambu nicht installiert | Abweichung/Fehlen = Fehler |
| `slices(wurzel)` | Datei in `docs/slices/*.md` ohne Feld `Ziel`, `Spec`, `Scope`, `Abnahme`, `Basis` oder `Status`; Status nicht `offen`, `in Arbeit`, `Review`, `fertig`; Abnahme ohne Befehl in Backticks; Basis ohne Hash; `fertig` ohne `Commit` mit Hash (7–40 Hex); Basis- oder Commit-Hash nicht im Git | Hinweis: keine Slices; kein Git (Hashes ungeprüft) | – |
| `phasen(wurzel)` | Dateien unter `export/3MF/`, aber keine Zeile „Freigabe Lastenheft und Entwurf“ mit Commit-Hash in `docs/entscheidungen.md` | – (ohne `export/3MF/` nichts) | – |
| `standard_stand(wurzel, standard)` | `docs/standard.txt` fehlt oder älter als `~/3D-Druck/VERSION` (Migration laut `MIGRATION.md` nötig) | Hinweis: Standard-Ordner fehlt | wie ohne Gate |

Regeln im Einzelnen:

- **Prüfart ohne Test** (`ohne_test_erlaubt`): Die Prüfart *beginnt* mit dem ganzen Wort „Druck“, „Sicht“ oder „Review“ bzw. „Druck-/Sichtprüfung“, „-probe“, „-kontrolle“ (Groß/Klein egal). Zulässig: „Druckprüfung“, „Druck: Messung mit Messschieber“, „Sichtprüfung“, „Review Fachgutachter Design“. Nicht zulässig: „Drucklage“ (kein Prüfverfahren), „Test am Modell; Druck: …“, „Messung am Druck“ – das Verfahren gehört an den Anfang.
- **Zukaufteile:** Spalte „Parameter“ (optional) nennt einen Namen in `params.py`, Spalte „Maß“ den Wert (erste Zahl, Dezimalkomma erlaubt). Der Parameterwert wird per `ast.literal_eval` gelesen, nie importiert; abgeleitete Ausdrücke (`A * 2`) gelten als fehlend. Zeilen ohne Parameter werden übersprungen, eine fehlende CSV ebenso. Trennzeichen `,` `;` Tab.
- **Slices:** je Datei Aufzählungszeilen `- **Feld:** Wert` (nicht leer); geprüft wird die erste Zeile je Feld. Hashes per `git cat-file -e <hash>^{commit}` im Projekt-Git.
- **Bambu-Version:** jede Angabe „Bambu-Studio-Version … x.y.z“ im Druckbericht wird feldweise numerisch mit `bambu.version(bambu.finden())` verglichen (`02.09.02.62` = `2.9.2.62`).

## API

| Modul | Inhalt |
|---|---|
| `cache` | `quellen_schluessel`, `teil_schluessel`, `platten_schluessel`, `zip_inhalt_schluessel`, `preset_schluessel`, `stand_schluessel`, `STAND_SCHLUESSEL`, `werkzeug_versionen`, `quell_dateien`, `Cache` (`holen`, `ablegen`, `nur_behalten`, `aufraeumen`, `stand_schreiben`, `stand_lesen`) |
| `deterministisch` | `release_datum(wurzel, ersatz=None)`, `freigabe_datum`, `zeitpunkt`, `unix_zeit`, `zip_schreiben`, `zip_normalisieren`, `step_zeitstempel`, `json_text`, `json_schreiben`, `runden`, `schreiben_wenn_anders` |
| `parallel` | `kerne`, `budget`, `aufteilen`, `geometrie_pool`, `step_pool`, `ausfuehren` → `Sammelfehler`, `step_export`, `occt_begrenzen` |
| `bambu` | `finden`, `version`, `profilordner`, `preset_kette`, `preset_flach`, `flach_schreiben`, `presets_hash`, `bauraum`, `anwendungs_kennung`, `PLATTEN_METADATEN`, `SLICE_PARALLEL`, `slicen`, `alle_slicen`, `slice_info_lesen`, `schaetzung`, `pruefen`, `SliceErgebnis` |
| `ansicht` | `svg_klasse`, `GEPRUEFT` |
| `anzeige` | `gewuenscht(argv=None)`, `oeffnen(datei, argv=None)`, `AUS_VARIABLE`, `STILL` |
| `laufzeit` | `Uhr` (`messen`, `hinzufuegen`, `teuerste`, `bericht`), `WARNGRENZE_S` |
| `pruefung` | `Befund`, `melden`, `exit_code`, `readme_paritaet`, `vorlagen_abgleich`, `manifest_schreiben`, `export_aktuell`, `git_stand`, `l_nummern_matrix`, `ohne_test_erlaubt`, `v_nummern`, `param_werte`, `zukaufteile`, `bambu_version`, `standard_stand`, `slices`, `SLICE_FELDER`, `SLICE_STATUS`, `phasen`, `FREIGABE_ENTWURF` |

`ersatz` in `release_datum` ist nur ein letzter Ausweg für Werkzeuge ohne Projektdokumente; Projekte übergeben ihn nicht.

## Beispiel

`export.py` (Auszug):

```python
from .toolchain import bambu, cache, deterministisch as det, parallel

c = cache.Cache(WURZEL)
quellen = cache.quellen_schluessel(WURZEL, "demo")
datum = det.release_datum(WURZEL)
with parallel.step_pool(parallel.budget(len(TEILE))) as pool:
    auftraege = {
        t: (parallel.step_export, (f"demo.teile.{t}", "modell", str(ziel(t)), t))
        for t in TEILE
        if not c.holen("step", t, cache.teil_schluessel(quellen, t))
    }
    parallel.ausfuehren(pool, auftraege)  # danach in den Cache ablegen
det.step_zeitstempel(EXPORT / "STEP" / "wuerfel.step", datum)
erg = bambu.alle_slicen(
    batch_3mf + einzel_ohne_platte + passproben,
    WURZEL / "build" / "slice",
    cache=c,
    vorschau_ordner=WURZEL / "build" / "vorschau",
)
c.stand_schreiben(cache.stand_schluessel(WURZEL, "demo"))
```

`check.py` (Auszug):

```python
from .toolchain import bambu, cache, pruefung as p

befunde = p.melden(p.readme_paritaet(WURZEL, gate=args.gate), "readme")
befunde += p.melden(
    p.vorlagen_abgleich(HIER / "toolchain", p.STANDARD / "_toolchain"), "toolchain"
)
befunde += p.melden(
    p.export_aktuell(
        cache.Cache(WURZEL).stand_lesen(), cache.stand_schluessel(WURZEL, "demo")
    ),
    "export",
)
matrix, b = p.l_nummern_matrix(WURZEL / "docs/lastenheft.md", WURZEL / "tests")
befunde += p.melden(b, "l-nummern")
befunde += p.melden(
    p.v_nummern(
        WURZEL / "docs/lastenheft.md", [HIER / "params.py", HIER / "platten.py"]
    ),
    "v-nummern",
)
befunde += p.melden(
    p.zukaufteile(WURZEL / "docs/zukaufteile.csv", HIER / "params.py"), "zukaufteile"
)
binary = bambu.finden()
befunde += p.melden(
    p.bambu_version(
        WURZEL / "docs/druckbericht.md",
        bambu.version(binary) if binary else None,
        gate=args.gate,
    ),
    "bambu-version",
)
befunde += p.melden(p.slices(WURZEL), "slices")
befunde += p.melden(p.phasen(WURZEL), "phasen")
befunde += p.melden(p.git_stand(WURZEL, gate=args.gate), "git")
raise SystemExit(p.exit_code(befunde))
```

## Prüfung der Vorlage

Vor jedem Commit im Standard, alles grün, `cwd` in einem Scratch-Ordner (nie im Standard- oder Projektordner, wegen `result.json`):

```bash
uv run --no-project --with pytest --with build123d \
  python -m pytest -q -p no:cacheprovider ~/3D-Druck/_toolchain/tests
uvx ruff check --no-cache --line-length 88 ~/3D-Druck/_toolchain
uvx ruff format --no-cache --check --line-length 88 ~/3D-Druck/_toolchain
# mypy: Symlink <scratch>/mypy/toolchain → ~/3D-Druck/_toolchain, cwd <scratch>/mypy
uv run --no-project --with mypy --with pytest --with build123d mypy --strict toolchain
(cd ~/3D-Druck/_toolchain && shasum -a 256 -c MANIFEST.sha256)
```

Tests mit `@pytest.mark.slicer` brauchen Bambu Studio und werden sonst übersprungen (`TOOLCHAIN_OHNE_SLICER=1` schaltet sie ab). Neue Version: ändern, Tests grün, `VERSION` erhöhen, Manifest neu schreiben (`pruefung.manifest_schreiben` oder `shasum -a 256`, `LC_ALL=C` sortiert, ohne `tests/` und ohne sich selbst), danach `__pycache__`, `.pytest_cache`, `.ruff_cache` entfernen, dann in die Projekte kopieren.
