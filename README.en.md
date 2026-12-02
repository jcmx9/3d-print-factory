# 3d-print-factory

Version 2026.12.1 · Updated 2026-12-02 · [Deutsch](README.md)

A standard that lets Claude Code develop 3D-printed parts as a team of specialised agents – from the requirements specification and an early draft in the viewer through design, structural analysis, materials and slicing to hand-over with a measuring plan. Every result is cross-checked by a fresh agent, every project is reproducible, and the experience from real prints feeds back into the standard's starting values.

The standard is written in German; Claude works with it in any language.

## What is included

| Path | Content |
|---|---|
| `CLAUDE.md` | Rules: roles, cross-checking, workflow, quality gates, file formats, versioning |
| `ANLEITUNG.md` | Where and how to start Claude Code |
| `_reference/` | Machine data (Bambu Lab P2S/P1S), FDM starting values, materials, post-processing, briefings per role, tools |
| `_toolchain/` | Python building blocks for build and checks: caching, Bambu Studio command line, parallelisation, byte-identical output, checks |
| `_viewer/` | Template for an offline 3D viewer as a single HTML file (three-cad-viewer) |
| `VERSION` | Version of the standard |

Every other folder in `~/3D-Druck/` is a project and is ignored by this repository.

## Requirements

- macOS (tested on Apple Silicon); the Bambu Studio paths are macOS paths
- [Claude Code](https://claude.com/claude-code)
- Git and [uv](https://docs.astral.sh/uv/)
- [Bambu Studio](https://bambulab.com/download/studio) for slicing, print time and weight (without Bambu Studio, figures are marked as estimates)
- Printer: Bambu Lab P2S with AMS 2 Pro (default) or P1S with AMS

Each project installs its own Python dependencies (build123d, ocp-tessellate, Typst, pytest …) via `uv`. Details: `_reference/werkzeuge.md`.

## Installation

```bash
git clone https://github.com/jcmx9/3d-print-factory.git ~/3D-Druck
git config --global user.name  "Your Name"   # if not set yet
git config --global user.email "you@example.org"
```

The folder must be called `~/3D-Druck`; the standard refers to this path.

## Usage

```bash
mkdir ~/3D-Druck/<project> && cd ~/3D-Druck/<project> && claude
```

Then state your wish in one sentence, e.g. "Design a wall holder for my headphones." Workflow and roles: `ANLEITUNG.md` and `CLAUDE.md`.

## Rebuild

Every project is a uv package. In the project folder:

```bash
uv sync --locked
uv run build
uv run check
```

## Update

```bash
cd ~/3D-Druck && git pull
```

Projects are not touched. The next time a session starts in a project, Claude compares the standard's version (`VERSION`) with the project's `docs/standard.txt`; if the standard is newer, it migrates the project and reviews it in full before continuing.

## Changing the standard

Improvements are made in a session in `~/3D-Druck/` (never from inside a project) and only after approval; rules: `CLAUDE.md`, "Continuous Improvement Process (CIP)". Contributions are welcome as an issue or pull request.

## Third-party sources and licences

- This standard: MIT, see `LICENSE`.
- `_viewer/three-cad-viewer.min.js` and `.css`: [three-cad-viewer](https://github.com/bernhard-42/three-cad-viewer), MIT (`_viewer/LICENSE.three-cad-viewer`), includes three.js (MIT) and others, listed in `_viewer/THIRD_PARTY_LICENSES.three-cad-viewer`.
- Bambu Studio, build123d, ocp-tessellate, Typst and other tools are not bundled; licences in `_reference/werkzeuge.md`.

## Version history

| Version | Date | Change |
|---|---|---|
| 2026.12.1 | 2026-12-02 | First public release: readmes, licence, user's Git identity instead of a fixed author |
| 2026.12.0 | 2026-12-02 | Cross-checking by fresh agents, target weighting and design values, measuring plan and learning loop, central toolchain, viewer with studio rendering, standard versioning with migration |
| 2026.11.0 | 2026-11-26 | First complete version of the standard |
