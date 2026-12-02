"""Toolchain-Vorlage des 3D-Druck-Standards.

Wird unverändert nach ``src/<paket>/toolchain/`` kopiert und von ``export.py`` und
``check.py`` des Projekts importiert (``from .toolchain import cache, bambu``). Projekte
ändern die Kopie nicht; neue Versionen kommen aus ``~/3D-Druck/_toolchain/``.
"""

from __future__ import annotations

from pathlib import Path

HIER = Path(__file__).resolve().parent
__version__ = (HIER / "VERSION").read_text(encoding="utf-8").strip()

__all__ = ["HIER", "__version__"]
