# Bambu Lab P1S und AMS (1. Generation) — Maschinendaten

Gilt nur, wenn ein Projekt ausdrücklich auf dem P1S gedruckt wird; Standarddrucker ist der P2S (`~/3D-Druck/_reference/p2s-ams2pro.md`). Stand der Prüfung: 2026-11-26. Profil: `/Applications/BambuStudio.app/Contents/Resources/profiles/BBL/machine/Bambu Lab P1S 0.4 nozzle.json` mit aufgelöster Vererbung. Bedeutung der Spalte „Beleg“ und Prüfregel wie in `~/3D-Druck/_reference/p2s-ams2pro.md`.

## Drucker

| Angabe | Wert | Beleg |
|---|---|---|
| Bauraum | 256 × 256 × 250 mm | Profil |
| Sperrfläche | 18 × 28 mm vorne links (Bettkoordinaten 0–18 × 0–28 mm) | Profil |
| Bauform | geschlossen, keine aktive Kammerheizung | Profil (Kammerheizung), Web (geschlossen) |
| Düsendurchmesser | 0,2 / 0,4 / 0,6 / 0,8 mm | Profil |
| Schichthöhe bei 0,4 mm | 0,08–0,28 mm | Profil |
| Druckplatte | Textured PEI als Standard; 3D Effect Plate nicht unterstützt | Profil |
| Objektweiser Druck | Freiraum 34 mm bis zur Stange, Radius 57 mm (max. 68 mm) | Profil |
| Düsentemperatur max. | 300 °C | Web |
| Betttemperatur max. | 100 °C | Web |
| Düse | Edelstahl (nicht gehärtet) | Web |

## AMS (1. Generation)

| Angabe | Wert | Beleg |
|---|---|---|
| Slots | 4 | Web |
| Trocknung | keine aktive Trocknung, nur Trockenmittel | Web |
| Nicht über das AMS | TPE, TPU (Ausnahme „TPU for AMS“), feuchtes PVA/BVOH | Web |
| Spulenmaße | Breite 50–68 mm, Durchmesser 197–202 mm; Pappspulen nur mit Adapter | Web |
| Faserverstärkte Filamente (CF/GF) | herstellereigene teils zugelassen, Fremdfabrikate abgeraten | Web, offen |

## Unterschiede zum P2S mit AMS 2 Pro

Folgen für die Planung (Werte in den Tabellen oben und in `~/3D-Druck/_reference/p2s-ams2pro.md`):

- Geringere Bauhöhe und Sperrfläche vorne links in Bauraumtests und `platten.py` berücksichtigen.
- Niedrigere maximale Betttemperatur begrenzt ASA, PC und andere Hochtemperaturmaterialien.
- Edelstahldüse: abrasive Filamente (CF/GF) nur mit nachgerüsteter gehärteter Düse.
- AMS ohne Trocknung: Filamente, die Trocknung brauchen (`~/3D-Druck/_reference/materialien.md`), vorher separat trocknen.
- Objektweiser Druck: andere Freiräume (mehr Höhe bis zur Stange, kleinerer Radius).

## Presets

Viele Filament-Presets für den P1S tragen den Namen des X1C und sind über `compatible_printers` für den P1S freigegeben, z. B. `Bambu ASA @BBL X1C 0.4 nozzle`, `Bambu PETG Basic @BBL X1C`; eigene P1S-Presets gibt es nur für einzelne Materialien, z. B. `Bambu PLA Basic @BBL P1S 0.4 nozzle`. Maßgeblich ist das Preset, dessen `compatible_printers` den Eintrag `Bambu Lab P1S 0.4 nozzle` enthält – im Profilordner nachschlagen, nicht raten. Schlüssel und Auslesen wie in `~/3D-Druck/_reference/materialien.md`.

## Slicen über die Kommandozeile

Aufruf, Grundform und Fallstricke wie in `~/3D-Druck/_reference/p2s-ams2pro.md`; Maschinen- und Filament-Presets für den P1S verwenden.
