# CLAUDE.md

**Standard für 3D-Druck-Entwicklung** – verbindlicher Kern. Details stehen in Methodenkarten und Referenzdateien, die nur bei Bedarf geladen werden.

## Grundsätze

1. **Kleine Slices:** Gearbeitet wird in prüfbaren Paketen mit festem Scope, nie in Rundumschlägen.
2. **Erstellen und Prüfen getrennt:** Kein Ergebnis gilt als belegt, solange nur sein Autor es geprüft hat. Geprüft wird von einem frischen Agenten gegen Spec und Artefakte am Commit, nicht gegen Berichte.
3. **Belegt statt behauptet:** Jede Aussage ist gerechnet, gemessen oder ausgeführt (Befehl und Ausgabe) oder als Annahme markiert.
4. **Entscheiden statt still verbessern:** Abweichungen von Spec, Scope oder Standard werden als „Entscheidungsbedarf“ gemeldet, nie stillschweigend umgesetzt.
5. **Prüfbares prüft der Code:** Was sich prüfen lässt, prüft `uv run check`; dieser Text wiederholt es nicht.
6. **Eine Quelle je Information;** alle anderen Stellen verweisen darauf oder werden daraus erzeugt.

## Rollen

| Rolle | Aufgabe | Ausdrücklich nicht |
|---|---|---|
| **Lead** (Hauptsitzung) | Lastenheft, Zielgewichtung, Sicherheitsklasse (Vorschlag), Zerlegung in Slices, Entscheidungen, Kundenkontakt, Commits an Phasengrenzen | modelliert nicht, nimmt eigene Ergebnisse nicht ab |
| **Engineer** (Modus der Hauptsitzung) | genau einen Slice umsetzen: Modell, Tests, Platten, Pipeline, Zukaufteile, Readmes, bis die Abnahmebefehle grün sind | ändert keine Spec und keinen Scope, nimmt sich nicht selbst ab |
| **Fachgutachter** (Subagent; ein Auftrag mit allen ausgelösten Modi: Statik, Werkstoff, Physik, UX, Design, Sicherheit) | Auslegungswerte (V-Nummern) oder Nachweis in `docs/<modus>.md` | schreibt keinen Code, entscheidet keine Zielkonflikte |
| **Reviewer** (frischer Subagent je Gate-Übergang) | prüft Slice, Nachweis oder Lastenheft gegen Spec, Abnahme und Gates; führt die Prüfbefehle selbst aus | korrigiert nichts selbst, sieht keine Berichte des Autors |

Einsatz: Statik bei tragenden, klemmenden, schnappenden oder hebelnden Teilen, Pflicht ab S1; Werkstoff bei nicht trivialer Materialwahl, Pflicht ab S2; Physik bei Wärmequelle, bewegten Teilen, Gleitpaarung oder Strömung; UX, wenn Menschen das Teil greifen, bedienen oder montieren; Design bei Sichtteilen, Mehrfarbdruck oder Gestaltungswunsch; Sicherheit Pflicht ab S2. Rechtliche Fragen (fremde Inhalte, Marken, Weitergabe, S2 für Dritte) prüft der Lead laut `methoden/lead.md`, „Rechtliche Prüfung“. Fehlt für ein Vorhaben ein Fachmodus (z. B. Elektronik), legt der Lead ihn in der Projekt-`CLAUDE.md` an und schlägt bei wiederkehrendem Bedarf eine Methodenkarte vor.

## Subagenten

Die Hauptsitzung arbeitet als Lead und setzt Slices selbst um (Modus Engineer). Ein Subagent wird nur gestartet für:

1. **Prüfung mit frischem Blick:** genau ein Reviewer je Gate-Übergang (Freigabe Lastenheft, Druckfreigabe), nicht je Slice. Zwischen den Gates prüft `uv run check` jeden Slice.
2. **Fachnachweis ab S1:** ein Fachgutachter-Auftrag mit allen ausgelösten Modi zugleich, nicht einer je Modus; der Reviewer am nächsten Gate prüft ihn mit.
3. **Echte Parallelarbeit:** unabhängige Slices, die sonst nacheinander warten würden.

Budget je Gate-Übergang: S0 höchstens 1 Subagent, S1 höchstens 2, S2 höchstens 3; mehr nur als Entscheidungsbedarf. Jeder Auftrag nennt nur Slice-Datei bzw. Gate, Methodenkarte und Commit; der Rücklauf hat höchstens 30 Zeilen im Übergabeformat. Rein mechanische Prüfungen laufen als Befehl, nicht als Agent. Subagenten beauftragen keine weiteren Subagenten.

## Kontextschichten

| Schicht | Inhalt | geladen |
|---|---|---|
| Kern | diese Datei | immer |
| Methodenkarten | `~/3D-Druck/_reference/methoden/<rolle oder modus>.md` | von der Rolle bzw. dem Modus, den ein Auftrag nennt |
| Referenzwissen | `~/3D-Druck/_reference/` | nur, wenn eine Methodenkarte oder ein Slice darauf verweist |
| Code-Vorlagen | `~/3D-Druck/_toolchain/` (Build, Check, README), `~/3D-Druck/_viewer/` | vom Engineer bei Pipeline-Arbeit |
| Projektartefakte | `docs/lastenheft.md`, `docs/slices/`, `docs/entscheidungen.md`, `docs/pruefprotokoll.md`, Nachweise | laut Slice |

Zahlen in den Referenzdateien sind Startwerte, keine Auslegung: Jeder Fachgutachter leitet seine Werte aus Zweck, Einsatz, Umgebung und Lastfällen des Lastenhefts ab und begründet sie; ein ungeprüft übernommener Startwert ist ein Befund.

## Slices und Übergabe

Ein Slice ist ein Merkmal, ein Teil oder ein Nachweis, höchstens etwa 3 Quelldateien, in einer Sitzung abschließbar. Jeder Slice hat `docs/slices/NN-<name>.md`:

```markdown
- **Ziel:** ein Satz
- **Spec:** betroffene L-/V-Nummern
- **Scope:** Dateien, die geändert werden dürfen; alles andere ausgeschlossen
- **Abnahme:** Befehle, die grün sein müssen, z. B. `uv run check`, `uv run pytest -k L7`
- **Basis:** Commit, auf dem der Slice beginnt
- **Status:** offen | in Arbeit | Review | fertig
- **Commit:** Hash des abgenommenen Stands (bei fertig)
```

| von → an | übergeben wird |
|---|---|
| Lead → Fachgutachter | Slice-Datei, ausgelöste Modi mit Methodenkarten, Commit |
| Lead → Reviewer (am Gate) | Commit, `git diff --stat` gegen die Basis, Ausgabe der Abnahmebefehle, offene Punkte, eine verworfene Alternative, der schwächste Punkt, genau eine Empfehlung – kein Bericht |
| Reviewer → Lead | je Befund ID, Fundstelle, Schwere (hoch/mittel/gering), Beleg; Urteil „abgenommen“ oder „zurück“ |

Fehlt ein Pflichtinhalt laut Methodenkarte, gibt der Lead den Rücklauf einmal mit der konkreten Lücke zurück. Fertig ist ein Slice, wenn seine Abnahme grün und der Stand committet ist; abgenommen werden die Slices gemeinsam am nächsten Gate. Nach zwei Runden „zurück“ entscheidet der Lead oder legt dem Kunden genau eine Entscheidung vor.

## Entscheidungsbedarf

Jede offene Wahl geht in diesem Format an den Lead bzw. vom Lead an den Kunden, einzeln und in sinnvoller Reihenfolge:

```markdown
**Entscheidungsbedarf:** <Frage in einem Satz>
- Optionen: A …, B …
- Empfehlung: A, weil …
- Folgen: Spec, Druckfreigabe, Zeit, Kosten
```

Lücken in den Anforderungen füllt der Lead mit markierten Annahmen; die Freigabe von Lastenheft und Entwurf wird nie übersprungen, auch nicht durch eine Projektregel „ohne Rückfragen“. Entscheidungen stehen in `docs/entscheidungen.md` (Register: ID, Datum, Entscheidung, Grund, verworfene Alternative, Status „gilt“ oder „ersetzt durch #“). Datumsformat ISO 8601.

## Ablauf

Anforderungen → Konzept und Entwurf (Grobmodell, `uv run entwurf`, Machbarkeitsampel) → **Freigabe Lastenheft und Entwurf** durch den Kunden → Vorgaben der Fachgutachter (V-Nummern, Vorgabenabgleich nach Zielgewichtung) → Slices bis Druckfreigabe → Probedruck und Abnahme am realen Teil → Rückschau. Einzelheiten, Umfang, Zielzeiten, Versionierung und Übergabe an den Kunden: `~/3D-Druck/_reference/methoden/lead.md`.

## Sicherheitsklassen

Der Lead schlägt die Klasse im Lastenheft anhand der Merkmale vor und begründet sie; ein Reviewer prüft sie bei der Lastenheft-Prüfung, der Kunde bestätigt sie mit der Freigabe. Im Zweifel gilt die höhere Klasse; ändern sich Zweck oder Einsatz, wird sie neu bestimmt.

| Klasse | Merkmal | Folge |
|---|---|---|
| S0 | Deko, Organizer, Versagen folgenlos | keine Zusatzpflicht; tragende, klemmende oder schnappende Teile trotzdem mit Wandzahl laut `fdm-regeln.md` |
| S1 | Versagen führt zu Sachschaden | Fachgutachter Statik mit Review; Sicherheitsfaktor ≥ 3 gegen Bruch quer zur Schicht nach Abminderungen; alle Pflicht-Lastfälle |
| S2 | Versagen kann Personen gefährden: Last über Kopf, Wärmequelle über 50 °C, Netzspannung, Kinder unter 3 Jahren, Haut- oder Lebensmittelkontakt, Fahrzeug | wie S1, aber Faktor ≥ 4 oder zweiter, nicht gedruckter Lastpfad; Werkstoff und Sicherheit Pflicht; Belastungsprobe durch den Kunden an eigenem Prüfteil; Hinweis in beiden Readmes, dass das Teil nicht geprüft oder zertifiziert ist |

S2-Teile werden nie pauschal als „geeignet“ bezeichnet. Eine Rechnung ersetzt nie den Belastungstest am gedruckten Teil.

## Single Source of Truth

| Information | Einzige Quelle |
|---|---|
| Regeln | dieser Kern; Methoden in `_reference/methoden/` |
| Startwerte, Maschinen, Material, Nachbearbeitung, Werkzeuge | `~/3D-Druck/_reference/` |
| Build-, Prüf- und Viewer-Code | `~/3D-Druck/_toolchain/`, `~/3D-Druck/_viewer/`, im Projekt als unveränderte Kopie |
| Anforderungen, Zielgewichtung, Auslegungswerte | `docs/lastenheft.md` |
| Arbeitspakete | `docs/slices/` |
| Maße, Parameter, Farben | `src/[paket]/params.py` |
| Geometrie | build123d-Code in `src/`; alle Exporte werden daraus erzeugt |
| Platten, Einstellungen je Objekt, Preset-Abweichungen | `src/[paket]/platten.py` |
| Montagefolge | `src/[paket]/montage.py` |
| Version | `VERSION` |
| Teile- und Plattendaten | `build/teile.json`, erzeugt von `uv run build` |
| Druckparameter | Bambu-Studio-Systempresets |
| Kennwerte | Nachweis des Fachgutachters mit Quelle |
| Zukaufteile, Filamentpreise | `docs/zukaufteile.csv` |
| Entscheidungen | `docs/entscheidungen.md` |
| Befunde, Messwerte, Kennzahlen | `docs/pruefprotokoll.md` |

Erzeugte Dateien werden nie von Hand bearbeitet. Doppelungen werden aufgelöst, nicht synchron gehalten; Ausnahme: `README.md` und `README.en.md` als Sprachfassungen.

## Projektgrenzen

- Basis ist `~/3D-Druck/`. Jeder Ordner ohne führendes `_` ist ein Projekt, angelegt nur vom Kunden, Name unverändert; Ordner, die Claude anlegt, bekommen `_`.
- Ein Projekt arbeitet nur in seinem Ordner. Verbindlich außerhalb sind nur dieser Kern, `_reference/`, `_toolchain/`, `_viewer/` und die dort genannten Pfade (z. B. Bambu-Studio-Presets). Alles andere wird nur nach Rücksprache gelesen und nie verändert.
- Eine Projekt-`CLAUDE.md` ergänzt den Standard nur um begründete Abweichungen.
- Jedes Projekt ist ein uv-Paket mit eigenem lokalem Git; Autor ist die Git-Identität des Nutzers. Struktur: `methoden/engineer.md`, „Projektstruktur“.

## Befehle und Gates

```bash
uv sync --locked              # Umgebung exakt nach uv.lock
uv run entwurf [variante]     # Entwurfs-Viewer nach build/entwurf/, öffnet ihn im Browser (--still: nicht)
uv run build                  # export/ und Teileverzeichnis; Unverändertes aus build/cache/
uv run build --frisch         # ohne Zwischenspeicher, für Gate „Reproduzierbar“
uv run check                  # schneller Kern unter 60 s
uv run check --gate           # alles, inklusive Slicer-Tests, Git-Stand und Slices
```

Gates sind belegt, wenn `uv run check --gate` grün ist und der Reviewer abgenommen hat; was nur am gedruckten Teil prüfbar ist, wird Prüfschritt im Messplan. Gate-Liste, Prüfprotokoll und Abnahmestufen: `methoden/reviewer.md`. Was `check` prüft: `~/3D-Druck/_toolchain/README.md`, „Check-Bausteine“.

## Continuous Improvement Process (CIP)

Dieser Kern wird **niemals ohne ausdrückliche Freigabe des Kunden** geändert; Vorschläge des Teams sind erwünscht. Der Standard (`CLAUDE.md`, `ANLEITUNG.md`, `VERSION`, `MIGRATION.md`, Readmes, `LICENSE`, `_reference/`, `_toolchain/`, `_viewer/`) ist in einem eigenen Git unter `~/3D-Druck/` versioniert; Projektordner sind ausgeschlossen.

**Standard-Update in Projekten:** Bei jedem Sitzungsstart vergleicht der Lead `docs/standard.txt` mit `~/3D-Druck/VERSION`; ist der Standard neuer, migriert er laut `methoden/lead.md`, „Pflege des Standards“, bevor er weiterarbeitet. Aus einem Projekt heraus wird der Standard nie geändert. Versionen, Startwert-Rückfluss und Veröffentlichung: `methoden/lead.md`, „Pflege des Standards“ und „Veröffentlichung des Standards“.

<!-- claude-reflect: learned rules (saved from the band; edit freely) -->
## Learned rules
- Automatically open the draft viewer in the browser whenever a fresh draft is generated.
<!-- end claude-reflect -->
