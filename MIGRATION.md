# Migrationshinweise

Was ein Projekt beim Wechsel auf eine neue Version des Standards tun muss (`CLAUDE.md`, „Continuous Improvement Process (CIP)“, „Standard-Update in Projekten“). Neueste Version oben. Liegen mehrere Versionen zwischen `docs/standard.txt` und `VERSION`, gelten alle Einträge dazwischen; ein späterer Eintrag ersetzt einen früheren, wo er dasselbe regelt.

## 2026.12.5

- Kopie `src/<paket>/toolchain/` auf `_toolchain/` 2026.12.8 aktualisieren; Ansichten (SVG) mit `ansicht.svg_klasse()` statt `ExportSVG` erzeugen und die Byte-Gleichheit der SVG einmal prüfen.
- Neue Regel „Subagenten“ im Kern: Slices setzt die Hauptsitzung selbst um; ein Reviewer je Gate-Übergang, Fachgutachter gebündelt, Budget S0/S1/S2 = 1/2/3. Nichts nachzuholen.
- `docs/standard.txt` auf `2026.12.5`, Commit. Keine Gates neu, kein Review.

## 2026.12.4

Schlanke Rollen- und Kontextarchitektur. Sofort:

1. Kopien `src/<paket>/toolchain/` auf `_toolchain/` 2026.12.7 und `src/<paket>/web/` auf `_viewer/` aktualisieren.
2. `uv run entwurf` öffnet jeden erzeugten Entwurfs-Viewer mit `anzeige.oeffnen`; Tests setzen `TOOLCHAIN_OHNE_BROWSER=1`.
3. `uv run check --gate` um `pruefung.slices` und `pruefung.phasen` ergänzen.
4. Projekt-`CLAUDE.md`: alte Rollennamen (Product Owner, Konstrukteur, Produktionsleiter, QS-Prüfer, Statiker …) durch Lead, Engineer, Fachgutachter (Modus) und Reviewer ersetzen; projekteigene Rollen als Fachmodus beschreiben.
5. Ab jetzt neue Arbeit als Slice in `docs/slices/NN-<name>.md`; bestehende Arbeit wird nicht nachträglich in Slices zerlegt.
6. `docs/standard.txt` auf `2026.12.4`, Commit.

Neu im Gate: `phasen` – Projekte mit Dateien unter `export/3MF/` brauchen in `docs/entscheidungen.md` eine Zeile „Freigabe Lastenheft und Entwurf“ mit Commit-Hash; fehlt sie, trägt der Lead die erteilte Freigabe mit Datum, Commit und Wortlaut nach oder legt sie dem Kunden als Entscheidungsbedarf vor. Sonst kein Review. Nachweisdateien behalten ihre Namen (`statik.md`, `werkstoff.md` …).

## 2026.12.3

- Kopie `src/<paket>/toolchain/` auf `_toolchain/` 2026.12.3 aktualisieren (Platten-Schlüssel ignoriert `CreationDate`/`ModificationDate` im 3MF-Inhalt: ein Release-Bump slict nicht mehr neu).
- `docs/standard.txt` auf `2026.12.3`, Commit. Keine Gates neu, kein Review.

## 2026.12.2 (gilt für alle Projekte vor 2026.12.2, auch ohne `docs/standard.txt`)

Sofort:

1. Laufende Aufgabe mit einem Commit abschließen (bei Projekten ohne Git: dem Kunden einmal vorlegen, ob jetzt `git init` und ein erster Commit erfolgen – Commits an Phasengrenzen sind Pflicht).
2. `~/3D-Druck/_toolchain/` (ohne `tests/`) nach `src/<paket>/toolchain/` und `~/3D-Druck/_viewer/` nach `src/<paket>/web/` unverändert kopieren; beide in `pyproject.toml` von ruff und mypy ausnehmen; `ocp-tessellate>=3.7,<3.8` festschreiben.
3. Build auf die Bausteine umstellen, mindestens: Zwischenspeicher (`cache`), Slicen (`bambu.slicen`, auch bei `--frisch` Wiederverwendung bei gleichem Platten-Schlüssel), Viewer (`erzeuge_viewer`). `uv run check` um `standard_stand`, `vorlagen_abgleich` und `export_aktuell` ergänzen.
4. Projektregeln, die der Freigabe von Lastenheft und Entwurf widersprechen (z. B. „ohne Rückfragen“), auf diese Ausnahme einschränken.
5. `docs/standard.txt` mit `2026.12.2` anlegen, `uv run check` grün, Commit.

Bei der nächsten inhaltlichen Änderung am Projekt (nicht sofort): Lastenheft um Zielgewichtung, Auslegungswerte (V-Nummern), begründete Sicherheitsklasse und Prüfarten im neuen Format ergänzen; Prüfprotokoll um Messplan, Befundliste und Kennzahlen; `docs/entscheidungen.md` als Register mit ID und Status.

Neu zu belegende Gates: keine; „Reproduzierbar“ (`uv run build --frisch`) wird erst zur nächsten Druckfreigabe belegt, nicht bei der Migration. Ein normaler `uv run build` genügt.

Review: kein volles Review. Nur bei S1 und S2 eine Gegenprüfung der vorhandenen Fachnachweise (Statik, Werkstoff, Anwendungssicherheit) durch frische Agenten in einem gebündelten Auftrag.
