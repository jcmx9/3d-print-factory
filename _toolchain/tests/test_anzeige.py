from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from toolchain import anzeige


class _Aufrufe:
    def __init__(self) -> None:
        self.liste: list[tuple[list[str], dict[str, Any]]] = []

    def __call__(self, args: list[str], **kwargs: Any) -> object:
        self.liste.append((args, kwargs))
        return object()


@pytest.fixture
def popen(monkeypatch: pytest.MonkeyPatch) -> _Aufrufe:
    aufrufe = _Aufrufe()
    monkeypatch.setattr(subprocess, "Popen", aufrufe)
    monkeypatch.setattr(anzeige, "_programm", lambda: "/bin/oeffner")
    monkeypatch.delenv(anzeige.AUS_VARIABLE, raising=False)
    return aufrufe


def test_conftest_schaltet_browser_ab() -> None:
    assert anzeige.gewuenscht([]) is False


def test_gewuenscht(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(anzeige.AUS_VARIABLE, raising=False)
    assert anzeige.gewuenscht([]) is True
    assert anzeige.gewuenscht(["--gate", "--still"]) is False
    monkeypatch.setenv(anzeige.AUS_VARIABLE, "1")
    assert anzeige.gewuenscht([]) is False
    monkeypatch.setenv(anzeige.AUS_VARIABLE, "")
    assert anzeige.gewuenscht([]) is True


def test_oeffnen_nicht_blockierend(tmp_path: Path, popen: _Aufrufe) -> None:
    datei = tmp_path / "index.html"
    datei.write_text("<html></html>")
    assert anzeige.oeffnen(datei, []) is True
    assert len(popen.liste) == 1
    args, kwargs = popen.liste[0]
    assert args == ["/bin/oeffner", str(datei.resolve())]
    assert kwargs["start_new_session"] is True
    for strom in ("stdin", "stdout", "stderr"):
        assert kwargs[strom] is subprocess.DEVNULL


def test_oeffnen_unerwuenscht_oder_fehlend(
    tmp_path: Path, popen: _Aufrufe, monkeypatch: pytest.MonkeyPatch
) -> None:
    datei = tmp_path / "index.html"
    assert anzeige.oeffnen(datei, []) is False  # fehlt
    datei.write_text("<html></html>")
    assert anzeige.oeffnen(datei, ["--still"]) is False
    monkeypatch.setenv(anzeige.AUS_VARIABLE, "1")
    assert anzeige.oeffnen(datei, []) is False
    monkeypatch.delenv(anzeige.AUS_VARIABLE)
    monkeypatch.setattr(anzeige, "_programm", lambda: None)
    assert anzeige.oeffnen(datei, []) is False
    assert popen.liste == []


def test_programm_je_plattform(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(shutil, "which", lambda n: f"/usr/bin/{n}")
    assert anzeige._programm() == "/usr/bin/xdg-open"
    monkeypatch.setattr(sys, "platform", "darwin")
    assert anzeige._programm() == "/usr/bin/open"
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(shutil, "which", lambda n: None)
    assert anzeige._programm() is None
