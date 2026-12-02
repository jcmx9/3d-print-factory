# Anleitung – Arbeiten mit dem 3D-Druck-Standard

Diese Datei erklärt, wie und wo die `CLAUDE.md` in `~/3D-Druck/` genutzt wird.

## Was ist die CLAUDE.md?

Die `CLAUDE.md` ist der verbindliche Teamstandard für alle 3D-Druck-Projekte. Claude Code liest sie beim Start automatisch und arbeitet danach: Rollen, Ablauf, Ablagestruktur, Formate, Druckbarkeit, Qualitäts-Gates und Übergabe.

## Ablage

Aufbau von `~/3D-Druck/` und jedes Projektordners: `CLAUDE.md`, Abschnitt „Projektstruktur“. Was in `_reference/`, `_toolchain/` und `_viewer/` wofür gilt: `CLAUDE.md`, Abschnitt „Referenzdateien“.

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
3. Claude führt als Product Owner durch den Ablauf laut `CLAUDE.md`, Abschnitt „Ablauf“.
4. Früh im Ablauf erscheint ein Entwurf im Viewer (`build/entwurf/`); Lastenheft und Entwurf gibst du frei, erst danach wird gerechnet.
5. Nach dem Druck den Messplan abarbeiten und Rückmeldung geben (Messwert, „zu stramm“, Foto, Fehldruck); wie sie verarbeitet wird, steht in `CLAUDE.md`, Abschnitt „Phasen“.

## Projektspezifische Regeln

Braucht ein Projekt eigene Regeln, kommt eine zusätzliche `CLAUDE.md` in den Projektordner. Was dafür gilt, steht in der `CLAUDE.md` unter „Projektgrenzen“.

## Neuer Stand des Standards

Ändert sich der Standard (`VERSION`), bringt die nächste Sitzung in jedem Projekt dieses zuerst auf den neuen Stand und reviewt es vollständig; Regeln: `CLAUDE.md`, „Continuous Improvement Process (CIP)“.

## Den Standard ändern

Regeln dafür: `CLAUDE.md`, Abschnitt „Continuous Improvement Process (CIP)“.
