# Toolchain-Vorlage

Version 2026.12.1 · Teil des 3D-Druck-Standards (`~/3D-Druck/CLAUDE.md`)

## Zweck

Gemeinsame Bausteine für `uv run build` und `uv run check` aller Projekte: Zwischenspeicher, Slicen, Parallelität, Determinismus und Prüfungen. Diese Datei ist die einzige ausführliche Beschreibung dieser Regeln; `CLAUDE.md` verweist hierher. Bambu-Workarounds mit Belegen: `~/3D-Druck/_reference/p2s-ams2pro.md`, „Bekannte Fallstricke“. Projektinhalte (Teile, Platten, Teileverzeichnis) bleiben im Projekt.

## Kopierregel

- Ordner **ohne `tests/`** unverändert nach `src/<paket>/toolchain/` kopieren, `MANIFEST.sha256` eingeschlossen.
- Die Kopie wird nie bearbeitet. `pruefung.vorlagen_abgleich` meldet jede Abweichung vom Manifest als Fehler, eine neuere Version im Standard als Warnung „veraltet“.
- Im Projekt von ruff und mypy ausnehmen (geprüft wird die Vorlage, nicht die Kopie), z. B. `extend-exclude = ["src/<paket>/toolchain"]` bzw. `exclude`.
- Import relativ: `from .toolchain import bambu, cache, deterministisch, parallel, pruefung`.
- Laufzeit: Python ≥ 3.12, Standardbibliothek; `parallel.step_export` und `parallel.occt_begrenzen` brauchen build123d/OCP.

## Zwischenspeicher

Ablage `build/cache/<art>/<name>/<schlüssel[:16]>/`, gültig erst mit Marke `.fertig` (voller Schlüssel); `Cache.ablegen` schreibt atomar über einen Temp-Ordner und entfernt ältere Einträge desselben Namens. Schlüssel sind SHA-256 über Inhalte, nie über Dateidaten oder Zeitstempel.

| Schlüssel | Funktion | Eingang |
|---|---|---|
| Quellen | `quellen_schluessel` | alle Dateien in `src/<paket>/` (rekursiv, Toolchain-Kopie eingeschlossen) außer `platten.py`, `montage.py`, `web/`; `uv.lock`, `.python-version`, Werkzeugversionen (Python, build123d, OCP, ocp-tessellate, numpy) |
| Teil | `teil_schluessel` | Quellen-Schlüssel, Teilename, weitere Parameter |
| Platte (Slice-Lauf) | `platten_schluessel` | **Inhalt** der Projekt-3MF (sortierte Eintragsnamen und -inhalte, nicht die ZIP-Bytes), Bambu-Version, Preset-Hash (`preset_schluessel` über `preset_kette`), Kommandozeilen-Argumente |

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
| `standard_stand(wurzel, standard)` | `docs/standard.txt` fehlt oder älter als `~/3D-Druck/VERSION` (Migration und volles Review nötig) | Hinweis: Standard-Ordner fehlt | wie ohne Gate |

Regeln im Einzelnen:

- **Prüfart ohne Test** (`ohne_test_erlaubt`): Die Prüfart *beginnt* mit dem ganzen Wort „Druck“, „Sicht“ oder „Review“ bzw. „Druck-/Sichtprüfung“, „-probe“, „-kontrolle“ (Groß/Klein egal). Zulässig: „Druckprüfung“, „Druck: Messung mit Messschieber“, „Sichtprüfung“, „Review Produktdesigner“. Nicht zulässig: „Drucklage“ (kein Prüfverfahren), „Test am Modell; Druck: …“, „Messung am Druck“ – das Verfahren gehört an den Anfang.
- **Zukaufteile:** Spalte „Parameter“ (optional) nennt einen Namen in `params.py`, Spalte „Maß“ den Wert (erste Zahl, Dezimalkomma erlaubt). Der Parameterwert wird per `ast.literal_eval` gelesen, nie importiert; abgeleitete Ausdrücke (`A * 2`) gelten als fehlend. Zeilen ohne Parameter werden übersprungen, eine fehlende CSV ebenso. Trennzeichen `,` `;` Tab.
- **Bambu-Version:** jede Angabe „Bambu-Studio-Version … x.y.z“ im Druckbericht wird feldweise numerisch mit `bambu.version(bambu.finden())` verglichen (`02.09.02.62` = `2.9.2.62`).

## API

| Modul | Inhalt |
|---|---|
| `cache` | `quellen_schluessel`, `teil_schluessel`, `platten_schluessel`, `zip_inhalt_schluessel`, `preset_schluessel`, `stand_schluessel`, `STAND_SCHLUESSEL`, `werkzeug_versionen`, `quell_dateien`, `Cache` (`holen`, `ablegen`, `nur_behalten`, `aufraeumen`, `stand_schreiben`, `stand_lesen`) |
| `deterministisch` | `release_datum(wurzel, ersatz=None)`, `freigabe_datum`, `zeitpunkt`, `unix_zeit`, `zip_schreiben`, `zip_normalisieren`, `step_zeitstempel`, `json_text`, `json_schreiben`, `runden`, `schreiben_wenn_anders` |
| `parallel` | `kerne`, `budget`, `aufteilen`, `geometrie_pool`, `step_pool`, `ausfuehren` → `Sammelfehler`, `step_export`, `occt_begrenzen` |
| `bambu` | `finden`, `version`, `profilordner`, `preset_kette`, `preset_flach`, `flach_schreiben`, `presets_hash`, `bauraum`, `anwendungs_kennung`, `PLATTEN_METADATEN`, `SLICE_PARALLEL`, `slicen`, `alle_slicen`, `slice_info_lesen`, `schaetzung`, `pruefen`, `SliceErgebnis` |
| `pruefung` | `Befund`, `melden`, `exit_code`, `readme_paritaet`, `vorlagen_abgleich`, `manifest_schreiben`, `export_aktuell`, `git_stand`, `l_nummern_matrix`, `ohne_test_erlaubt`, `v_nummern`, `param_werte`, `zukaufteile`, `bambu_version`, `standard_stand` |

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
uvx mypy --strict <scratch>/toolchain   # Symlink toolchain → ~/3D-Druck/_toolchain
(cd ~/3D-Druck/_toolchain && shasum -a 256 -c MANIFEST.sha256)
```

Tests mit `@pytest.mark.slicer` brauchen Bambu Studio und werden sonst übersprungen (`TOOLCHAIN_OHNE_SLICER=1` schaltet sie ab). Neue Version: ändern, Tests grün, `VERSION` erhöhen, Manifest neu schreiben (`pruefung.manifest_schreiben` oder `shasum -a 256`, `LC_ALL=C` sortiert, ohne `tests/` und ohne sich selbst), danach `__pycache__`, `.pytest_cache`, `.ruff_cache` entfernen, dann in die Projekte kopieren.
