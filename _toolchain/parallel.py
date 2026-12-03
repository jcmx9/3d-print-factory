"""Parallele Arbeit im Build: ein gemeinsames Arbeiter-Budget und zwei Pool-Arten.

* :func:`geometrie_pool`: wiederverwendete Prozesse (``spawn``) für Geometrie, STL,
  Ansichten und 3MF – der Import von build123d/OCP kostet je Prozess einige Sekunden.
* :func:`step_pool`: je Auftrag ein frischer Prozess (``max_tasks_per_child=1``).
  Grund (Gridfinity ``export.py``, ``_rechne_teile``): OpenCascade zählt STEP-Kennungen
  prozessweit hoch, in wiederverwendeten Prozessen hinge die STEP-Datei sonst von der
  Verteilung der Teile ab. Mit einfachen Körpern in build123d 0.13.0 nicht nachgestellt;
  die Maßnahme bleibt, weil sie wenig kostet.
* Slicer-Läufe sind externe Prozesse; dafür reichen Threads (:mod:`.bambu`).

In jedem Arbeitsprozess wird der OCCT-Thread-Pool auf :data:`OCCT_THREADS` begrenzt
(``OSD_ThreadPool.DefaultPool_s(n)``, wirkt nur vor dem ersten Gebrauch – deshalb im
Initialisierer), sonst startet jedes parallele Vernetzen so viele Threads wie Kerne
und n Prozesse überbuchen die Maschine n-fach.
"""

from __future__ import annotations

import multiprocessing
import os
import sys
from collections.abc import Callable, Mapping
from concurrent.futures import Executor, Future, ProcessPoolExecutor
from pathlib import Path
from typing import Any, TypeVar

R = TypeVar("R")

#: Umgebungsvariable, die das Budget nach unten begrenzt (z. B. ``2`` auf Laptops).
BUDGET_VARIABLE = "TOOLCHAIN_ARBEITER"
#: OCCT-Threads je Arbeitsprozess.
OCCT_THREADS = 1
#: Bibliotheken mit eigenen Thread-Pools (numpy/BLAS); in Arbeitsprozessen auf 1.
THREAD_VARIABLEN = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)


def kerne() -> int:
    """Für diesen Prozess nutzbare Kerne (mindestens 1)."""
    zaehler = getattr(os, "process_cpu_count", None)
    n = zaehler() if callable(zaehler) else os.cpu_count()
    return max(1, int(n or 1))


def budget(gewuenscht: int | None = None) -> int:
    """Gesamtzahl gleichzeitiger Arbeiter: ≤ Kernzahl, ≤ :data:`BUDGET_VARIABLE`,
    ≤ ``gewuenscht``; mindestens 1."""
    n = kerne()
    wert = os.environ.get(BUDGET_VARIABLE, "").strip()
    if wert:
        try:
            n = min(n, int(wert))
        except ValueError as fehler:
            raise ValueError(f"{BUDGET_VARIABLE}={wert!r} ist keine Zahl") from fehler
    if gewuenscht is not None:
        n = min(n, gewuenscht)
    return max(1, n)


def aufteilen(gesamt: int, bedarf: Mapping[str, int]) -> dict[str, int]:
    """Teilt das Budget auf gleichzeitig laufende Pools auf.

    Jeder Pool mit Bedarf > 0 erhält mindestens 1, keiner mehr als seinen Bedarf; der
    Rest geht anteilig an den Pool mit dem kleinsten gedeckten Anteil (bei Gleichstand
    nach Name). Die Summe
    überschreitet ``gesamt`` nur, wenn es mehr Pools mit Bedarf als Arbeiter gibt.
    """
    aktiv = {k: v for k, v in bedarf.items() if v > 0}
    zuteilung = dict.fromkeys(bedarf, 0)
    for k in aktiv:
        zuteilung[k] = 1
    rest = gesamt - len(aktiv)
    while rest > 0:
        offen = [k for k, v in aktiv.items() if zuteilung[k] < v]
        if not offen:
            break
        k = min(offen, key=lambda n: (zuteilung[n] / aktiv[n], n))
        zuteilung[k] += 1
        rest -= 1
    return zuteilung


def arbeiter_start(pfade: list[str], occt_threads: int = OCCT_THREADS) -> None:
    """Initialisierer der Arbeitsprozesse: ``sys.path`` des Hauptprozesses übernehmen,
    Thread-Pools begrenzen."""
    sys.path[:] = pfade
    for name in THREAD_VARIABLEN:
        os.environ.setdefault(name, "1")
    occt_begrenzen(occt_threads)


def occt_begrenzen(threads: int = OCCT_THREADS) -> int | None:
    """Legt den OCCT-Standard-Pool mit ``threads`` Threads an; Rückgabe die wirksame
    Thread-Zahl oder ``None`` ohne OCP. Nur vor dem ersten Vernetzen wirksam."""
    try:
        from OCP.OSD import (  # type: ignore[import-untyped,unused-ignore]
            OSD_ThreadPool,
        )
    except ImportError:
        return None
    pool = OSD_ThreadPool.DefaultPool_s(threads)
    return int(pool.NbThreads())


def occt_anteil(arbeiter: int) -> int:
    """OCCT-Threads je Arbeitsprozess nach Budgetanteil (Kernzahl / Arbeiter).

    Beschleunigt Modelle deutlich (Vase: 133 s → 40 s). Nur verwenden, wenn im
    Projekt belegt ist, dass STEP, STL und 3MF damit byte-gleich bleiben;
    sonst ist der Wechsel exportwirksam (neue Druckfreigabe)."""
    return max(1, kerne() // max(1, arbeiter))


def _pool(
    arbeiter: int, frisch: bool, occt_threads: int = OCCT_THREADS
) -> ProcessPoolExecutor:
    kontext = multiprocessing.get_context("spawn")
    return ProcessPoolExecutor(
        max_workers=max(1, arbeiter),
        mp_context=kontext,
        initializer=arbeiter_start,
        initargs=(list(sys.path), occt_threads),
        max_tasks_per_child=1 if frisch else None,
    )


def geometrie_pool(
    arbeiter: int, occt_threads: int = OCCT_THREADS
) -> ProcessPoolExecutor:
    """Pool mit wiederverwendeten Prozessen (Geometrie, STL, Ansichten, 3MF);
    ``occt_threads`` siehe :func:`occt_anteil`."""
    return _pool(arbeiter, frisch=False, occt_threads=occt_threads)


def step_pool(arbeiter: int, occt_threads: int = OCCT_THREADS) -> ProcessPoolExecutor:
    """Pool mit frischem Prozess je Auftrag (STEP-Export)."""
    return _pool(arbeiter, frisch=True, occt_threads=occt_threads)


class Sammelfehler(RuntimeError):
    """Mindestens ein Auftrag schlug fehl; ``fehler`` enthält alle (Name → Ausnahme)."""

    def __init__(self, fehler: Mapping[str, BaseException]) -> None:
        self.fehler = dict(fehler)
        zeilen = [
            f"{n}: {type(e).__name__}: {e}" for n, e in sorted(self.fehler.items())
        ]
        super().__init__(
            f"{len(self.fehler)} Auftrag/Aufträge fehlgeschlagen:\n" + "\n".join(zeilen)
        )


def ausfuehren(
    pool: Executor,
    auftraege: Mapping[str, tuple[Callable[..., R], tuple[Any, ...]]],
) -> dict[str, R]:
    """Reicht alle Aufträge ein (Name → (Funktion, Argumente)) und wartet auf alle.

    Ergebnis in der Reihenfolge von ``auftraege``. Schlägt einer fehl, laufen die
    anderen zu Ende; danach :class:`Sammelfehler` mit allen Fehlern.
    """
    laeufe: dict[str, Future[R]] = {
        name: pool.submit(fn, *args) for name, (fn, args) in auftraege.items()
    }
    ergebnisse: dict[str, R] = {}
    fehler: dict[str, BaseException] = {}
    for name, lauf in laeufe.items():
        try:
            ergebnisse[name] = lauf.result()
        except Exception as e:  # noqa: BLE001 – gesammelt und gemeldet
            fehler[name] = e
    if fehler:
        raise Sammelfehler(fehler)
    return ergebnisse


def brep_step_export(brep: str, ziel: str, label: str) -> str:
    """EXPORTWIRKSAM: Arbeitsauftrag für :func:`step_pool`: eine bereits gerechnete
    Form aus ``brep`` (``build/cache/…``) laden und als STEP nach ``ziel`` schreiben.

    Der Umweg über BREP ändert nachweislich letzte Ziffern der STEP (``-0.`` → ``0.``)
    und das STL-Netz (Vase, 2026-12-02); einführen nur zusammen mit einer neuen
    Druckfreigabe.

    So wird jedes Modell genau einmal gerechnet; der frische Prozess (wegen der
    STEP-Kennungen) lädt nur die exakte Geometrie. Bevorzugt vor
    :func:`step_export`, das das Modell neu rechnet."""
    from build123d import export_step, import_brep

    form = import_brep(brep)
    form.label = label
    Path(ziel).parent.mkdir(parents=True, exist_ok=True)
    if not export_step(form, ziel):
        raise RuntimeError(f"STEP-Export fehlgeschlagen: {brep} → {ziel}")
    return ziel


def step_export(modul: str, funktion: str, ziel: str, label: str) -> str:
    """Veraltet, rechnet das Modell im STEP-Prozess neu; :func:`brep_step_export`
    verwenden. Arbeitsauftrag für :func:`step_pool`: ``<modul>.<funktion>()`` aufrufen und als
    STEP nach ``ziel`` schreiben (ohne festen Zeitstempel – der kommt im Nachschritt
    über :func:`.deterministisch.step_zeitstempel`). Rückgabe: ``ziel``."""
    import importlib

    from build123d import export_step

    form = getattr(importlib.import_module(modul), funktion)()
    form.label = label
    Path(ziel).parent.mkdir(parents=True, exist_ok=True)
    if not export_step(form, ziel):
        raise RuntimeError(f"STEP-Export fehlgeschlagen: {modul}.{funktion} → {ziel}")
    return ziel
