from __future__ import annotations

import json
import os
import stat
import zipfile
from pathlib import Path

import pytest
from toolchain import bambu, cache

SLICE_INFO = """<?xml version="1.0" encoding="UTF-8"?>
<config><plate>
<metadata key="index" value="1"/>
<metadata key="prediction" value="655"/>
<metadata key="weight" value="0.66"/>
<metadata key="outside" value="false"/>
<filament id="1" type="PLA" color="#808080" used_m="0.22" used_g="0.66"/>
<warning msg="bridge" level="1" error_code="1000C001"/>
</plate></config>
"""

RESULT = {
    "sliced_plates": [
        {
            "filament_change_times": 3,
            "filaments": [
                {"id": 1, "main_used_g": 10.0, "total_used_g": 11.5},
                {"id": 2, "main_used_g": 2.0, "total_used_g": 2.25},
            ],
        }
    ]
}


def _gcode_3mf(pfad: Path) -> Path:
    with zipfile.ZipFile(pfad, "w") as zf:
        zf.writestr("Metadata/slice_info.config", SLICE_INFO)
        zf.writestr("Metadata/plate_1.png", b"\x89PNG-test")
    return pfad


def test_slice_info_lesen(tmp_path: Path) -> None:
    g = _gcode_3mf(tmp_path / "p01.gcode.3mf")
    e = bambu.slice_info_lesen(g)
    assert e.ok and e.platte == "p01"
    assert (e.druckzeit_s, e.gewicht_g) == (655.0, 0.66)
    assert e.wechsel is None and e.spuelmasse_g is None
    assert e.filamente[0]["type"] == "PLA" and e.warnungen == ["1 1000C001 bridge"]
    r = tmp_path / "result.json"
    r.write_text(json.dumps(RESULT))
    e = bambu.slice_info_lesen(g, r)
    assert (e.wechsel, e.spuelmasse_g) == (3, 1.75)


def test_schaetzung() -> None:
    e = bambu.schaetzung("p01", 10_000.0, 1.24, "Bambu Studio fehlt")
    assert e.schaetzung and not e.ok and e.gewicht_g == 12.4
    assert e.quelle == bambu.SCHAETZUNG and e.druckzeit_s is None
    with pytest.raises(bambu.SliceFehler):
        bambu.pruefen(e)


def test_slice_parallel() -> None:
    assert bambu.SLICE_PARALLEL == 2


def test_anwendungs_kennung() -> None:
    assert bambu.anwendungs_kennung("02.09.02.62") == "BambuStudio-02.09.02.62"


def test_ohne_bambu(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv(bambu.UMGEBUNG, str(tmp_path / "gibt-es-nicht"))
    assert bambu.finden() is None
    e = bambu.slicen(tmp_path / "p01.3mf", tmp_path / "slice")
    assert e.schaetzung and not e.ok and bambu.SCHAETZUNG in e.meldung


def _profile(wurzel: Path) -> Path:
    profile = wurzel / "BBL"
    for art, daten in {
        "machine": [
            {"name": "M basis", "printable_height": "250", "a": 1},
            {
                "name": "M",
                "inherits": "M basis",
                "include": ["M tpl"],
                "b": 2,
                "printable_area": ["0x0", "256x0", "256x256", "0x256"],
                "setting_id": "x",
            },
            {"name": "M tpl", "type": "machine", "c": 3, "b": 0},
        ],
    }.items():
        (profile / art).mkdir(parents=True)
        for i, d in enumerate(daten):
            (profile / art / f"{i}.json").write_text(json.dumps(d))
    return profile


def test_preset_flach_und_kette(tmp_path: Path) -> None:
    profile = _profile(tmp_path)
    flach = bambu.preset_flach(profile, "machine", "M")
    assert flach["a"] == 1 and flach["b"] == 2 and flach["c"] == 3
    assert (
        flach["name"] == "M" and "inherits" not in flach and "setting_id" not in flach
    )
    kette = bambu.preset_kette(profile, "machine", "M")
    assert [p.name for p in kette] == ["0.json", "2.json", "1.json"]
    assert bambu.bauraum(profile, "M") == (256.0, 256.0, 250.0)
    h = bambu.presets_hash(profile, {"machine": ["M"]})
    assert h == cache.preset_schluessel(kette)
    with pytest.raises(KeyError):
        bambu.preset_flach(profile, "machine", "fehlt")
    ziel = bambu.flach_schreiben(profile, "machine", "M", tmp_path / "m.json")
    assert json.loads(ziel.read_text())["from"] == "system"


FAKE = """#!/bin/sh
# Fake-Bambu: protokolliert Aufruf und cwd, schreibt result.json ins cwd
echo "$PWD $*" >> "{protokoll}"
echo '{{"sliced_plates":[{{"filament_change_times":0,"filaments":[]}}]}}' > result.json
out=""; name=""
while [ $# -gt 0 ]; do
  case "$1" in
    --outputdir) out="$2"; shift ;;
    --export-3mf) name="$2"; shift ;;
  esac
  shift
done
cp "{vorlage}" "$out/$name"
exit {code}
"""


def _fake(tmp_path: Path, code: int = 0) -> tuple[Path, Path]:
    vorlage = _gcode_3mf(tmp_path / "vorlage.gcode.3mf")
    protokoll = tmp_path / "aufrufe.txt"
    binary = tmp_path / "Fake.app" / "Contents" / "MacOS" / "BambuStudio"
    binary.parent.mkdir(parents=True)
    binary.write_text(FAKE.format(protokoll=protokoll, vorlage=vorlage, code=code))
    binary.chmod(binary.stat().st_mode | stat.S_IEXEC)
    (binary.parents[1] / "Info.plist").write_bytes(
        b'<?xml version="1.0" encoding="UTF-8"?>\n<plist version="1.0"><dict>'
        b"<key>CFBundleShortVersionString</key><string>09.99.0</string></dict></plist>"
    )
    return binary, protokoll


def test_slicen_fake_cwd_cache(tmp_path: Path) -> None:
    binary, protokoll = _fake(tmp_path)
    projekt = tmp_path / "p01.3mf"
    projekt.write_bytes(b"projekt")
    c = cache.Cache(tmp_path / "proj")
    vorschau = tmp_path / "vorschau" / "p01.png"
    e = bambu.slicen(
        projekt, tmp_path / "slice", binary=binary, cache=c, vorschau=vorschau
    )
    assert e.ok and not e.aus_cache and e.bambu_version == "09.99.0"
    assert e.druckzeit_s == 655.0 and e.wechsel == 0 and e.spuelmasse_g == 0.0
    assert vorschau.read_bytes() == b"\x89PNG-test"
    aufruf = protokoll.read_text().splitlines()
    assert len(aufruf) == 1
    cwd = aufruf[0].split(" ", 1)[0]
    assert Path(cwd).resolve() == (tmp_path / "slice" / "p01").resolve()
    assert "--datadir" in aufruf[0] and "--slice 0" in aufruf[0]
    assert (tmp_path / "slice" / "p01" / "result.json").is_file()
    assert not (tmp_path / "result.json").exists()
    # zweiter Lauf: aus dem Zwischenspeicher, kein Aufruf
    vorschau.unlink()
    e2 = bambu.slicen(
        projekt, tmp_path / "slice", binary=binary, cache=c, vorschau=vorschau
    )
    assert e2.aus_cache and e2.druckzeit_s == 655.0 and vorschau.is_file()
    assert len(protokoll.read_text().splitlines()) == 1
    # geänderte 3MF: neuer Lauf
    projekt.write_bytes(b"projekt2")
    e3 = bambu.slicen(projekt, tmp_path / "slice", binary=binary, cache=c)
    assert not e3.aus_cache and len(protokoll.read_text().splitlines()) == 2


def test_slicen_release_bump_ohne_neuen_lauf(tmp_path: Path) -> None:
    """Projekt-3MF nach Release-Bump (nur ZIP-Datum neu) → aus dem Zwischenspeicher."""
    from datetime import date

    from toolchain import deterministisch as det

    binary, protokoll = _fake(tmp_path)
    projekt = tmp_path / "p01.3mf"
    inhalt: dict[str, bytes | str] = {"3D/3dmodel.model": "<model/>"}
    det.zip_schreiben(projekt, inhalt, date(2026, 12, 1))
    c = cache.Cache(tmp_path / "proj")
    assert not bambu.slicen(
        projekt, tmp_path / "slice", binary=binary, cache=c
    ).aus_cache
    det.zip_schreiben(projekt, inhalt, date(2027, 1, 4))
    assert bambu.slicen(projekt, tmp_path / "slice", binary=binary, cache=c).aus_cache
    assert len(protokoll.read_text().splitlines()) == 1


def test_slicen_fake_fehler(tmp_path: Path) -> None:
    binary, _ = _fake(tmp_path, code=139)
    projekt = tmp_path / "p01.3mf"
    projekt.write_bytes(b"x")
    e = bambu.slicen(projekt, tmp_path / "slice", binary=binary, wiederholungen=0)
    assert not e.ok and "SIGSEGV" in e.meldung and not e.schaetzung


def test_alle_slicen_parallel_getrennte_ordner(tmp_path: Path) -> None:
    binary, protokoll = _fake(tmp_path)
    projekte = []
    for n in ("p01", "p02", "p03"):
        p = tmp_path / f"{n}.3mf"
        p.write_bytes(n.encode())
        projekte.append(p)
    erg = bambu.alle_slicen(projekte, tmp_path / "slice", parallel=3, binary=binary)
    assert sorted(erg) == ["p01", "p02", "p03"] and all(e.ok for e in erg.values())
    cwds = {z.split(" ", 1)[0] for z in protokoll.read_text().splitlines()}
    assert len(cwds) == 3


@pytest.mark.slicer
def test_echter_slice_wuerfel(tmp_path: Path) -> None:
    """Echter Lauf mit einem 10-mm-Würfel; cwd/outputdir in ``tmp_path``."""
    binary = bambu.finden()
    if binary is None or os.environ.get("TOOLCHAIN_OHNE_SLICER"):
        pytest.skip("Bambu Studio nicht gefunden")
    import wuerfel_3mf  # type: ignore[import-not-found,unused-ignore]

    projekt = wuerfel_3mf.schreiben(tmp_path / "wuerfel.3mf", binary)
    profile = bambu.profilordner(binary)
    presets = bambu.presets_hash(profile, wuerfel_3mf.PRESETS)
    c = cache.Cache(tmp_path / "proj")
    e = bambu.slicen(
        projekt, tmp_path / "slice", binary=binary, cache=c, presets=presets,
        vorschau=tmp_path / "vorschau.png",
    )  # fmt: skip
    assert e.ok, e.meldung
    assert e.druckzeit_s is not None and e.druckzeit_s > 0
    assert e.gewicht_g is not None and 0.3 < e.gewicht_g < 1.5  # 1 cm³ PLA, Infill
    assert e.wechsel == 0 and e.spuelmasse_g == 0.0 and not e.ausserhalb
    assert (tmp_path / "vorschau.png").read_bytes()[:4] == b"\x89PNG"
    assert (tmp_path / "slice" / "wuerfel" / "result.json").is_file()
    e2 = bambu.slicen(
        projekt, tmp_path / "slice", binary=binary, cache=c, presets=presets
    )
    assert e2.aus_cache and e2.druckzeit_s == e.druckzeit_s
