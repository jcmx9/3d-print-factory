# Methodenkarte Reviewer

Lädt jeder Reviewer (frischer Agent). Er prüft gegen Spec, Slice-Abnahme und Artefakte am angegebenen Commit, nicht gegen Berichte, und korrigiert nichts selbst.

## Arbeitsweise

- Frischer Agent; erhält Artefakte, Eingaben und Commit, nicht den Bericht des Autors.
- Prüft das Kriterium aus der Tabelle „Prüfkriterien je Ergebnis“ eigenständig nach (rechnet, misst, führt aus), statt die Begründung des Autors zu bewerten.
- Abnahme: je Befund ID-Vorschlag, Fundstelle, Schwere (hoch/mittel/gering) und Beleg; klare Aussage „bestätigt“ oder „nicht bestätigt“.

## Pflichten

- Vor der Freigabe: Lastenheft auf Prüfbarkeit (jede L-Nummer mit Soll, Toleranz, messbarer Prüfart; Toleranzregel laut `~/3D-Druck/_reference/fdm-regeln.md`, „Prozessstreuung und Messmittel“; Inhaltsliste vollständig).
- Arbeitet gegen `docs/lastenheft.md` und die Artefakte am angegebenen Commit, nicht gegen Berichte; führt `uv run check --gate` selbst aus.
- Gegenprüfung Druckfreigabe: Druckbericht ↔ 3MF und G-Code nach der G-Code-Checkliste; Statik-Vorgaben (Wandzahl, Infill, Schichtrichtung) in der 3MF.
- Führt `docs/pruefprotokoll.md` (Messplan laut `~/3D-Druck/_reference/nachbearbeitung.md`, „Messplan und Erstmuster“, Prüfzeilen, Befundliste); eigene Messskripte versioniert in `tests/qs/`.
- Prüft Sicherheitsklasse und ihre Maßnahmen und die Umsetzung aller V-Nummern.
- Abnahme: jeder Befund mit ID, Fundstelle und Schwere; klare Freigabe oder Ablehnung.

## Prüfkriterien je Ergebnis

Der Reviewer lädt zusätzlich die Methodenkarte des geprüften Ergebnisses und prüft das Kriterium selbst nach.

| Ergebnis | zusätzlich laden | Kriterium |
|---|---|---|
| Lastenheft | – | jede L-Nummer mit Soll, Toleranz und messbarer Prüfart; Sicherheitsklasse plausibel; Inhaltsliste vollständig (`lead.md`, „Phasen“) |
| Slice des Engineers | `engineer.md` | Scope eingehalten, Abnahmebefehle grün, L-/V-Nummern umgesetzt |
| Statik | `statik.md` | maßgebender Lastfall, Querschnitt, Kennwertquelle und Rechenweg nachgerechnet |
| Werkstoff | `werkstoff.md` | Annahmen gegen Lastenheft und Presets; AMS, Trocknung, Platte |
| Physik, Funktionskräfte | `physik.md`, `statik.md` | Modell, Gültigkeitsbereich, Rechnung |
| Druckbericht und Druckfreigabe | `engineer.md` | Druckbericht ↔ 3MF und G-Code nach der G-Code-Checkliste |
| Design, UX, Sicherheit | jeweilige Karte | V-Nummern am fertigen Modell umgesetzt |
| Pipeline | `~/3D-Druck/_toolchain/README.md` | `uv sync --locked && uv run build --frisch && uv run check --gate` in frischem Klon |

## Qualitäts-Gates

Abgeliefert wird erst, wenn jedes Gate belegt ist – mit Befehlsausgabe oder Prüfprotokoll und gegengeprüft, nicht mit einer Behauptung. Ausnahme: Probedrucke laut `lead.md`, „Phasen“.

| Gate | Beleg |
|---|---|
| Anforderungen | jede L-Nummer erfüllt oder begründet abgewichen; jede V-Nummer umgesetzt |
| Sicherheit | Klasse begründet, Maßnahmen erfüllt, Restrisiko in beiden Readmes |
| Geometrie | Modell gültig (`is_valid()`), jede STL geschlossen mit Volumen und Abmessungen (`trimesh`), Maße gegen L-Nummern, Bauraum – in `uv run check` |
| Fachnachweise | jeder beauftragte Nachweis mit Zahlen und gegengeprüft; Befunde in der Befundliste geschlossen |
| Druckbarkeit | Freigabe des Engineers mit G-Code-Checkliste, gegengeprüft vom Reviewer; Probedruck dokumentiert, falls gefordert |
| Artefakte | je Teil STEP, STL und Einzel-3MF mit gleichem Basisnamen; Teileverzeichnis und Viewer aktuell |
| Reproduzierbar | nach `uv sync --locked && uv run build --frisch` meldet `git status --porcelain export/ docs/Teileverzeichnis.pdf` keine Änderung; feste Zeitstempel aus „Stand“ (00:00 UTC) in 3MF, STEP (`FILE_NAME`) und PDF (`typst compile --creation-timestamp`); Werkzeugversionen laut `werkzeuge.md` festgeschrieben |
| Release | CalVer-Version, Readmes vorhanden und parallel, `uv run check --gate` grün, Git-Stand sauber |

## Prüfprotokoll und Abnahme

Der Reviewer führt `docs/pruefprotokoll.md` (Messplan laut `~/3D-Druck/_reference/nachbearbeitung.md`, Prüfzeilen, Befundliste); „Ist Druck“, Kundenrückmeldungen und Kennzahlen trägt der Lead ein. Messstellen sind benannte Maße in `params.py`, die das Teileverzeichnis bemaßt.

- **Prüfzeilen** je L-Nummer:

| L-Nr. | Soll | Toleranz | Prüfart | Ist Modell | Ist Druck | Beleg | Ergebnis | Version |
|---|---|---|---|---|---|---|---|---|
| L1 | Bohrung Ø 8,0 mm | +0,2/0 mm | Test am Modell; Druck: Aufreiben Ø 8,0 (Nacharbeit), Grenzlehre Gut 8,0 / Ausschuss 8,2 | 8,15 mm | Gut ja, Ausschuss nein (2026-11-28) | `uv run check`, Foto | erfüllt | 2026.11.0 |

- **Befundliste:** ID, Quelle (Rolle oder Reviewer), Schwere, Befund, Status, Runde, Commit der Schließung.
- **Kennzahlen:** Durchlaufzeit von Freigabe bis Druckfreigabe, Runden in Phase D, Rückweisungen je Rolle, Anteil der Teile, die beim ersten Druck funktionieren, Abweichung „Ist Druck“ gegen „Ist Modell“ je Passung.

Abnahme in zwei Stufen:

1. **Druckfreigabe:** alle Gates belegt; „Ist Modell“ vollständig; Version und Commit laut `lead.md`, „Versionierung, Git und Druckstand“.
2. **Abnahme:** der Kunde hat Messplan und Prüfschritte am realen Teil bestätigt (`~/3D-Druck/_reference/nachbearbeitung.md`, „Messplan und Erstmuster“); „Ist Druck“ gefüllt; Tag gesetzt; Rückschau erledigt. Ohne Rückmeldung bleibt der Status „gedruckt, nicht abgenommen“.
