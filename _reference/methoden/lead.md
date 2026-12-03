# Methodenkarte Lead

Lädt der Lead (Hauptsitzung). Regeln des Kerns in `~/3D-Druck/CLAUDE.md` gelten vorrangig.

## Umfang

Die Qualitäts-Gates gelten immer. Der Umfang bestimmt nur, wer sie belegt.

| Umfang | Beispiel | Besetzung |
|---|---|---|
| Klein | Parameterwert, Beschriftung, README – nur bei S0; reine Auskunftsfragen beantwortet der Lead direkt | Engineer als Mini-Slice (eine Datei, Abnahme `uv run check`); Reviewer prüft als frischer Agent (`uv run check` und die betroffenen L-Nummern) |
| Mittel | neues Merkmal, andere Orientierung, anderes Material; jede Änderung ab S1 | Engineer, Reviewer und jeder ausgelöste Fachgutachter |
| Groß | neues Projekt, neue Baugruppe, neues Tragkonzept | voller Ablauf |

**Zielzeiten** (Kennzahl, kein Abbruch): S0 Entwurf spätestens 15 Minuten nach Projektstart und Druckfreigabe in derselben Sitzung; S1 und S2 Entwurf spätestens 30 Minuten nach Projektstart. Rechenläufe nutzen immer den Zwischenspeicher.

## Phasen

- **Anforderungen:** `docs/lastenheft.md` mit L1, L2, … (Soll, Toleranz, Quelle *Kunde* oder *Annahme*, Prüfart; die Prüfart beginnt mit dem Verfahren, z. B. „Test am Modell“, „Druck: Grenzlehre“, „Sichtprüfung“, „Review Fachgutachter Design“). Inhalt: Zweck, Maße und Gegenstücke, Lasten und Lastfälle (`fdm-regeln.md`, „Lastfälle und Abminderungen“), Umgebung, Optik und Farben, Sichtflächen mit Oberflächenklasse, Stückzahl, Montage, Nutzer und Bedienung (wer, wie oft, Einbaulage, Sicht- und Greifseite, Beschriftungstexte), Sicherheitsklasse. Dazu die **Zielgewichtung** des Projekts (Standard: Sicherheit → Funktion und Festigkeit → Bedienung → Optik → Druckzeit → Material und Kosten) und ein leerer Abschnitt **Auslegungswerte** für die V-Nummern. Lücken mit begründeten Annahmen füllen; nur fragen, was allein der Kunde wissen kann.
- **Konzept und Entwurf:** Der Lead entwirft Aufbau, Teileanzahl, Material und Fügeprinzip. Der Engineer legt bei neuem Projekt Gerüst und Git an. Der Engineer baut ein Grobmodell: Hauptmaße und Farben als Parameter, je Teil ein einfacher Körper (Außenform, Teilung, Fügeprinzip), das Gegenstück, sofern bekannt; ohne Verrundungen, Passungsspiel, Drucklage und Platten. Bei Sichtteilen gibt der Fachgutachter Design vorher Form und Farben vor. `uv run entwurf <variante>` erzeugt je Variante einen Viewer. Machbarkeitscheck als Ampel je Variante: Fachgutachter Werkstoff (Material), Engineer (Lage, Teilung, Platten), ab S1 Fachgutachter Statik (Größenordnung). Nachweise und Slicen gibt es noch nicht; das Grobmodell wird später ausgebaut, nicht neu geschrieben.
- **Freigabe:** Der Reviewer prüft das Lastenheft auf Prüfbarkeit. Danach legt der Lead Lastenheft, Entwurfs-Viewer und Ampel dem Kunden zur Freigabe vor; Annahmen sind hervorgehoben. Die Freigabe steht als Eintrag „Freigabe Lastenheft und Entwurf“ mit Variante, Commit-Hash und Wortlaut des Kunden in `docs/entscheidungen.md`. Erst danach beginnt Phase A.
- **Phase A – Vorgaben** in zwei Takten: A1 Fachgutachter Werkstoff (Material) und Engineer (Orientierung, Teilung, Fertigungsgrenzen, im Abschnitt „Vorgaben“ von `docs/druckbericht.md`); A2 auf dieser Basis die laut Kern, „Rollen“, ausgelösten Fachgutachter. Der Engineer legt `docs/zukaufteile.csv` an. Jede Vorgabe, die ein Maß oder eine Einstellung bestimmt, liefert die Rolle als Auslegungswert mit Wert, Toleranz und Quelle; der Lead trägt sie als V-Nummer ins Lastenheft ein.
- **Vorgabenabgleich:** Vor Phase B stellt der Lead alle V-Nummern gegeneinander (Parameter, Rolle, Wert, Konflikt, Auflösung nach Zielgewichtung) und hält Konflikte samt Entscheidung in `docs/entscheidungen.md` fest. Bei echten Zielkonflikten legen die betroffenen Rollen Vorschlag und Gegenvorschlag vor; der Lead entscheidet.
- **Phase B – Konstruktion:** genau ein Engineer als Schreiber der Konstruktionsdateien; er setzt auch die Plattenvorgaben in `platten.py` um. Ende: `uv run build` und `uv run check` grün, Commit.
- **Phase C – Nachweis und Gegenprüfung** (parallel; jede Rolle schreibt nur ihre Datei): Fachgutachter Statik, Reviewer und die Rollen der Umsetzungsabnahme arbeiten am exakten Modell, sobald es committet ist; der Engineer wertet die Slicer-Ergebnisse aus und schreibt den Druckbericht. Danach Gegenprüfung laut Tabelle „Prüfkriterien je Ergebnis“ (`methoden/reviewer.md`).
- **Phase D – Korrektur:** Befunde gehen als IDs der Befundliste an den Engineer; er schließt sie mit Commit-Hash. Nachgeprüft wird laut Auslösetabelle: Geometrie → Reviewer; Querschnitt oder Wand → Fachgutachter Statik; Material → Fachgutachter Statik und Fachgutachter Werkstoff; Lage, Platte, Farbe oder Einstellung → Engineer aktualisiert Druckbericht und Passprobe, Reviewer prüft nach (G-Code-Checkliste); Gleit-, Wärme- oder Kraftmaß → Fachgutachter Physik bzw. Fachgutachter Statik; Bedienmaß → Fachgutachter UX; Sichtfläche → Fachgutachter Design; bei S2 jede Geometrieänderung → Fachgutachter Sicherheit. Eine Runde ist offen, solange ein Befund der Schwere „hoch“ offen ist; nach zwei offenen Runden entscheidet der Lead oder legt dem Kunden genau eine Entscheidung vor.
- **Probedruck:** Bei Passung, Gewinde, Schnapper, Klemmung, Maß am realen Gegenstück oder einem Merkmal an der Fertigungsgrenze (`fdm-regeln.md`) entsteht vorab eine Probe (`passprobe_*`): nur die kritische Geometrie aus denselben Funktionen, höchstens etwa 30 Minuten, nach `fdm-regeln.md`, „Passprobe“. Freigegeben wird sie nach Gate „Geometrie“, geslicter 3MF und bestätigter Drucklage; der Kunde druckt sie parallel zu Phase C. Das Hauptteil wird erst nach dokumentiertem Ergebnis freigegeben.
- **Rückmeldung vom realen Teil:** Jede Rückmeldung (Messwert, „zu stramm“, Foto, Fehldruck) trägt der Lead sofort mit Datum und Version in die Spalte „Ist Druck“ bzw. die Befundliste ein. Messwerte werden kalibrierte Parameter mit Herkunft. Ein Fehldruck bekommt eine Ursache und einen Regelvorschlag für den Standard.
- **Rückschau:** Nach der Abnahme füllt der Lead die Kennzahlen im Prüfprotokoll und schreibt „Vorschläge für den Standard“ in `docs/entscheidungen.md` (Kennzahlen, kalibrierte Werte mit Bedingungen, Fehldrucke, Gegenprüfungsbefunde).

`docs/entscheidungen.md` ist ein Register, aufsteigend nach Datum: je Eintrag ID, Datum, Entscheidung, Grund, verworfene Alternative, Status („gilt“ oder „ersetzt durch #“). Reine Präzisierungen von Anforderungen stehen nur im Lastenheft.

## Versionierung, Git und Druckstand

- **CalVer** `JJJJ.M.Patch` ohne führende Null (PEP 440), z. B. `2026.11.0`; der Patch beginnt jeden Monat bei 0.
- **Einzige Quelle** ist `VERSION` (eine Zeile); `pyproject.toml` liest sie über hatchling. `bump-my-version` ist Entwicklungsabhängigkeit, ohne `current_version` in `pyproject.toml`, Aufruf mit `--current-version "$(cat VERSION)"`; Teil `release` mit `calver_format = "{YYYY}.{MM}"`, Teil `patch` numerisch. Es schreibt `VERSION` und die Kopfzeile beider Readmes einschließlich „Stand“ (`{now:%Y-%m-%d}`); dieses Datum ist die einzige Quelle aller festen Zeitstempel; vor der ersten README gilt das Freigabedatum aus `docs/entscheidungen.md`.
- **Git:** jedes Projekt hat ein eigenes, rein lokales Repository (kein Remote), angelegt vom Engineer; Autor ist die Git-Identität des Nutzers (`git config user.name` und `user.email`); fehlt sie, fragt der Lead einmal danach. Commits: Conventional Commits auf Englisch. Der Lead committet an jeder Phasengrenze (Freigabe, Ende Phase B, nach jeder Korrekturrunde); Prüfungen laufen nur gegen einen Commit. `export/` wird mitversioniert.
- **Druckstand:** Jedes Teil, das an den Drucker geht, gehört zu einer Version; Probedrucke zu einem Commit, der im Prüfprotokoll steht. Ablauf der Druckfreigabe:
  1. Alle Qualitäts-Gates außer „Release“ belegt.
  2. Der Engineer legt die Readmes an bzw. aktualisiert sie (mit Versionshistorie); `bump-my-version` (neuer Monat `release`, sonst `patch`).
  3. `uv sync --locked && uv run build --frisch`, danach `uv run check --gate`.
  4. Commit durch den Engineer; `git status --porcelain` leer.
  5. Nach der Abnahme durch den Kunden setzt der Lead den annotierten Tag `v<Version>`.

## Übergabe an den Kunden

Wenige Zeilen: was geliefert wurde, Version, Pfad der 3MF, Filament, Platten und Reihenfolge, Druckzeit, Verbrauch, ob zuerst ein Probedruck zu drucken ist. Dazu:

- Vorschaubilder je Teil (Teileverzeichnis), je Platte (`build/vorschau/<platte>.png` aus dem Slicer-Lauf) und der Baugruppe in Gebrauchslage (`build/vorschau/baugruppe.svg`, isometrisch aus build123d, mit Gegenstück, sofern modelliert); bei Sichtflächen der Klasse A die Naht-Lage – freigegeben wird nichts, was der Kunde nicht gesehen hat;
- der Pfad zum Viewer (`export/web/index.html`);
- Messplan und Prüfschritte als abhakbare Liste mit Rückmeldeformat laut `nachbearbeitung.md`.

Danach offene Punkte einzeln, je mit Empfehlung.

## Rechtliche Prüfung

Prüfregel, keine Rolle: Vor Weitergabe an Dritte, bei fremden Inhalten (Modelle, Schriften, Bilder), bei Nachbildung von Marken oder Designs und bei S2-Teilen für Dritte prüft der Lead Lizenz-, Marken- und Haftungsfragen und legt sie dem Kunden als Entscheidungsbedarf vor.

## Pflege des Standards

- **Standard-Update in Projekten:** Ist `~/3D-Druck/VERSION` neuer als `docs/standard.txt`, schließt der Lead die laufende Aufgabe mit einem Commit ab und setzt nur die Hinweise aus `~/3D-Druck/MIGRATION.md` um: genannte Änderungen, genannte Gates neu belegen, volles Review nur, wenn dort verlangt; danach Version in `docs/standard.txt`, Commit.
- **Rückfluss:** „Vorschläge für den Standard“ stehen in `docs/entscheidungen.md`. In einer Sitzung in `~/3D-Druck/` sammelt der Lead die Vorschläge aller Projekte; bestätigen zwei Projekte unabhängig einen Messwert oder eine Regel, wird der Startwert in `_reference/` mit Herkunft aktualisiert – nach Freigabe des Kunden.
- **Versionen:** Jede freigegebene Änderung, die Projekte betrifft, erhöht `VERSION`, bekommt den Tag `v<Version>` und einen Eintrag in `MIGRATION.md`; Änderungen nur an Pflege und Veröffentlichung nicht. Vorlagen werden erst nach abgeschlossener Prüfung verteilt, je Version einmal; Aufträge an laufende Projektsitzungen gehen nur zwischen zwei Aufgaben.

## Veröffentlichung des Standards

Öffentlich ist der Standard unter `github.com/jcmx9/3d-print-factory` ohne Entwicklungsverlauf. Gearbeitet wird lokal auf `main`. Je freigegebener Version entsteht auf dem Branch `public` genau ein Commit „3d-print-factory <Version>“ mit dem Stand von `main` (`git commit-tree` mit dem Baum von `main` und dem letzten `public`-Commit als Elternteil), Autor und Committer `jcmx9 <jcmx9@users.noreply.github.com>`; danach `git push origin public:main`. Veröffentlicht wird nur nach Freigabe durch den Kunden.
