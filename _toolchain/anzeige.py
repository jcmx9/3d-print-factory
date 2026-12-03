"""Entwurfs-Viewer im Standardbrowser öffnen.

``uv run entwurf`` öffnet jeden frisch erzeugten Entwurfs-Viewer, damit der Kunde
den Stand sofort sieht. Abschalten mit ``--still`` auf der Kommandozeile oder mit
der Umgebungsvariable :data:`AUS_VARIABLE` (Tests und Reviewer setzen sie).

Beispiel::

    from .toolchain import anzeige

    anzeige.oeffnen(wurzel / "build" / "entwurf" / "index.html")
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

#: Gesetzt (nicht leer) → nie einen Browser öffnen.
AUS_VARIABLE = "TOOLCHAIN_OHNE_BROWSER"
#: Kommandozeilen-Schalter gegen das Öffnen.
STILL = "--still"


def gewuenscht(argv: Sequence[str] | None = None) -> bool:
    """False bei ``--still`` in ``argv`` (Standard: ``sys.argv``) oder gesetzter
    :data:`AUS_VARIABLE`."""
    args = sys.argv[1:] if argv is None else argv
    return STILL not in args and not os.environ.get(AUS_VARIABLE, "").strip()


def _programm() -> str | None:
    if sys.platform == "darwin":
        return shutil.which("open") or "/usr/bin/open"
    return shutil.which("xdg-open")


def oeffnen(datei: Path, argv: Sequence[str] | None = None) -> bool:
    """Öffnet ``datei`` nicht blockierend im Standardbrowser.

    Rückgabe False, wenn das Öffnen unerwünscht ist (:func:`gewuenscht`), die
    Datei fehlt, kein Öffner gefunden wird oder der Start scheitert."""
    if not gewuenscht(argv) or not datei.is_file():
        return False
    programm = _programm()
    if programm is None:
        return False
    try:
        subprocess.Popen(
            [programm, str(datei.resolve())],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except OSError:
        return False
    return True
