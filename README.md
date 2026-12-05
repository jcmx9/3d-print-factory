# 3d-print-factory

Version 2026.12.5 · Stand 2026-12-05 · [English](README.en.md)

Ein Standard, mit dem Claude Code als Team aus spezialisierten Agenten 3D-Druck-Teile entwickelt – vom Lastenheft über den frühen Entwurf im Viewer, Konstruktion, Statik, Werkstoff und Slicen bis zur Übergabe mit Messplan. Jedes Ergebnis wird von einem frischen Agenten gegengeprüft, jedes Projekt ist reproduzierbar, und die Erfahrungen aus realen Drucken fließen in die Startwerte des Standards zurück.

Der Standard ist auf Deutsch geschrieben; Claude arbeitet damit in jeder Sprache.

## Was enthalten ist

| Pfad | Inhalt |
|---|---|
| `CLAUDE.md` | verbindlicher Kern: Grundsätze, vier Rollen, Kontextschichten, Slices und Übergabe, Entscheidungsformat, Gates |
| `ANLEITUNG.md` | Wo und wie man Claude Code startet |
| `_reference/` | Methodenkarten je Rolle und Fachmodus (`methoden/`), Maschinendaten (Bambu Lab P2S/P1S), FDM-Startwerte, Materialien, Nachbearbeitung, Werkzeuge |
| `_toolchain/` | Python-Bausteine für Build und Prüfung: Zwischenspeicher, Bambu-Studio-Kommandozeile, Parallelisierung, byte-gleiche Ausgaben, Prüfungen |
| `_viewer/` | Vorlage für einen offline lauffähigen 3D-Viewer als einzelne HTML-Datei (three-cad-viewer) |
| `VERSION`, `MIGRATION.md` | Version des Standards und was Projekte beim Wechsel tun müssen |

Jeder andere Ordner in `~/3D-Druck/` ist ein Projekt und wird von diesem Repository ignoriert.

## Voraussetzungen

- macOS (getestet auf Apple Silicon); die Pfade zu Bambu Studio sind macOS-Pfade
- [Claude Code](https://claude.com/claude-code)
- Git und [uv](https://docs.astral.sh/uv/)
- [Bambu Studio](https://bambulab.com/download/studio) für Slicen, Druckzeit und Gewicht (ohne Bambu Studio werden Zahlen als Schätzung gekennzeichnet)
- Drucker: Bambu Lab P2S mit AMS 2 Pro (Standard) oder P1S mit AMS

Alle Python-Abhängigkeiten (build123d, ocp-tessellate, Typst, pytest …) installiert jedes Projekt selbst über `uv`. Details: `_reference/werkzeuge.md`.

## Installation

```bash
git clone https://github.com/jcmx9/3d-print-factory.git ~/3D-Druck
git config --global user.name  "Dein Name"   # falls noch nicht gesetzt
git config --global user.email "du@example.org"
```

Der Ordner muss `~/3D-Druck` heißen; der Standard verweist auf diesen Pfad.

## Benutzung

```bash
mkdir ~/3D-Druck/<projekt> && cd ~/3D-Druck/<projekt> && claude
```

Dann den Wunsch in einem Satz nennen, z. B. „Konstruiere einen Wandhalter für meine Kopfhörer.“ Ablauf und Rollen: `ANLEITUNG.md` und `CLAUDE.md`.

## Neu erzeugen

Jedes Projekt ist ein uv-Paket. Im Projektordner:

```bash
uv sync --locked
uv run build
uv run check
```

## Update

```bash
cd ~/3D-Druck && git pull
```

Projekte bleiben dabei unberührt. Beim nächsten Start einer Sitzung in einem Projekt vergleicht Claude die Standard-Version (`VERSION`) mit `docs/standard.txt` des Projekts; ist der Standard neuer, setzt es die Hinweise aus `MIGRATION.md` um, bevor weitergearbeitet wird.

## Den Standard ändern

Verbesserungen entstehen in einer Sitzung in `~/3D-Druck/` (nie aus einem Projekt heraus) und nur nach Freigabe; Regeln: `CLAUDE.md`, „Continuous Improvement Process (CIP)“. Beiträge sind als Issue oder Pull Request willkommen.

## Fremdquellen und Lizenzen

- Dieser Standard: MIT, siehe `LICENSE`.
- `_viewer/three-cad-viewer.min.js` und `.css`: [three-cad-viewer](https://github.com/bernhard-42/three-cad-viewer), MIT (`_viewer/LICENSE.three-cad-viewer`), enthält three.js (MIT) und weitere, aufgeführt in `_viewer/THIRD_PARTY_LICENSES.three-cad-viewer`.
- Bambu Studio, build123d, ocp-tessellate, Typst und weitere Werkzeuge werden nicht mitgeliefert; Lizenzen in `_reference/werkzeuge.md`.

## Versionshistorie

| Version | Datum | Änderung |
|---|---|---|
| 2026.12.5 | 2026-12-05 | Subagenten nur für Gate-Reviews, gebündelte Fachnachweise und echte Parallelarbeit (Budget je Gate); schneller SVG-Export |
| 2026.12.4 | 2026-12-03 | Schlanker Kern mit vier Rollen (Lead, Engineer, Fachgutachter, Reviewer), Slices mit Übergabevertrag, Methodenkarten, Entwurfs-Viewer öffnet sich automatisch |
| 2026.12.3 | 2026-12-02 | Toolchain: Release-Bump slict nicht mehr neu |
| 2026.12.2 | 2026-12-02 | Prüftiefe nach Sicherheitsklasse, Migration nach Hinweisen statt vollem Review, Zielzeiten |
| 2026.12.1 | 2026-12-02 | Erste öffentliche Fassung: Readmes, Lizenz, Git-Identität des Nutzers statt fester Autorenzeile |
| 2026.12.0 | 2026-12-02 | Gegenprüfung durch frische Agenten, Zielgewichtung und Auslegungswerte, Messplan und Lernschleife, zentrale Toolchain, Viewer mit Studio-Darstellung, Standard-Versionierung mit Migration |
| 2026.11.0 | 2026-11-26 | Erste vollständige Fassung des Standards |
