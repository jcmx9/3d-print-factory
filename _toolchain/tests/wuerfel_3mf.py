"""Testhilfe: minimale Bambu-Projekt-3MF mit einem Würfel (nur für Slicer-Tests)."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from toolchain import bambu, deterministisch

MASCHINE = "Bambu Lab P2S 0.4 nozzle"
PROZESS = "0.20mm Standard @BBL P2S"
FILAMENT = "Bambu PLA Basic @BBL P2S"

_NS = (
    'unit="millimeter" xml:lang="en-US" '
    'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
    'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021"'
)


def _projekt_einstellungen(profile: Path, version: str) -> dict[str, object]:
    cfg: dict[str, object] = {}
    cfg.update(bambu.preset_flach(profile, "machine", MASCHINE))
    cfg.update(bambu.preset_flach(profile, "process", PROZESS))
    fil = bambu.preset_flach(profile, "filament", FILAMENT)
    for k, v in fil.items():
        if k in (
            "name",
            "type",
            "from",
            "filament_id",
            "compatible_printers",
            "version",
        ):
            continue
        cfg[k] = v if isinstance(v, list) else [v]
    cfg.update(
        {
            "filament_ids": [str(fil.get("filament_id", ""))],
            "filament_settings_id": [FILAMENT],
            "filament_colour": ["#808080"],
            "print_settings_id": PROZESS,
            "printer_settings_id": MASCHINE,
            "curr_bed_type": "Textured PEI Plate",
            "from": "project",
            "name": "project_settings",
            "version": version,
            # je Filament-Variante der 1-basierte Filamentindex (Pillendose export.py)
            "filament_self_index": ["1"]
            * len(fil.get("filament_extruder_variant", [""])),
            "filament_map": ["1"],
            "filament_map_mode": "Auto For Flush",
        }
    )
    cfg.pop("type", None)
    return cfg


def schreiben(ziel: Path, binary: Path, kante: float = 10.0) -> Path:
    """Würfel mit ``kante`` mm in Bettmitte als Projekt-3MF nach ``ziel``."""
    version = bambu.version(binary)
    profile = bambu.profilordner(binary)
    k = kante
    punkte = [(x, y, z) for z in (0, k) for y in (0, k) for x in (0, k)]
    dreiecke = [
        (0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 4), (1, 5, 4),
        (2, 6, 3), (3, 6, 7), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5),
    ]  # fmt: skip
    v = "".join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in punkte)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in dreiecke)
    mitte = 128 - k / 2
    modell = (
        f'<?xml version="1.0" encoding="UTF-8"?>\n<model {_NS}>\n'
        f' <metadata name="Application">{bambu.anwendungs_kennung(version)}</metadata>\n'
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        f' <resources><object id="1" type="model"><mesh><vertices>{v}</vertices>'
        f"<triangles>{t}</triangles></mesh></object></resources>\n"
        f' <build><item objectid="1" transform="1 0 0 0 1 0 0 0 1 {mitte} {mitte} 0" '
        'printable="1"/></build>\n</model>\n'
    )
    platte = "".join(
        f'    <metadata key="{k_}" value="{w}"/>\n'
        for k_, w in bambu.PLATTEN_METADATEN.items()
    )
    einstellungen = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'
        '  <object id="1">\n    <metadata key="name" value="wuerfel"/>\n'
        '    <metadata key="extruder" value="1"/>\n'
        '    <part id="1" subtype="normal_part">\n'
        '      <metadata key="name" value="wuerfel"/>\n'
        '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
        "    </part>\n  </object>\n  <plate>\n"
        '    <metadata key="plater_id" value="1"/>\n'
        '    <metadata key="plater_name" value=""/>\n'
        '    <metadata key="locked" value="false"/>\n'
        f"{platte}"
        "    <model_instance>\n"
        '      <metadata key="object_id" value="1"/>\n'
        '      <metadata key="instance_id" value="0"/>\n'
        '      <metadata key="identify_id" value="1"/>\n'
        "    </model_instance>\n  </plate>\n</config>\n"
    )
    dateien = {
        "[Content_Types].xml": (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" '
            'ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="model" '
            'ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
            '<Default Extension="config" ContentType="text/xml"/></Types>\n'
        ),
        "_rels/.rels": (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
            'relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
            "</Relationships>\n"
        ),
        "3D/3dmodel.model": modell,
        "Metadata/model_settings.config": einstellungen,
        "Metadata/project_settings.config": json.dumps(
            _projekt_einstellungen(profile, version), indent=4, sort_keys=True
        )
        + "\n",
    }
    deterministisch.zip_schreiben(ziel, dateien, date(2026, 12, 1))
    return ziel


PRESETS = {"machine": [MASCHINE], "process": [PROZESS], "filament": [FILAMENT]}
