from __future__ import annotations

import os
import sys
from datetime import date
from pathlib import Path

import pytest
from toolchain import deterministisch as d
from toolchain import parallel


def test_budget(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(parallel.BUDGET_VARIABLE, raising=False)
    assert 1 <= parallel.budget() <= parallel.kerne()
    assert parallel.budget(1) == 1
    assert parallel.budget(0) == 1
    monkeypatch.setenv(parallel.BUDGET_VARIABLE, "2")
    assert parallel.budget() <= 2
    monkeypatch.setenv(parallel.BUDGET_VARIABLE, "x")
    with pytest.raises(ValueError):
        parallel.budget()


def test_aufteilen() -> None:
    assert parallel.aufteilen(8, {"step": 3, "geometrie": 10, "slice": 0}) == {
        "step": 2,
        "geometrie": 6,
        "slice": 0,
    }
    z = parallel.aufteilen(4, {"a": 10, "b": 10})
    assert z == {"a": 2, "b": 2}
    assert parallel.aufteilen(1, {"a": 5, "b": 5}) == {"a": 1, "b": 1}
    assert sum(parallel.aufteilen(10, {"a": 2, "b": 3}).values()) == 5


def _pid(_: int) -> int:
    return os.getpid()


def _threads(_: int) -> tuple[str | None, int | None]:
    return os.environ.get("OMP_NUM_THREADS"), parallel.occt_begrenzen(8)


def _fehler(x: int) -> int:
    if x == 2:
        raise ValueError("zwei")
    return x


def test_step_pool_frischer_prozess() -> None:
    with parallel.step_pool(1) as pool:
        pids = parallel.ausfuehren(pool, {str(i): (_pid, (i,)) for i in range(3)})
    assert len(set(pids.values())) == 3


def test_geometrie_pool_wiederverwendet_und_begrenzt() -> None:
    with parallel.geometrie_pool(1) as pool:
        pids = parallel.ausfuehren(pool, {str(i): (_pid, (i,)) for i in range(3)})
        omp, occt = pool.submit(_threads, 0).result()
    assert len(set(pids.values())) == 1
    assert omp == "1"
    # OCCT-Pool wurde im Initialisierer mit 1 Thread angelegt; spätere Wünsche ändern
    # ihn nicht (None, falls OCP fehlt)
    assert occt in (None, parallel.OCCT_THREADS)


def test_ausfuehren_sammelt_fehler() -> None:
    with parallel.geometrie_pool(2) as pool, pytest.raises(parallel.Sammelfehler) as e:
        parallel.ausfuehren(pool, {str(i): (_fehler, (i,)) for i in range(4)})
    assert list(e.value.fehler) == ["2"]


def test_step_export_im_frischen_prozess(tmp_path: Path) -> None:
    pytest.importorskip("build123d")
    (tmp_path / "demo_teil_xyz.py").write_text(
        "from build123d import Box\n\ndef modell():\n    return Box(10, 20, 30)\n"
    )
    sys.path.insert(0, str(tmp_path))
    try:
        with parallel.step_pool(2) as pool:
            ziele = parallel.ausfuehren(
                pool,
                {
                    n: (
                        parallel.step_export,
                        (
                            "demo_teil_xyz",
                            "modell",
                            str(tmp_path / f"{n}.step"),
                            "teil",
                        ),
                    )
                    for n in ("a", "b")
                },
            )
    finally:
        sys.path.remove(str(tmp_path))
    for z in ziele.values():
        d.step_zeitstempel(Path(z), date(2026, 12, 1), name="teil.step")
    a, b = (Path(ziele[n]).read_bytes() for n in ("a", "b"))
    assert a == b  # gleiche Eingabe in getrennten Prozessen → byte-gleich


def test_brep_step_export(tmp_path: Path) -> None:
    from build123d import Box, export_brep

    brep = tmp_path / "w.brep"
    export_brep(Box(10, 10, 10), str(brep))
    ziel = tmp_path / "w.step"
    assert parallel.brep_step_export(str(brep), str(ziel), "w") == str(ziel)
    assert ziel.read_text(errors="ignore").startswith("ISO-10303-21")
