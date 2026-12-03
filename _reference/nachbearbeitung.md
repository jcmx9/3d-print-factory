# Nachbearbeitung – Standardschritte

Gilt für jedes gedruckte Teil. Abweichungen und zusätzliche Schritte stehen je Teil im Teileverzeichnis (Spalte „Nachbearbeitung“).

1. **Abkühlen** auf der Platte, bis die Platte handwarm ist; erst dann lösen (verhindert Verzug, besonders bei ASA, PC, PA).
2. **Brim und Stützen** entfernen; Reste nie an Passflächen stehen lassen.
3. **Elefantenfuß** an Passflächen entgraten, soweit keine Fase an der Bettkante konstruiert ist.
4. **Stehende Bohrungen** mit Bohrer oder Reibahle im Nennmaß von Hand aufreiben, wenn die Passprobe oder die Toleranzregel (`~/3D-Druck/_reference/fdm-regeln.md`, „Prozessstreuung und Messmittel“) das verlangt.
5. **Einschmelzeinsätze** mit Lötkolben setzen; Temperatur nach Angabe des Einsatzherstellers bzw. passend zum Material, senkrecht und ohne Druck einsinken lassen.
6. **Passung prüfen** mit dem realen Gegenstück; Ergebnis in das Prüfprotokoll übernehmen.
7. **Messplan abarbeiten** am ersten Vollteil (Abschnitt „Messplan und Erstmuster“).

Ergebnis und Auffälligkeiten (Fäden, Verzug, Schichtablösung) meldet der Kunde zurück; sie starten bei Bedarf einen Korrekturdurchlauf.

## Messplan und Erstmuster

Der Reviewer erstellt aus dem Lastenheft je L-Nummer mit Prüfart „Druck“ einen Prüfschritt; die Liste geht mit der Übergabe an den Kunden (abhakbare Prüfschritte laut `~/3D-Druck/_reference/methoden/lead.md`, „Übergabe an den Kunden“). Messmittel und ihre Unsicherheit: `~/3D-Druck/_reference/fdm-regeln.md`, „Prozessstreuung und Messmittel“.

| Feld | Inhalt |
|---|---|
| L-Nummer | Bezug ins Lastenheft und Prüfprotokoll |
| Messmittel | aus der Messmittel-Tabelle; bei Toleranz feiner als die Messung am Druckteil Grenzlehre oder Gegenstück (Gut/Schlecht) |
| Messstelle | Bildverweis ins Teileverzeichnis (Ansicht und Maßpfeil), nicht an der Bettkante, nicht an Naht oder Brimansatz |
| Richtung | XY oder Z in Drucklage |
| Anzahl Messpunkte | mindestens 3 je Maß, verteilt über die Länge oder den Umfang (Startwert); bei Bohrungen 2 Richtungen um 90° versetzt |
| Gut/Schlecht-Grenzen | Soll mit Ober- und Unterabmaß der L-Nummer; bei Lehren Gut- und Ausschussseite |
| Messwert | Feld für den Kunden, je Messpunkt |

- **Erstmusterprüfung:** Am ersten Vollteil werden alle Funktionsmaße nach Messplan geprüft, auch wenn eine Passprobe vorlag (Bestätigung laut `~/3D-Druck/_reference/fdm-regeln.md`, „Passprobe“). Weitere Teile derselben Spule und Einstellung nur stichprobenartig an den Funktionsmaßen.
- **Sichtprüfung** je Fläche nach ihrer Oberflächenklasse (`~/3D-Druck/_reference/fdm-regeln.md`, „Oberflächenklassen“).
- **Kräfte** mit Federwaage oder Kraftmesser, mindestens 3 Messungen (Startwert), Mittelwert und Spanne.
- **Rückmeldung** des Kunden je Prüfschritt: Datum (`JJJJ-MM-TT`), Projektversion, L-Nummer, Messwerte, Gut/Schlecht, Foto der Messung, Filament und Spule. Daraus füllt der Lead die Spalte „Ist Druck“ im Prüfprotokoll; Abweichungen starten einen Korrekturdurchlauf, Messwerte werden als kalibrierte Parameter übernommen.
