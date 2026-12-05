from __future__ import annotations

from pathlib import Path

import pytest
from toolchain import ansicht


def _svg(klasse: type, ziel: Path) -> bytes:
    from build123d import Spline, Vector

    kante = Spline(
        [Vector(0, 0), Vector(10, 8), Vector(20, -5), Vector(35, 12), Vector(50, 0)]
    )
    exp = klasse()
    exp.add_layer("k")
    exp.add_shape([kante, kante.reversed()], layer="k")
    exp.write(str(ziel))
    return ziel.read_bytes()


def test_byte_gleich_zum_original(tmp_path: Path) -> None:
    from build123d import ExportSVG

    schnell = ansicht.svg_klasse()
    assert _svg(schnell, tmp_path / "a.svg") == _svg(ExportSVG, tmp_path / "b.svg")


def test_ungepruefte_version(monkeypatch: pytest.MonkeyPatch) -> None:
    from build123d import ExportSVG

    monkeypatch.setattr(ansicht, "version", lambda _: "9.9.0")
    assert ansicht.svg_klasse() is ExportSVG
