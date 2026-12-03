from __future__ import annotations

from pathlib import Path

import pytest
from toolchain import cache


def _projekt(wurzel: Path) -> Path:
    paket = wurzel / "src" / "demo"
    for rel, inhalt in {
        "__init__.py": "",
        "params.py": "A = 1\n",
        "teile/__init__.py": "",
        "teile/wuerfel.py": "X = 1\n",
        "platten.py": "P = 1\n",
        "montage.py": "M = 1\n",
        "web/viewer.py": "V = 1\n",
        "toolchain/__init__.py": "T = 1\n",
        "__pycache__/x.cpython-312.pyc": "egal",
    }.items():
        p = paket / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(inhalt)
    (wurzel / "uv.lock").write_text("lock\n")
    (wurzel / ".python-version").write_text("3.12\n")
    return paket


W = {"python": "3.12", "build123d": "0.13.0"}


def test_sha_laengenpraefix() -> None:
    assert cache.sha("ab", "c") != cache.sha("a", "bc")
    assert cache.sha(b"x") == cache.sha("x")


def test_quell_dateien_ausnahmen(tmp_path: Path) -> None:
    paket = _projekt(tmp_path)
    namen = [p.relative_to(paket).as_posix() for p in cache.quell_dateien(paket)]
    assert namen == [
        "__init__.py",
        "params.py",
        "teile/__init__.py",
        "teile/wuerfel.py",
        "toolchain/__init__.py",
    ]


@pytest.mark.parametrize(
    ("rel", "aendert"),
    [
        ("params.py", True),
        ("teile/wuerfel.py", True),
        ("toolchain/__init__.py", True),
        ("platten.py", False),
        ("montage.py", False),
        ("web/viewer.py", False),
    ],
)
def test_quellen_schluessel_reagiert(tmp_path: Path, rel: str, aendert: bool) -> None:
    paket = _projekt(tmp_path)
    vorher = cache.quellen_schluessel(tmp_path, "demo", W)
    (paket / rel).write_text("geaendert\n")
    assert (cache.quellen_schluessel(tmp_path, "demo", W) != vorher) is aendert


def test_quellen_schluessel_lock_und_werkzeuge(tmp_path: Path) -> None:
    _projekt(tmp_path)
    a = cache.quellen_schluessel(tmp_path, "demo", W)
    assert cache.quellen_schluessel(tmp_path, "demo", {**W, "build123d": "0.14"}) != a
    (tmp_path / "uv.lock").write_text("neu\n")
    assert cache.quellen_schluessel(tmp_path, "demo", W) != a


def test_schluessel_ohne_zeitstempel(tmp_path: Path) -> None:
    import os

    paket = _projekt(tmp_path)
    a = cache.quellen_schluessel(tmp_path, "demo", W)
    os.utime(paket / "params.py", (1, 1))
    assert cache.quellen_schluessel(tmp_path, "demo", W) == a


def test_werkzeug_versionen() -> None:
    v = cache.werkzeug_versionen(["gibt-es-nicht-xyz", "pytest"])
    assert "python" in v and "pytest" in v and "gibt-es-nicht-xyz" not in v


def test_teil_und_platten_schluessel(tmp_path: Path) -> None:
    q = "q" * 64
    assert cache.teil_schluessel(q, "a") != cache.teil_schluessel(q, "b")
    assert cache.teil_schluessel(q, "a", tol=0.01) != cache.teil_schluessel(q, "a")
    datei = tmp_path / "p.3mf"
    datei.write_bytes(b"3mf")
    basis = cache.platten_schluessel(datei, "02.09", "h", ["--slice", "0"])
    assert basis == cache.platten_schluessel(b"3mf", "02.09", "h", ["--slice", "0"])
    assert basis != cache.platten_schluessel(b"3mf", "02.10", "h", ["--slice", "0"])
    assert basis != cache.platten_schluessel(b"3mf", "02.09", "h2", ["--slice", "0"])
    assert basis != cache.platten_schluessel(b"3mf", "02.09", "h", ["--slice", "1"])
    assert basis != cache.platten_schluessel(b"3mf!", "02.09", "h", ["--slice", "0"])
    p1, p2 = tmp_path / "a.json", tmp_path / "b.json"
    p1.write_text("1")
    p2.write_text("2")
    assert cache.preset_schluessel([p1, p2]) != cache.preset_schluessel([p2, p1])


def test_cache_ablegen_holen_aufraeumen(tmp_path: Path) -> None:
    c = cache.Cache(tmp_path)
    k1, k2 = "a" * 64, "b" * 64
    assert c.holen("teile", "x", k1) is None
    with c.ablegen("teile", "x", k1) as d:
        (d / "x.stl").write_text("1")
    eintrag = c.holen("teile", "x", k1)
    assert eintrag is not None and (eintrag / "x.stl").read_text() == "1"
    with c.ablegen("teile", "x", k2) as d:
        (d / "x.stl").write_text("2")
    assert c.holen("teile", "x", k1) is None  # alter Stand entfernt
    assert c.holen("teile", "x", k2) is not None
    with pytest.raises(RuntimeError), c.ablegen("teile", "y", k1) as d:
        (d / "halb").write_text("")
        raise RuntimeError("Abbruch")
    assert c.holen("teile", "y", k1) is None
    assert not any(
        p.name.startswith(k1[:16]) for p in (tmp_path / "build/cache/teile/y").iterdir()
    )
    c.aufraeumen("teile", {"y"})
    assert not (tmp_path / "build/cache/teile/x").exists()


def test_stand(tmp_path: Path) -> None:
    c = cache.Cache(tmp_path)
    assert c.stand_lesen() == {}
    with pytest.raises(ValueError, match="platten, viewer"):
        c.stand_schreiben({"teile": "abc"})
    assert c.stand_lesen() == {}
    stand = {"teile": "t", "platten": "p", "viewer": "v"}
    c.stand_schreiben(stand)
    assert c.stand_lesen() == stand


@pytest.mark.parametrize(
    ("rel", "geaendert"),
    [
        ("teile/wuerfel.py", {"teile", "platten", "viewer"}),
        ("params.py", {"teile", "platten", "viewer"}),
        ("platten.py", {"platten"}),
        ("montage.py", {"viewer"}),
        ("web/viewer.py", {"viewer"}),
        ("web/neu.js", {"viewer"}),
    ],
)
def test_stand_schluessel(tmp_path: Path, rel: str, geaendert: set[str]) -> None:
    paket = _projekt(tmp_path)
    vorher = cache.stand_schluessel(tmp_path, "demo", werkzeuge=W)
    assert set(vorher) == set(cache.STAND_SCHLUESSEL)
    assert vorher["teile"] == cache.quellen_schluessel(tmp_path, "demo", W)
    (paket / rel).write_text("geaendert\n")
    nachher = cache.stand_schluessel(tmp_path, "demo", werkzeuge=W)
    assert {k for k in vorher if vorher[k] != nachher[k]} == geaendert


def test_stand_schluessel_teil_schluessel(tmp_path: Path) -> None:
    _projekt(tmp_path)
    a = cache.stand_schluessel(tmp_path, "demo", {"wuerfel": "1"}, W)
    b = cache.stand_schluessel(tmp_path, "demo", {"wuerfel": "2"}, W)
    assert a["teile"] == b["teile"]
    assert a["platten"] != b["platten"] and a["viewer"] != b["viewer"]


def _zip(pfad: Path, eintraege: dict[str, str], datum: tuple[int, ...]) -> bytes:
    import zipfile

    with zipfile.ZipFile(pfad, "w") as zf:
        for name, inhalt in eintraege.items():
            info = zipfile.ZipInfo(name, date_time=datum)  # type: ignore[arg-type]
            zf.writestr(info, inhalt, compress_type=zipfile.ZIP_DEFLATED)
    return pfad.read_bytes()


def test_platten_schluessel_ohne_zip_datum(tmp_path: Path) -> None:
    """G13: gleicher Inhalt, anderes ``date_time`` (Release-Bump) → gleicher
    Schlüssel; anderer Inhalt → anderer Schlüssel."""
    inhalt = {"3D/3dmodel.model": "<model/>", "Metadata/a.config": "a"}
    a = _zip(tmp_path / "a.3mf", inhalt, (2026, 12, 1, 0, 0, 0))
    b = _zip(tmp_path / "b.3mf", dict(reversed(inhalt.items())), (2027, 1, 5, 0, 0, 0))
    assert a != b
    args = ["--slice", "0"]
    ka = cache.platten_schluessel(tmp_path / "a.3mf", "02.09", "h", args)
    assert ka == cache.platten_schluessel(tmp_path / "b.3mf", "02.09", "h", args)
    assert ka == cache.platten_schluessel(b, "02.09", "h", args)
    c = _zip(
        tmp_path / "c.3mf",
        {**inhalt, "Metadata/a.config": "b"},
        (2026, 12, 1, 0, 0, 0),
    )
    assert ka != cache.platten_schluessel(c, "02.09", "h", args)
    umbenannt = {"3D/3dmodel.model": "<model/>", "Metadata/b.config": "a"}
    d = _zip(tmp_path / "d.3mf", umbenannt, (2026, 12, 1, 0, 0, 0))
    assert ka != cache.platten_schluessel(d, "02.09", "h", args)


def test_platten_schluessel_ignoriert_3mf_datum() -> None:
    import zipfile
    from io import BytesIO

    def dreimf(datum: str) -> bytes:
        puffer = BytesIO()
        with zipfile.ZipFile(puffer, "w") as zf:
            zf.writestr(
                "3D/3dmodel.model",
                f'<model><metadata name="CreationDate">{datum}</metadata>'
                f'<metadata name="ModificationDate">{datum}</metadata>'
                "<resources/></model>",
            )
        return puffer.getvalue()

    a = cache.zip_inhalt_schluessel(dreimf("2026-12-01"))
    b = cache.zip_inhalt_schluessel(dreimf("2026-12-02"))
    assert a == b


def test_inhalt_sha_ignoriert_kommentare(tmp_path: Path) -> None:
    a = tmp_path / "a.py"
    b = tmp_path / "b.py"
    a.write_text('"""Doc."""\n\n\ndef f():\n    """x"""\n    return 1  # Kommentar\n')
    b.write_text("def f():\n    return 1\n")
    assert cache.inhalt_sha(a) == cache.inhalt_sha(b)
    b.write_text("def f():\n    return 2\n")
    assert cache.inhalt_sha(a) != cache.inhalt_sha(b)
