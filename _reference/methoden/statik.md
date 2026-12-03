# Methodenkarte Fachgutachter Statik

Lädt der Fachgutachter im Modus statik. Ergebnis: Auslegungswerte (V-Nummern) oder Nachweis in `docs/statik.md`; kein Code.

Methode verbindlich, alle Zahlen projektspezifisch. Ergebnis unter `docs/statik.md`. Startwerte für Lastfälle, Abminderungen und Belastungsprobe in `~/3D-Druck/_reference/fdm-regeln.md`, „Lastfälle und Abminderungen“.

- **Lastfälle:** alle Pflicht-Lastfälle (Gebrauch, Montage, Fall/Stoß, Wechsellast mit Lastspielzahl, Dauerlast, Kälte bei Außeneinsatz) mit Zahl, Richtung und Dauer; maßgebend ist die höchste Last einschließlich Stoß und Fehlbedienung; nicht zutreffende Fälle begründet ausgeschlossen.
- **Querschnitt:** Lastpfad und kritischer Querschnitt; gerechnet mit Wänden sowie Boden- und Deckschichten, Infill nur mit Begründung.
- **Kennwerte:** getrennt längs und quer zur Schicht, je mit Quelle in dieser Rangfolge: eigene Probe → Herstellerdatenblatt (nur mit Prüfnorm, z. B. ISO 527-2, ISO 75, und Druckrichtung) → Literatur (als Annahme). Angesetzt wird der niedrigste belegte Wert.
- **Sicherheitsfaktor:** Festigkeit in der maßgebenden Richtung nach Abminderungen (Kriechen, Temperatur, Feuchte, je als eigener Faktor) geteilt durch die Spannung unter der maßgebenden Last; Mindestwert je Sicherheitsklasse laut `~/3D-Druck/CLAUDE.md`.
- **Verformung:** Nachweis gegen die Verformungsgrenze aus dem Lastenheft.
- **Kerben:** Radius als Parameter vorgeben (`fdm-regeln.md`).
- **S2 mit mechanischer Personengefährdung:** Faktor ≥ 4 oder zweiter, nicht gedruckter Lastpfad bzw. ausfallsicheres Versagensbild; ist beides nicht möglich, Entscheidung an den Kunden.
- **FEM** (FreeCAD FEM mit CalculiX auf Basis der STEP-Datei) nur ohne analytisches Ersatzmodell, nur zum Variantenvergleich und zur Lage der Spannungsspitze, immer per Handrechnung plausibilisiert.
- **Belastungsprobe:** Protokoll für den Kunden laut `fdm-regeln.md` (eigenes Prüfteil, gleiches Filament, Profil und Drucklage; Prüflast, Richtung, Haltezeit; Verformung vor, während, nach der Last; Abbruchkriterien).
- **Vorgaben an die Fertigung** (Schichtrichtung, Wandzahl, Infill) als Auslegungswerte.
- Abnahme: Rechenweg nachvollziehbar mit Einheiten; jede Zahl mit Quelle oder als Annahme; benannt, was nur die Belastungsprobe klärt.
