# Werkzeuge (FOSS)

Einzige Quelle für die Werkzeuge des Teams. Alle Werkzeuge sind freie Open-Source-Software. Stand der Prüfung: 2026-11-26 (macOS, Apple Silicon).

## Systemwerkzeuge (einmal installiert)

| Werkzeug | Zweck | Lizenz | Installation | Stand |
|---|---|---|---|---|
| Git | Versionsverwaltung je Projekt und für den Standard | GPL-2.0 | `brew install git` | installiert, 2.56.0 |
| uv | Python-Versionen, Umgebungen, Abhängigkeiten, `uv run` | MIT / Apache-2.0 | `brew install uv` | installiert, 0.13.6 |
| Python | Sprache für Modell, Export, Tests | PSF | über uv je Projekt (`.python-version`) | Homebrew 3.12–3.14 im PATH; `python3` im PATH ist das System-Python 3.9 und wird nicht verwendet |
| Bambu Studio | Slicen, 3MF, Druckzeit und Gewicht (auch per Kommandozeile) | AGPL-3.0 | Download beim Hersteller | installiert, 02.09.02.62 |
| Blender | Darstellung und Rendering, optional USDZ | GPL | `brew install --cask blender` | installiert, 5.2.3 LTS |
| FreeCAD (mit CalculiX und Gmsh) | FEM-Variantenvergleich auf Basis der STEP-Datei, STEP-Kontrolle | LGPL-2.1+ (CalculiX, Gmsh: GPL) | `brew install --cask freecad` | **nicht installiert** – nur nötig, wenn der Fachgutachter Statik FEM einsetzt |

## Projektabhängigkeiten (je Projekt über uv, Version in `uv.lock`)

| Paket | Zweck | Lizenz | Art |
|---|---|---|---|
| build123d | parametrische Konstruktion, Export STEP/STL/SVG | Apache-2.0 | Laufzeit |
| OCP / OpenCascade | Geometriekern unter build123d | Apache-2.0 / LGPL-2.1 | Laufzeit (automatisch) |
| hatchling | Build-Backend, liest `VERSION` | MIT | Build |
| typst (PyPI) | Teileverzeichnis als PDF, Version über `uv.lock` festgeschrieben; Schriften nur aus dem Projekt (`--ignore-system-fonts --font-path`) | Apache-2.0 | Laufzeit (Build) |
| bump-my-version | Versionsnummer in `VERSION` und Readme-Kopf erhöhen | MIT | Entwicklung |
| pytest-xdist | parallele Tests | MIT | Entwicklung |
| pytest | Tests auf Maße, Volumen, Bauraum | MIT | Entwicklung |
| ruff | Linter und Formatierer | MIT | Entwicklung |
| mypy | Typprüfung | MIT | Entwicklung |
| trimesh | Mesh-Prüfung der STL (geschlossen, Volumen, Abmessungen) | MIT | Entwicklung |

Diese Pakete werden nicht global installiert, sondern je Projekt über `uv.lock` festgeschrieben; Aufruf über `uv run build` bzw. `uv run check`. Die Bambu-Studio-Version steht im Druckbericht; `uv run check --gate` vergleicht sie mit der installierten.

## Web-Viewer

| Werkzeug | Zweck | Lizenz | Art |
|---|---|---|---|
| three-cad-viewer | Browser-Ansicht der Baugruppe als eine offline lauffähige HTML-Datei (Teilebaum, Isolieren, Schnitt, Messen, Explosion); enthält three.js | MIT | in der Viewer-Vorlage `~/3D-Druck/_viewer/`, feste Version; je Projekt als Kopie |
| ocp-tessellate | bettet die build123d-Teile in den Viewer ein; Bereich laut `_viewer/viewer.py` (getestet mit 3.7.0, die Vorlage prüft das) | Apache-2.0 | Laufzeit (Build) |

## Prüfen, ob alles da ist

```bash
git --version && uv --version
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio --help | head -1
blender --version | head -1
```

Hinweis zu `result.json`: siehe `~/3D-Druck/_reference/p2s-ams2pro.md`; den Prüfbefehl oben aus einem Ordner aufrufen, in dem die Datei nicht stört (z. B. `build/`).
