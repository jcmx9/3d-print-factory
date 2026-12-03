# Materialien – Freigabestufen, Einsatzgrenzen, Kennwertquellen

Zahlenwerte (Temperaturen, Lüfter, Retraction, Trocknung, Formbeständigkeit) stehen **nur** in den Bambu-Studio-Systempresets und werden dort ausgelesen, nicht hier abgeschrieben (Single Source of Truth). Ausnahme: Abschnitt „Trocknung“ zitiert zwei Preset-Einträge als Beleg für eine offene Frage, nicht als Arbeitswert.

## Kennwerte auslesen

Presets: `/Applications/BambuStudio.app/Contents/Resources/profiles/BBL/filament/`. Maßgeblich ist das Preset `<Material> @BBL P2S` bzw. `<Material> @BBL P2S 0.4 nozzle` – den exakten Namen im Ordner nachschlagen, nicht raten. Presets erben über `inherits` von `@base`-Dateien; Werte daher immer mit Vererbung auflösen (Kind über Eltern legen).

| Kennwert | Schlüssel im Preset |
|---|---|
| Düsentemperatur | `nozzle_temperature` |
| Betttemperatur Textured PEI | `textured_plate_temp` |
| Formbeständigkeit (Erweichung) | `temperature_vitrification` |
| Trocknung im AMS | `filament_dev_ams_drying_temperature`, `filament_dev_ams_drying_time` – Listen mit mehreren Werten; welcher Index für das AMS 2 Pro gilt, ist **offen** (Indiz unter „Trocknung“) |
| Dichte | `filament_density` |
| Vorgesehene Kammertemperatur | `chamber_temperatures` |

Fremdfilament: Generic-Preset des Materials, abweichende Werte aus dem Datenblatt des Herstellers. Jede Abweichung vom Preset steht mit Grund und Quelle in `docs/druckbericht.md`. Werte ohne Quelle gelten als Annahme.

## Freigabestufen

| Stufe | Materialien | Bedingung |
|---|---|---|
| Standard | PLA, PETG/PCTG | keine |
| Mit Begründung | ASA (statt ABS), PC, TPU | Begründung in `docs/werkstoff.md` |
| Nur nach Kundenfreigabe | PA, faserverstärkte Filamente (CF/GF) | ausdrückliche Freigabe; Düse und AMS-Tauglichkeit belegt |
| Nur auf ausdrücklichen Wunsch | ABS | ASA ist gleichwertig und UV-beständig |

Begründung: Der P2S hat keine Kammerheizung (`~/3D-Druck/_reference/p2s-ams2pro.md`), die Presets für ABS, ASA, PC und PA sehen aber eine beheizte Kammer vor (`chamber_temperatures`). Große, flächige Teile aus diesen Materialien neigen zu Verzug: Brim und eine Verzugsprobe einplanen.

Haftung: PETG/PCTG haftet auf Textured PEI stark; ohne Trennmittel können sich bei großen Aufstandsflächen PEI-Partikel lösen. Trennmittel, Bettreinigung und Lösen regelt `~/3D-Druck/_reference/fdm-regeln.md`, „Verzug und Haftung“.

## Einsatzgrenzen

- **Wärme:** Maßgebend ist die höchste Einsatztemperatur (Lastenheft) gegen `temperature_vitrification` des verwendeten Presets:
  - unbelastetes Teil: mindestens 10 K darunter;
  - belastetes oder geklemmtes Teil (Last, Vorspannung, Schnapper unter Spannung): mindestens 20 K darunter, oder ein Kriechversuch bei Einsatztemperatur belegt die Eignung (Abminderung in `~/3D-Druck/_reference/fdm-regeln.md`, „Lastfälle und Abminderungen“);
  - Elastomere (TPU) sind ausgenommen, weil `temperature_vitrification` dort keine Gebrauchsgrenze beschreibt; die Grenze kommt aus dem Datenblatt des Herstellers.
- **PLA und PETG/PCTG** nicht im Auto-Innenraum, nicht auf der sonnigen Fensterbank und nicht in der Spülmaschine (Tabelle unten).
- **Außeneinsatz:** ASA; PETG/PCTG nur beschattet und unbelastet; kein PLA (UV, Wärme, Kälte; Tabelle unten).
- **Materialmix im Verbund:** Batch-Platten bündeln nur gleiches Material (`~/3D-Druck/_reference/methoden/engineer.md`, „Druckverzeichnis (Batch-Druck)“). Verschiedene Materialien in einem Teil oder als Stützschnittstelle nur innerhalb einer Gruppe – A: PLA; B: PETG/PCTG; C: ASA/ABS/PC. TPU, PA und faserverstärkte Filamente werden nicht gemischt.
- **TPU:** AMS-Einschränkungen laut `~/3D-Druck/_reference/p2s-ams2pro.md`.

Typische Umgebungen. Die Temperaturen sind Annahmen; liegt ein Messwert vor, gilt er. Die Materialzuordnung folgt der Wärmeregel oben mit den Preset-Werten (Stand Bambu Studio 02.09.02) und ist bei anderem Preset neu zu prüfen.

| Umgebung | Temperatur (Annahme) | geeignet | nicht geeignet |
|---|---|---|---|
| Wohnraum | 15–30 °C | alle Standardmaterialien unbelastet; belastet PETG/PCTG, ASA, PC | PLA unter Dauerlast ohne Kriechversuch |
| Fensterbank mit Sonne | bis 60 °C | ASA, PC | PLA, PETG/PCTG |
| Auto-Innenraum Sommer | 60–80 °C, Armaturenbrett und Hutablage höher | PC und ASA nur unbelastet und außerhalb direkter Sonne; sonst Kriechversuch bei Einsatztemperatur | PLA, PETG/PCTG |
| Spülmaschine | bis 75 °C, heißes Wasser und Reiniger | keines ohne eigenen Nachweis | PLA, PETG/PCTG, ASA |
| Außen | −20 bis 60 °C an der Oberfläche in Sonne, UV, Feuchte | ASA; PETG/PCTG nur beschattet und unbelastet | PLA |

## Lüftung

ASA, ABS, PC und PA setzen beim Druck deutlich mehr Partikel und flüchtige Stoffe frei als PLA. Diese Materialien nur in einem gelüfteten Raum drucken, nicht in Wohn- oder Schlafräumen; die Haube erst nach dem Abkühlen öffnen. Die Lüftungsvorgabe steht mit dem Material im Druckbericht.

## Trocknung

PETG, TPU, ASA, ABS, PC und PA vor Funktionsteilen trocknen; Werte aus dem Preset. Ob die AMS-Trocknung (Grenze laut `~/3D-Druck/_reference/p2s-ams2pro.md`) für ein Material ausreicht, ist je Material gegen das Preset zu prüfen. PA, PC, PVA und TPU nicht offen im AMS lagern. Trocknung und Dauer stehen im Druckbericht.

**Feuchtetest** vor jedem Funktions- und Passprobendruck, Ergebnis im Druckbericht. Jedes positive Zeichen heißt: trocknen und erneut testen.

| Prüfung | Zeichen für Feuchte |
|---|---|
| Hören beim Extrudieren (Spülen oder Testlinie) | Knistern, Knacken, Dampf an der Düse |
| Testdruck | Fäden, Blasen, raue oder matte Oberfläche bei sonst glänzendem Material |
| Wiegen vor und nach dem Trocknen | Masseverlust über 0,2 % deutet auf Feuchte (Annahme); Waage mit 0,1 g Auflösung |
| Hygrometer in AMS oder Trockenbox | relative Feuchte über 20 % (Annahme) für PETG, TPU, PC, PA |

**AMS-2-Pro-Index (offen):** Die Listen `filament_dev_ams_drying_temperature` und `filament_dev_ams_drying_time` haben acht Einträge, `filament_dev_ams_drying_heat_distortion_temperature` vier. Indiz: Im ASA-Zweig (`fdm_filament_asa.json`, von `Bambu ASA @base` geerbt) beginnt `filament_dev_ams_drying_temperature` mit [65, 80, …]; das AMS 2 Pro trocknet laut `~/3D-Druck/_reference/p2s-ams2pro.md` bis 65 °C (Beleg Web). Daraus folgt als Annahme, dass Index 0 dem AMS 2 Pro gilt. Vor Verwendung belegen (Bambu-Studio-Oberfläche oder Herstellerangabe); bis dahin Trocknungswerte aus dem Preset nur mit Kennzeichnung „Index 0, Annahme“ in den Druckbericht übernehmen.

## Lebensmittelkontakt

Kein Teil wird als „lebensmittelecht“ bezeichnet. Schichtfugen lassen sich nicht hygienisch reinigen, und eine Konformitätserklärung gilt für das Filament, nicht für das gedruckte Teil. Kontakt nur kurz und mit trockenen Lebensmitteln, nur mit Filament, für das eine Konformitätserklärung vorliegt. README und Teileverzeichnis tragen dann den Hinweis „nicht spülmaschinenfest, nicht für feuchte, fettige oder heiße Lebensmittel“. Solche Teile sind Sicherheitsklasse S2.
