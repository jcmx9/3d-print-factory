# Konstruktionsregeln für FDM — Startwerte

Erfahrungswerte für 0,4-mm-Düse und 0,2 mm Schichthöhe, keine Herstellerangaben. Sie sind Startwerte für die Parameter des Modells; endgültig entscheiden Passprobe, Messung am Druckteil und Fachgutachter Statik. Vom Kunden gemessene Werte ersetzen diese Tabelle im jeweiligen Projekt. Zahlen ohne Quellenangabe sind Annahmen. Preset-Werte werden nicht hier abgeschrieben, sondern über den genannten Schlüssel im Bambu-Studio-Preset nachgeschlagen (`~/3D-Druck/_reference/materialien.md`, „Kennwerte auslesen“).

## Fertigungsgenauigkeit

Grenze für Rechen- und Prüfauflösung (einzige Quelle der Prüfauflösung; angewendet in `~/3D-Druck/_reference/methoden/engineer.md`). Erfahrungswerte für 0,4-mm-Düse, Annahme bis zur Passprobe:

| Richtung | Genauigkeit |
|---|---|
| Z (Höhe) | Schichthöhe, Standard 0,2 mm |
| XY (Fläche) | ±0,1–0,2 mm |
| Kleinstes Merkmal | etwa eine Linienbreite, 0,4 mm |

**Merkmale an der Fertigungsgrenze** bekommen vor dem Vollteil einen Probedruck (`~/3D-Druck/_reference/methoden/lead.md`, „Phasen“ (Probedruck)). Startwerte (Annahme): Federzungen und freie Stege unter 4 Linienbreiten (etwa 1,6 mm); Stufen, Mulden und Rastnasen unter 5 Schichthöhen; Schichten, deren Fläche so klein ist, dass die Mindestschichtzeit des Presets (Schlüssel `slow_down_layer_time`) greift; Überhänge und Brücken über den Werten für Funktionsflächen.

### Prozessstreuung und Messmittel

Die Abweichung eines Druckmaßes hat zwei Anteile: einen systematischen Versatz (z. B. Bohrung zu klein), den die Passprobe findet und ein kalibrierter Parameter ausgleicht, und die Prozessstreuung von Druck zu Druck, die bleibt.

| Größe | Startwert (Annahme) |
|---|---|
| Prozessstreuung XY nach Kalibrierung (Streubreite) | 0,2 mm |
| Prozessstreuung XY ohne Kalibrierung (Streubreite) | 0,4 mm |
| Prozessstreuung Z (Streubreite) | eine Schichthöhe |

- **Toleranzregel:** Die Toleranzbreite einer Funktions-L-Nummer (Ober- minus Unterabmaß) ist mindestens doppelt so groß wie die Prozessstreuung. Ist sie kleiner, ist entweder eine Nacharbeit Teil der Prüfart (z. B. Bohrung mit Bohrer oder Reibahle im Nennmaß aufreiben, `~/3D-Druck/_reference/nachbearbeitung.md`) oder eine Passprobe Pflicht, und das Maß wird am Erstmuster bestätigt.
- **Prüfauflösung getrennt:** Die Modellprüfung am exakten B-Rep rechnet mit 0,01 mm (Maßtests in `~/3D-Druck/_reference/methoden/engineer.md`, „Parametrische Konstruktion mit build123d“). Die Messung am Druckteil erreicht etwa 0,05 mm (Annahme, Messschieber). Ein Messmittel taugt für eine Toleranz, wenn seine Unsicherheit höchstens etwa ein Zehntel der Toleranzbreite beträgt; feinere Toleranzen (am Druckteil etwa unter 0,5 mm) werden nicht gemessen, sondern mit Grenzlehre oder Gegenstück als Gut/Schlecht geprüft.

| Messmittel | Eignung | Typische Unsicherheit am Druckteil (Annahme) |
|---|---|---|
| Messschieber, Außenmessung | Außenmaße, Wanddicken, Höhen | ±0,05 mm |
| Messschieber, Innenschnäbel | Bohrungen und Schlitze ab etwa 10 mm | ±0,1 mm; darunter ungeeignet |
| Bügelmessschraube | Wanddicken, Stege, Stifte | ±0,02 mm |
| Bohrerschaft oder Lehrdorn als Grenzlehre | Bohrungen: Gutseite muss hinein, Ausschussseite nicht | Stufung des Satzes (Bohrer 0,1 mm, Lehrdorn 0,01 mm); Schaft selbst ±0,02 mm |
| Fühlerlehre | Spiel, Spalt, Verzug auf ebener Fläche | Stufung 0,05 mm, ±0,02 mm |
| Federwaage oder Kraftmesser | Schließ-, Rast-, Halte- und Klemmkraft | ±5 % vom Messbereichsendwert; Messbereich so wählen, dass der Sollwert in der oberen Hälfte liegt |
| Reales Gegenstück | Funktionsprüfung der Passung | Gut/Schlecht, keine Zahl |

## Allgemeintoleranz

Maße ohne eigene Toleranz in der L-Nummer gelten nach ISO 2768-1, Toleranzklasse **c** (grob):

| Nennmaß | 0,5–3 mm | über 3–6 mm | über 6–30 mm | über 30–120 mm | über 120–400 mm |
|---|---|---|---|---|---|
| Grenzabmaß | ±0,2 mm | ±0,3 mm | ±0,5 mm | ±0,8 mm | ±1,2 mm |

Funktionsmaße (Passungen, Gegenstücke) bekommen immer eine eigene Toleranz in der L-Nummer.

## Maße und Passungen

| Thema | Startwert |
|---|---|
| Schiebesitz, Spiel je Seite | 0,15–0,20 mm |
| Bewegliche Paarung, Spiel je Seite | 0,3–0,4 mm |
| Presssitz, Spiel je Seite | 0–0,05 mm |
| Stehende Bohrungen | fallen 0,1–0,2 mm zu klein aus; als Parameter korrigieren |
| Liegende Bohrungen | Tropfen- oder Dachform, sonst hängt der Scheitel durch |
| Elefantenfuß | Fase 0,4–0,5 mm × 45° an jeder Bettkante, die an ein Gegenstück stößt oder in eines eintaucht (Pflicht); an übrigen Bettkanten empfohlen. Die Passfläche selbst liegt nie in der ersten Schicht (`~/3D-Druck/_reference/methoden/engineer.md`, „Druckbarkeit und Plattenlayout“); die Fase hält den Wulst der ersten Schicht vom Gegenstück fern |

## Z-Maße

- **Vielfache der Schichthöhe:** Funktionsmaße in Z (in Drucklage) – Absätze, Stufen, Nutbreiten quer zur Schicht, Höhe von Rastnasen – werden als Vielfache der Schichthöhe gewählt, gezählt ab der Höhe der ersten Schicht (Preset-Schlüssel `initial_layer_print_height`, Schichthöhe `layer_height`). Ein Zwischenmaß rundet der Slicer auf die nächste Schicht; das Ergebnis ist dann nicht das Modellmaß.
- **Variable Schichthöhe** nur, wenn kein Z-Funktionsmaß in der betroffenen Zone liegt.
- **Erste Schicht als Passprobenbedingung:** Höhe der ersten Schicht und Elefantenfuß-Kompensation (Preset-Schlüssel `elefant_foot_compensation`) gehören zu den Bedingungen einer Passprobe (Abschnitt „Passprobe“). Ändert sich einer der Werte, gilt das kalibrierte Maß nicht mehr.
- **Z-Maße am Druckteil** werden an mindestens zwei Stellen gemessen, nicht an der Bettkante (Elefantenfuß).

## Verzug und Haftung

| Thema | Regel / Startwert |
|---|---|
| Bettreinigung | Vor jedem Funktionsdruck Platte mit warmem Wasser und Spülmittel reinigen und trocknen; Platte nur am Rand anfassen (Annahme: Fett ist die häufigste Ursache für Ablösen) |
| Ecken großer Flachteile | Ab etwa 100 mm Kantenlänge in der ersten Schicht Außenecken mit Radius ≥ 5 mm (Startwert); scharfe Ecken heben sich zuerst ab |
| Verzugsgefährdete Materialien | ASA, ABS, PC, PA ohne Kammerheizung: Brim je Objekt oder Mausohren an den Ecken, Verzugsprobe (`~/3D-Druck/_reference/materialien.md`) |
| Schwindmaß | Je Material als kalibrierter Parameter in `params.py` mit Herkunft (Startwert 0 %, ausgeglichen über das Modellmaß, nicht über den Preset-Schlüssel `filament_shrink` (sonst gilt der Wert für alle Teile der Platte und ist Abweichung im Druckbericht)); gemessen an der Passprobe oder am Erstmuster, sinnvoll erst ab Maßen über etwa 100 mm (Annahme) |
| PETG/PCTG auf Textured PEI | Haftet gut und löst sich nach dem Abkühlen durch Biegen der Platte; kein Trennmittel nötig (Annahme). Bei großen geschlossenen Aufstandsflächen dünn Klebestift als Trennmittel, damit beim Lösen keine PEI-Partikel ausreißen. Auf Smooth PEI immer Trennmittel (Annahme) |
| Lösen | Erst wenn die Platte handwarm ist (`~/3D-Druck/_reference/nachbearbeitung.md`) |

## Wände, Brücken, Überhänge

| Thema | Startwert |
|---|---|
| Mindestwand | 2 Linien, etwa 0,85 mm |
| Tragende Wand (mit Infill) | 3–4 Wandlinien je Seite (Slicer-Einstellung); Wandzahl wirkt stärker als Infill |
| Tragende, klemmende, schnappende Teile | Wandzahl ≥ 3 unabhängig von der Sicherheitsklasse. Das Preset setzt über `wall_loops` weniger (nachschlagen); die Erhöhung steht als Einstellung je Objekt in `platten.py` und als Abweichung im Druckbericht |
| Massive dünne Wand | Gerade Linienzahl über die gesamte Dicke, sonst Lückenfüllung. In Bambu Studio gemessen (0,4-mm-Düse, Außenlinie 0,42, Innenlinie 0,45, Schicht 0,2, klassische Wände): ohne Lückenfüllung bei 1,50–1,65 mm (4 Linien), 2,30–2,45 mm (6), 3,10–3,25 mm (8); Planmaße 1,6 / 2,4 / 3,2 mm. Dickere Wände bekommen Infill, dort ist das Maß frei |
| Überhang ohne Stütze | bis 45° zur Senkrechten |
| Überhang an Funktions- oder Sichtfläche | bis 35° zur Senkrechten (Startwert) |
| Brücken | bis etwa 20–30 mm |
| Brücken an Funktions- oder Sichtfläche | bis etwa 10 mm (Startwert); Unterseite einer Brücke ist nie Passfläche |
| Abstand zwischen Teilen auf der Platte | ≥ 5 mm (Annahme; mehr bei Brim) |
| Unterseiten | Fase statt Rundung |
| Greif- und Kontaktkanten | Radius ≥ 1 mm; am gedruckten Teil prüfen |
| Schrift | Strichbreite ≥ 0,5 mm, Tiefe oder Höhe ≥ 0,4 mm |
| Schriftlage | parallel zum Bett (oben oder unten); auf senkrechten Wänden nur mit Begründung und Spülbilanz, da jede Schicht einen Farbwechsel erzwingt |
| Schrift auf Griffflächen | bündig eingelegt, nicht erhaben |
| Bedientexte | serifenlos, Zeichenhöhe ≥ 5 mm (Startwert), Hell-Dunkel-Kontrast |

## Plattenlayout

Ziel: möglichst wenige Platten unter Wahrung der Zielgewichtung des Lastenhefts.

- **Anordnung:** Teile dicht mit Mindestabstand (Tabelle oben); ähnliche Höhen zusammen; lange Teile (über etwa 230 mm) diagonal; prüfen, ob Teilen oder Verschachteln eine Platte spart.
- **Ausfallrisiko:** Platten über etwa 8 h oder mit einem Teil über der Hälfte der Druckzeit nur mit Begründung (Startwert, Annahme).
- **Reihenfolge:** Proben und kritische Teile zuerst.
- **AMS-Belegung** über alle Platten gleich, damit zwischen den Platten keine Spule getauscht wird.
- **`--arrange`:** Bambu Studio darf einen Vorschlag liefern; die Positionen werden aus `Metadata/model_settings.config` ausgelesen und in `platten.py` festgeschrieben.
- **Gleichteile:** Was symmetrisch eingebaut werden kann, wird als ein und dasselbe Teil ausgeführt.
- **Mehrfarbdruck:** Jeder Wechsel spült. Minderung in dieser Reihenfolge: Farben schichtweise trennen → getrennte Teile → in Infill spülen → Spülvolumen senken.

## Oberflächenklassen

Jede Fläche eines Sichtteils bekommt im Lastenheft eine Klasse; ohne Angabe gilt C. Die Druckmaßnahmen stehen als Einstellung oder Modifizierer in `platten.py`; die Sichtprüfung am Druckteil steht im Messplan (`~/3D-Druck/_reference/nachbearbeitung.md`, „Messplan und Erstmuster“). Prüfabstände sind Annahmen.

| Klasse | Fläche | Druckmaßnahmen | Sichtprüfung |
|---|---|---|---|
| A | Sichtfläche, höchste Anforderung | Keine Z-Naht (`seam_position`, Naht auf C-Fläche legen); Ober- oder Unterseite festgelegt (Oberseite bei Bügeln, Bettseite für die Textur der Platte); keine Stützen, kein Brim; Überhang und Brücken nach den Werten für Sichtflächen; Bügeln (`ironing_type`) nur auf ebenen Oberseiten und nur mit Begründung; kein Fuzzy Skin außer als gewollte Gestaltung | Bei Tageslicht aus 0,5 m: keine Naht, keine Fäden, keine Pickel, keine Farbschlieren oder Spülreste, keine sichtbaren Lücken in der Oberseite |
| B | sichtbar, Nebenseite | Naht bevorzugt auf C-Flächen, sonst in eine Kante; Stützen nur mit Begründung | Aus 1 m: keine auffälligen Fehler; einzelne Fäden entfernt |
| C | verdeckt (Innenseite, Einbauseite) | keine besonderen; hier liegen Naht, Brim- und Stützenansätze | Nur funktional: keine losen Fäden, keine Grate an Pass- oder Kontaktflächen |

## Verbindungen

- **Gewinde gedruckt:** ab etwa M6 oder Steigung ≥ 1 mm, Achse senkrecht zum Bett. Immer mit Passprobe.
- **Kleinere Gewinde:** Einschmelzeinsatz (Bohrung nach Angabe des Einsatzherstellers, Wand um den Einsatz ≥ 2 mm) oder Mutterntasche.
- **Schnapphaken:** Biegung in der Schichtebene, also Haken liegend drucken; Wurzel verrunden. Zulässige Randdehnung (Annahme aus Literatur, vom Fachgutachter Statik zu belegen):

| Material | einmalige Montage | wiederholtes Schnappen |
|---|---|---|
| PLA | 2 % | 1 % |
| PETG/PCTG | 4 % | 2 % |

- **Klemmungen unter Dauerlast:** Kriechen einplanen; PLA verliert Vorspannung deutlich schneller als PETG oder ASA.
- **Verwechslungssicherheit:** Wo die Einbaulage eines Teils nicht eindeutig ist (verdreht, gespiegelt, vertauscht), macht die Geometrie sie eindeutig – unsymmetrische Bohrung, Nase und Nut, unterschiedliche Maße. Markierungen am Teil ersetzen das nicht (`~/3D-Druck/_reference/methoden/engineer.md`, „Passungen und Kräfte“). Gleichteile bleiben Gleichteile, wenn jede Lage richtig ist.

## Festigkeit und Wärme

- **Anisotropie:** Festigkeit quer zur Schicht mit 40–60 % der Längsfestigkeit ansetzen (Annahme aus Literatur, vom Fachgutachter Statik zu belegen). Zug und Biegung nie über die Schichtfuge führen.
- **Kerben:** Innenecken in der Lastzone verrunden.
- **Formbeständigkeit, Außeneinsatz, Trocknung:** siehe `~/3D-Druck/_reference/materialien.md` („Einsatzgrenzen“, „Trocknung“). Feuchtes Filament zeigt Fäden und Blasen und verliert Festigkeit.

## Lastfälle und Abminderungen

Der Fachgutachter Statik betrachtet für jedes tragende, klemmende, schnappende oder hebelnde Teil alle zutreffenden Lastfälle; ein nicht zutreffender Lastfall wird in `docs/statik.md` mit einem Satz ausgeschlossen.

| Lastfall | Inhalt |
|---|---|
| Gebrauch | maßgebende Nennlast aus dem Lastenheft, ungünstigste Richtung und Hebelarm |
| Montage | Anzugsmoment von Schrauben, Einpresskraft, Setzen von Einschmelzeinsätzen, Aufbiegen beim Einschnappen |
| Fall und Stoß | bei Handteilen Fall aus 1 m auf harten Boden (Annahme); Stoß gegen die schwächste Richtung (quer zur Schicht) |
| Wechsellast | Lastspielzahl über die Lebensdauer als L-Nummer (z. B. Öffnungen je Tag × Jahre) |
| Kälte | bei Außeneinsatz −20 °C (Annahme): spröderes Verhalten, Stoß bei Kälte betrachten; PLA hier nicht für Stoßlast |
| Dauerlast und Kriechen | Klemmung, Vorspannung, ständige Last; Verformung und Kraftverlust über die Zeit |

Abminderungen der zulässigen Spannung bzw. Dehnung (Startwerte, Annahme, vom Fachgutachter Statik mit Quelle zu belegen); sie wirken zusätzlich zur Anisotropie und zum Sicherheitsfaktor der Sicherheitsklasse (`~/3D-Druck/CLAUDE.md`, „Sicherheitsklassen“):

| Einfluss | Faktor (Startwert) |
|---|---|
| Dauerlast, PLA | 0,3 |
| Dauerlast, PETG/PCTG | 0,4 |
| Dauerlast, ASA/PC | 0,5 |
| Temperatur innerhalb 20 K unter `temperature_vitrification` | 0,5 und Kriechversuch (`~/3D-Druck/_reference/materialien.md`, „Einsatzgrenzen“) |
| Feuchte, PA | 0,6 |
| Feuchte, übrige Materialien | 0,9 |
| Wechsellast bis 10⁴ Lastspiele, zulässige Dehnung | 0,5 × statischer Wert |
| Wechsellast über 10⁴ Lastspiele, zulässige Dehnung | 0,3 × statischer Wert, Dauerversuch am Prüfteil |

**Belastungsprobe** (Pflicht ab S2, sonst wo der Fachgutachter Statik sie fordert):

- Prüflast 1,5–2 × Nennlast (Startwert), stoßfrei aufbringen.
- Bei Dauerlast Haltezeit 24 h (Startwert); Verformung vor und nach der Haltezeit messen und mit der zulässigen Verformung der L-Nummer vergleichen.
- Eigenes Prüfteil aus derselben Spule, Drucklage und Einstellung wie das Einbauteil; das Prüfteil wird nach der Probe nicht eingebaut (Vorschädigung).
- Ergebnis mit Datum, Last, Haltezeit und Messwert im Prüfprotokoll.

## Passprobe

Ergänzt die Passprobenregel in `~/3D-Druck/_reference/methoden/lead.md`, „Phasen“, und `~/3D-Druck/_reference/methoden/engineer.md`, „Passungen und Kräfte“.

- **Stufen:** 3–5 Stufen um den Startwert, Stufenabstand 0,05 mm (Startwert). Der Abstand liegt unter der Prozessstreuung; die Probe findet den systematischen Versatz. Bei knappem Ergebnis die nächstlockere Stufe wählen.
- **Gleiche Umgebung wie im Teil:** gleiche Wandzahl, gleiches Infill, Wanddicke um das Merkmal mindestens wie im Teil, gleiche Drucklage und Ausrichtung des Merkmals zum Bett, gleiche Höhe über der ersten Schicht, wenn das Merkmal dort liegt.
- **Gleiche Bedingungen:** gleiche Spule (gleiche Charge) und gleicher Trocknungszustand wie für das Teil; Feuchtetest vor dem Druck (`~/3D-Druck/_reference/materialien.md`, „Trocknung“); gleiches Preset, gleiche erste Schicht und Elefantenfuß-Kompensation (Abschnitt „Z-Maße“).
- **Herkunftszeile** des kalibrierten Parameters in `params.py`: Datum, Filament mit Hersteller, Sorte, Farbe und Charge oder Spulennummer, Drucklage, Preset-Namen, z. B. `# Passprobe 2026-11-26, Bambu PETG HF schwarz, Spule 3, liegend, Preset „Bambu PETG HF @BBL P2S 0.4 nozzle“`.
- **Bestätigung am ersten Vollteil:** Das kalibrierte Maß gilt erst, wenn es am Erstmuster bestätigt ist (`~/3D-Druck/_reference/nachbearbeitung.md`, „Messplan und Erstmuster“). Weicht das Vollteil ab (anderer Wärmehaushalt, andere Lage auf der Platte), gilt der Messwert am Vollteil.
