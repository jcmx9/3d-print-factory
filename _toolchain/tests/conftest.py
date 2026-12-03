"""Macht ``_toolchain/`` als Paket ``toolchain`` importierbar – wie die Projektkopie
``src/<paket>/toolchain/``. Dazu ein Symlink ``toolchain`` in einem Wegwerf-Ordner auf
``sys.path``; so finden auch ``spawn``-Arbeitsprozesse das Paket."""

from __future__ import annotations

import atexit
import os
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

TOOLCHAIN = Path(__file__).resolve().parents[1]
HIER = Path(__file__).resolve().parent


def _laden() -> None:
    if "toolchain" in sys.modules:
        return
    ordner = Path(tempfile.mkdtemp(prefix="toolchain-test-"))
    atexit.register(shutil.rmtree, ordner, True)
    (ordner / "toolchain").symlink_to(TOOLCHAIN, target_is_directory=True)
    sys.path.insert(0, str(ordner))
    if str(HIER) not in sys.path:
        sys.path.insert(0, str(HIER))


_laden()
# Tests öffnen nie einen Browser (anzeige.AUS_VARIABLE).
os.environ.setdefault("TOOLCHAIN_OHNE_BROWSER", "1")


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers", "slicer: braucht Bambu Studio (sonst übersprungen)"
    )
