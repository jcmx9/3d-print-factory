# Anleitung – Arbeiten mit dem 3D-Druck-Standard

Diese Datei erklärt, wie und wo die `CLAUDE.md` in `~/3D-Druck/` genutzt wird.

## Was ist die CLAUDE.md?

Die `CLAUDE.md` ist der verbindliche Teamstandard für alle 3D-Druck-Projekte. Claude Code liest sie beim Start automatisch und arbeitet danach: Rollen, Ablauf, Ablagestruktur, Formate, Druckbarkeit, Qualitäts-Gates und Übergabe.

## Ablage

Aufbau eines Projektordners: `_reference/methoden/engineer.md`, „Projektstruktur“. Was wann geladen wird (Kern, Methodenkarten in `_reference/methoden/`, Referenzwissen, `_toolchain/`, `_viewer/`): `CLAUDE.md`, „Kontextschichten“.

## Wo Claude Code starten?

Claude Code lädt die `CLAUDE.md` aus dem Startordner **und aus allen übergeordneten Ordnern**. Daraus folgt:

| Vorhaben | Start in | Befehl |
|---|---|---|
| Neues Projekt anlegen | Projektordner (selbst anlegen) | `mkdir ~/3D-Druck/<projekt> && cd ~/3D-Druck/<projekt> && claude` |
| An einem Projekt arbeiten | Projektordner | `cd ~/3D-Druck/<projekt> && claude` |
| Standard selbst pflegen | `~/3D-Druck/` | `cd ~/3D-Druck && claude` |

Außerhalb von `~/3D-Druck/` gilt der Standard **nicht**.

## Typischer Ablauf

1. Claude Code im passenden Ordner starten (siehe oben).
2. Den Wunsch in einem Satz nennen, z. B. „Konstruiere einen Wandhalter für meine Kopfhörer.“
3. Claude führt als Lead durch den Ablauf (`CLAUDE.md`, „Ablauf“); Engineer, Fachgutachter und Reviewer arbeiten als Subagenten in kleinen Slices (`docs/slices/`), Entscheidungen bekommst du einzeln als „Entscheidungsbedarf“.
4. Früh im Ablauf öffnet sich ein Entwurf im Viewer (`build/entwurf/`); Lastenheft und Entwurf gibst du frei, erst danach wird gerechnet.
5. Nach dem Druck den Messplan abarbeiten und Rückmeldung geben (Messwert, „zu stramm“, Foto, Fehldruck); wie sie verarbeitet wird, steht in `_reference/methoden/lead.md`, „Phasen“.

## Projektspezifische Regeln

Braucht ein Projekt eigene Regeln, kommt eine zusätzliche `CLAUDE.md` in den Projektordner. Was dafür gilt, steht in der `CLAUDE.md` unter „Projektgrenzen“.

## Neuer Stand des Standards

Ändert sich der Standard (`VERSION`), setzt die nächste Sitzung in jedem Projekt zuerst die Hinweise aus `MIGRATION.md` um; Regeln: `CLAUDE.md`, „Continuous Improvement Process (CIP)“.

## Den Standard ändern

Regeln dafür: `CLAUDE.md`, Abschnitt „Continuous Improvement Process (CIP)“.
