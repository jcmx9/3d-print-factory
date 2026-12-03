"""Laufzeitbericht für Build und Check.

Jeder messbare Schritt (Teil, Modellschritt, Export, Platte, Viewer, Test) wird mit
:func:`messen` umschlossen. :func:`bericht` schreibt ``build/laufzeit.json``, gibt die
teuersten Posten aus und warnt, wenn der Lauf länger als :data:`WARNGRENZE_S` dauert
(``CLAUDE.md``: Rechenläufe über etwa 5 Minuten werden vorher angekündigt).

Beispiel::

    from .toolchain import laufzeit

    uhr = laufzeit.Uhr()
    with uhr.messen("teil/deckel/loft"):
        ...
    uhr.bericht(wurzel / "build" / "laufzeit.json")

Für pytest: ``pytest --durations=15`` liefert die langsamsten Tests.
"""

from __future__ import annotations

import json
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

#: Ab dieser Gesamtdauer (Sekunden) warnt der Bericht.
WARNGRENZE_S = 300.0


class Uhr:
    """Sammelt Dauern je Posten; gleiche Namen werden aufsummiert."""

    def __init__(self) -> None:
        self._start = time.perf_counter()
        self.posten: dict[str, float] = {}
        self.anzahl: dict[str, int] = {}

    @contextmanager
    def messen(self, name: str) -> Iterator[None]:
        anfang = time.perf_counter()
        try:
            yield
        finally:
            dauer = time.perf_counter() - anfang
            self.posten[name] = self.posten.get(name, 0.0) + dauer
            self.anzahl[name] = self.anzahl.get(name, 0) + 1

    def hinzufuegen(self, name: str, dauer: float) -> None:
        """Dauer aus einem anderen Prozess übernehmen (z. B. Pool-Ergebnis)."""
        self.posten[name] = self.posten.get(name, 0.0) + dauer
        self.anzahl[name] = self.anzahl.get(name, 0) + 1

    def gesamt(self) -> float:
        return time.perf_counter() - self._start

    def teuerste(self, n: int = 10) -> list[tuple[str, float]]:
        return sorted(self.posten.items(), key=lambda kv: (-kv[1], kv[0]))[:n]

    def bericht(
        self, ziel: Path | None = None, top: int = 10, ausgeben: bool = True
    ) -> dict[str, object]:
        """Schreibt den Bericht (optional) und gibt die teuersten Posten aus.

        Die Datei liegt in ``build/`` und ist nicht versioniert; sie dient nur der
        Analyse und gehört nicht zu den reproduzierbaren Ausgaben."""
        gesamt = self.gesamt()
        daten: dict[str, object] = {
            "gesamt_s": round(gesamt, 2),
            "warnung": gesamt > WARNGRENZE_S,
            "posten": [
                {"name": k, "s": round(v, 3), "anzahl": self.anzahl[k]}
                for k, v in self.teuerste(len(self.posten))
            ],
        }
        if ziel is not None:
            ziel.parent.mkdir(parents=True, exist_ok=True)
            ziel.write_text(
                json.dumps(daten, ensure_ascii=False, indent=1) + "\n",
                encoding="utf-8",
            )
        if ausgeben:
            print(f"Laufzeit gesamt: {gesamt:.1f} s")
            for name, dauer in self.teuerste(top):
                anteil = 100 * dauer / gesamt if gesamt else 0.0
                print(f"  {dauer:8.1f} s  {anteil:5.1f} %  {name}")
            if gesamt > WARNGRENZE_S:
                print(
                    f"WARNUNG: Lauf dauerte {gesamt / 60:.1f} min (> "
                    f"{WARNGRENZE_S / 60:.0f} min) – vorher ankündigen und die "
                    "teuersten Posten oben gezielt verkleinern."
                )
        return daten
