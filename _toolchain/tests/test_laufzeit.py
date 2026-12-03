from __future__ import annotations

import json
from pathlib import Path

import pytest
from toolchain import laufzeit


def test_bericht_summiert_und_sortiert(tmp_path: Path) -> None:
    uhr = laufzeit.Uhr()
    with uhr.messen("a"):
        pass
    uhr.hinzufuegen("b", 2.0)
    uhr.hinzufuegen("a", 1.0)
    daten = uhr.bericht(tmp_path / "build" / "laufzeit.json", ausgeben=False)
    posten = daten["posten"]
    assert isinstance(posten, list)
    assert [p["name"] for p in posten] == ["b", "a"]
    assert posten[1]["anzahl"] == 2
    datei = json.loads((tmp_path / "build" / "laufzeit.json").read_text())
    assert datei["warnung"] is False


def test_warnung_ueber_grenze(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(laufzeit, "WARNGRENZE_S", -1.0)
    daten = laufzeit.Uhr().bericht()
    assert daten["warnung"] is True
    assert "WARNUNG" in capsys.readouterr().out
