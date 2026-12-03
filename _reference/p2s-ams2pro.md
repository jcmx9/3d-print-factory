# Bambu Lab P2S und AMS 2 Pro — Maschinendaten

Stand der Prüfung: 2026-11-26 (Bambu Studio 02.09.02.62). Spalte „Beleg“: **Profil** = am lokalen Bambu-Studio-Profil abgelesen (`/Applications/BambuStudio.app/Contents/Resources/profiles/BBL/`), **Web** = nur aus Suchauszügen der Herstellerseiten, nicht direkt abgerufen.

Trägt ein Wert mit Beleg „Web“ oder „offen“ eine Entscheidung, prüft der Engineer ihn zuerst im lokalen Profil, dann per Websuche, und meldet ausdrücklich, wenn er ihn nicht bestätigen konnte. Die Bambu-Seiten verweigern automatische Abrufe häufig.

## Drucker

| Angabe | Wert | Beleg |
|---|---|---|
| Bauraum | 256 × 256 × 256 mm, keine Sperrfläche | Profil |
| Bauform | geschlossen, keine aktive Kammerheizung | Profil (Kammerheizung), Web (geschlossen) |
| Düsendurchmesser | 0,2 / 0,4 / 0,6 / 0,8 mm | Profil |
| Schichthöhe bei 0,4 mm | 0,08–0,28 mm | Profil |
| Druckplatte | Textured PEI als Standard; Cool Plate und 3D Effect Plate nicht unterstützt | Profil |
| Objektweiser Druck | Freiraum 32,5 mm bis zur Stange, Radius 72 mm | Profil |
| Düsentemperatur max. | 300 °C | Web |
| Betttemperatur max. | 110 °C | Web |
| Düse und Extruder | gehärteter Stahl | Web |

## AMS 2 Pro

| Angabe | Wert | Beleg |
|---|---|---|
| Slots | 4 | Web |
| Trocknung | bis 65 °C; während des Trocknens nicht drucken einplanen | Web |
| Nicht über das AMS | TPE, weiches oder generisches TPU, feuchtes PVA/BVOH | Web |
| „TPU for AMS“ | laut Hersteller unterstützt | Web, schwach belegt |
| Spulenmaße | Breite 50–68 mm, Durchmesser 197–202 mm; Pappspulen nur mit Adapter | Web |
| Faserverstärkte Filamente (CF/GF) | widersprüchlich: herstellereigene teils zugelassen, Fremdfabrikate abgeraten | offen |

Folgen für die Planung:

- Eine Düse: jeder Farb- oder Materialwechsel spült Material aus.
- Weiches TPU über die externe Spule einplanen, nicht über das AMS.
- Filamente je Platte und Materialmix: Regeln in `~/3D-Druck/_reference/methoden/engineer.md` („Druckverzeichnis (Batch-Druck)“) und `~/3D-Druck/_reference/materialien.md`.

## Slicen über die Kommandozeile

Binary: `/Applications/BambuStudio.app/Contents/MacOS/BambuStudio` (geprüft mit `--help`).

Vorhandene Optionen laut Hilfe: `--slice`, `--arrange`, `--orient`, `--export-3mf`, `--export-png`, `--load-settings`, `--load-filaments`, `--load-filament-ids`, `--outputdir`, `--allow-multicolor-oneplate`.

Grundform: die von `uv run build` erzeugte Projekt-3MF slicen (Plattenlayout und Einstellungen je Objekt bleiben erhalten):

```bash
BambuStudio --slice 0 \
  --outputdir build/slice --export-3mf <platte>.gcode.3mf \
  export/3MF/batch/<platte>.3mf
```

Notlösung, nur für schnelle Schätzungen ohne Projekt-3MF (ordnet neu an, verliert Einstellungen je Objekt; Ergebnis als „Schätzung“ kennzeichnen):

```bash
BambuStudio \
  --load-settings "maschine_flach.json;prozess_flach.json" \
  --load-filaments "filament_flach.json" \
  --arrange 1 --slice 0 \
  --export-3mf <name>.gcode.3mf --outputdir build/slice \
  export/STL/<teil1>.stl export/STL/<teil2>.stl
```

Bekannte Fallstricke (Belege aus Projekten sind historisch; maßgeblich ist der jeweilige Test in `~/3D-Druck/_toolchain/tests/`):

- **Preset-Vererbung:** Die Kommandozeile löst `inherits` nicht auf. Presets vorher flach zusammenführen (Eltern-Presets einlesen, Kind-Werte darüberlegen) und die flachen Dateien übergeben.
- **Preset-Namen** sind uneinheitlich; Muster und Fundort in `~/3D-Druck/_reference/materialien.md`.
- **`result.json`** entsteht im Arbeitsverzeichnis (`cwd`), auch bei `--help` – nicht im `--outputdir`. Regel: jeder Lauf bekommt einen eigenen Ordner `build/slice/<platte>/`, der zugleich `cwd` und `--outputdir` ist, dazu ein eigenes `--datadir`; nie aus dem Projekt-, Standard- oder App-Ordner aufrufen. Nur so laufen Platten parallel, ohne sich `result.json` zu überschreiben. `build/` und `result.json` stehen in `.gitignore`. Beleg: 2026-12-02, 02.09.02.62, Toolchain-Probe im Scratch-Ordner (`--help` und Slicer-Lauf schreiben `result.json` ins `cwd`); eine verirrte Datei liegt bereits in `/Applications/BambuStudio.app/Contents/MacOS/result.json`. Umgesetzt in `~/3D-Druck/_toolchain/bambu.py` (`slicen`).
- **Slicer-Lauf bestätigt** (Bambu Studio 02.09.02, Build nicht dokumentiert, arm64-macOS): `--slice 0 --export-3mf <ergebnis.3mf> <projekt.3mf>` läuft; Druckzeit (`prediction`, Sekunden), Gewicht (`weight`) und Warnungen stehen in `Metadata/slice_info.config` der Ergebnis-3MF.
- **Ladereihenfolge gilt nicht:** Die Objekte stehen in der 3MF nicht in der Reihenfolge, in der die STL übergeben wurden. Lage und Einstellungen über den Objektnamen zuordnen, nie über die Position in der Liste.
- **Einstellungen je Objekt:** als `<metadata key="…" value="…"/>` direkt unter `<object id="…">` in `Metadata/model_settings.config` (z. B. `wall_generator`, `brim_type`, `sparse_infill_density`); Modifizierer als `<part subtype="modifier_part">`.
- **Kollisionen** meldet erst der Slicer-Lauf („gcode path conflicts“, Exit-Code ungleich 0); die Fehlerausgabe der Kommandozeile lesen, nicht verwerfen.
- **Keine Warnung heißt nicht druckbar:** Freie Ringe und Flächen ohne Auflage werden ohne Warnung „gebrückt“. Im G-Code nach `Overhang wall` und `Bridge` auswerten.

Workarounds aus den Projekten (alle mit Bambu Studio 02.09.02.62; umgesetzt in `~/3D-Druck/_toolchain/`):

- **Kennung `Application = BambuStudio-<Version>`** im Modellkopf (`3D/3dmodel.model`) der Projekt-3MF. Ohne sie ignoriert Bambu Studio `Metadata/project_settings.config` und rechnet mit Werksvorgaben (PLA, Dichte 0). Beleg: Test1 `docs/entscheidungen.md` (2026-11-26). Umgekehrt: 3MF *ohne* `project_settings.config` mit fremder Kennung schreiben, sonst stürzt die Kommandozeile ab (JC1 `src/jc1/dreimf.py`, Kommentar zu `ANWENDUNG_FREMD`).
- **`filament_self_index` in `project_settings.config`:** je Filament-Variante (`filament_extruder_variant`) der 1-basierte Filamentindex. Fehlt er, bricht der Lauf mit Exit-Code 250 ab („can not find suitable filament_extruder_variant or filament_self_index“). Beleg: Toolchain-Probe 2026-12-02 (Würfel-3MF); Lösung aus Pillendose `src/pillendose/export.py` (`filament_self_index`, `filament_map`, `filament_map_mode`).
- **`<plate>` in `model_settings.config`** braucht `filament_map_mode`, `filament_maps`, `filament_volume_maps`, sonst Absturz nach dem Slicen. Beleg: Test1 `src/test1/dreimf.py` (Kommentar); `toolchain.bambu.PLATTEN_METADATEN`.
- **SIGSEGV bei `--export-3mf`** (Exit −11/139, danach blockiert ein macOS-Absturzdialog den nächsten Start): Test1 `docs/entscheidungen.md` (2026-11-26), dort vermutlich durch die fehlende Kennung verursacht. Mit Kennung, `filament_self_index` und Plattenmetadaten lief `--slice 0 --export-3mf` in der Toolchain-Probe 2026-12-02 ohne Absturz (0,5 s); Vase, JC1, Gridfinity und Pillendose nutzen diesen Weg im Build-Code.
- **Einstellungen je Objekt wie `sparse_infill_density = 100 %`** ließen die Kommandozeile abbrechen; plattenweit gesetzt wirken sie gleich. Beleg: Test1 `docs/entscheidungen.md` (2026-11-26).
- **`--export-png` nicht mit `--slice` kombinierbar:** Exit-Code 254, „should not set export_png with other actions together“. Beleg: Toolchain-Probe 2026-12-02; ebenso Vase `src/vase/bambu.py`, Gridfinity `export.py`. Das Plattenbild steckt ohnehin in der Ergebnis-3MF (`Metadata/plate_1.png`, `top_1.png`); ein eigener `--export-png 0`-Lauf nur, wenn ein größeres Bild gebraucht wird, dann mit eigenem `cwd`.
- **Hänger beim Start** in `name_tbb_thread_pool_threads_set_locale` (0 % CPU) in einem von fünf Läufen: Zeitlimit setzen, `stdin` schließen, einmal wiederholen. Beleg: Vase `src/vase/bambu.py` (`SLICE_WIEDERHOLUNGEN`, 2026-12-01).
- **Eigenes `--datadir` je Lauf:** keine Einstellungen und keine Sperren der laufenden GUI. Beleg: Vase `src/vase/bambu.py`.
- **Flache Presets für `--load-settings`** behalten `"from": "system"`, sonst „process not compatible with printer“. Beleg: JC1 `src/jc1/slicer.py` (`schreibe_flach`).
- **Wechsel und Spülmasse** stehen nicht in `slice_info.config`, sondern in `result.json` des Laufs: `sliced_plates[].filament_change_times`, Spülmasse = Σ (`total_used_g` − `main_used_g`). Beleg: JC1 `src/jc1/slicer.py`; Schlüssel in der Toolchain-Probe 2026-12-02 bestätigt.
- **Scarf Seam** erzeugt die Kommandozeile nicht. Beleg: JC1 `docs/druckbericht.md` (Gegenprobe am G-Code).
- **Ergebnis-3MF nicht byte-gleich:** Zwei Läufe auf dieselbe Projekt-3MF ergaben byte-gleichen G-Code (`plate_1.gcode`), aber verschiedene `.gcode.3mf` (Toolchain-Probe 2026-12-02, Würfel). Reproduzierbar muss deshalb die Projekt-3MF sein; das Slicer-Ergebnis wird über einen Schlüssel aus 3MF-Bytes, Bambu-Version, Preset-Dateien und Argumenten wiederverwendet (`toolchain.cache.platten_schluessel`).
