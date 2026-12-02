from __future__ import annotations

import json
import zipfile
from datetime import date
from pathlib import Path

import pytest
from toolchain import deterministisch as d


def test_release_datum(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text(
        "# Titel\n\nVersion 2026.12.0 · Stand 2026-12-05 · [English](README.en.md)\n"
    )
    assert d.release_datum(tmp_path) == date(2026, 12, 5)


def test_release_datum_fehlt(tmp_path: Path) -> None:
    with pytest.raises(d.FehlendesReleaseDatum, match="Freigabe"):
        d.release_datum(tmp_path)
    assert d.release_datum(tmp_path, ersatz=date(2026, 1, 1)) == date(2026, 1, 1)
    (tmp_path / "README.md").write_text("# Titel\nkein Datum\n")
    with pytest.raises(d.FehlendesReleaseDatum):
        d.release_datum(tmp_path)
    with pytest.raises(d.FehlendesReleaseDatum):  # defekte Readme: kein Ersatz
        d.release_datum(tmp_path, ersatz=date(2026, 1, 1))


ENTSCHEIDUNGEN = """# Entscheidungen

| Datum | Entscheidung | Grund | verworfen |
|---|---|---|---|
| 2026-11-20 | PETG statt PLA | Wärme | PLA |
| 2026-11-24 | Freigabe Lastenheft und Konzept durch den Kunden | – | – |
| 2026-11-30 | Freigabe Passprobe | – | – |
"""


def test_release_datum_aus_entscheidungen(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "entscheidungen.md").write_text("# Entscheidungen\nFreigabe offen\n")
    with pytest.raises(d.FehlendesReleaseDatum):
        d.release_datum(tmp_path)
    (docs / "entscheidungen.md").write_text(ENTSCHEIDUNGEN)
    assert d.freigabe_datum(docs / "entscheidungen.md") == date(2026, 11, 24)
    assert d.release_datum(tmp_path, ersatz=date(2026, 1, 1)) == date(2026, 11, 24)
    (tmp_path / "README.md").write_text("# T\n\nVersion 2026.12.0 · Stand 2026-12-05\n")
    assert d.release_datum(tmp_path) == date(2026, 12, 5)  # Readme hat Vorrang


def test_unix_zeit() -> None:
    assert d.unix_zeit(date(1970, 1, 2)) == 86400


def test_zip_reproduzierbar(tmp_path: Path) -> None:
    dateien: dict[str, bytes | str] = {"b.txt": "zwei", "a/x.model": b"eins"}
    a, b = tmp_path / "a.3mf", tmp_path / "b.3mf"
    assert d.zip_schreiben(a, dateien, date(2026, 12, 1))
    d.zip_schreiben(b, dict(reversed(list(dateien.items()))), date(2026, 12, 1))
    assert a.read_bytes() == b.read_bytes()
    assert not d.zip_schreiben(a, dateien, date(2026, 12, 1))  # unverändert
    with zipfile.ZipFile(a) as zf:
        infos = zf.infolist()
    assert [i.filename for i in infos] == ["a/x.model", "b.txt"]
    assert all(i.date_time == (2026, 12, 1, 0, 0, 0) for i in infos)
    assert all(i.external_attr == 0o644 << 16 for i in infos)


def test_zip_normalisieren(tmp_path: Path) -> None:
    roh = tmp_path / "roh.3mf"
    with zipfile.ZipFile(roh, "w") as zf:
        zf.writestr(zipfile.ZipInfo("z.txt", (2020, 5, 5, 12, 0, 0)), "z")
        zf.writestr(zipfile.ZipInfo("ordner/", (2020, 5, 5, 12, 0, 0)), "")
        zf.writestr("a.txt", "a")
    ziel = tmp_path / "n.3mf"
    d.zip_normalisieren(roh, date(2026, 12, 1), ziel)
    vergleich = tmp_path / "v.3mf"
    d.zip_schreiben(vergleich, {"a.txt": "a", "z.txt": "z"}, date(2026, 12, 1))
    assert ziel.read_bytes() == vergleich.read_bytes()


STEP = (
    "ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('Open CASCADE Model'),'2;1');\n"
    "FILE_NAME('Open CASCADE Shape Model','2026-12-02T08:15:33',('Author'),(\n"
    "    'Open CASCADE'),'Open CASCADE STEP processor 7.8','Open CASCADE 7.8'\n"
    "  ,'Unknown');\nENDSEC;\n"
)


def test_step_zeitstempel(tmp_path: Path) -> None:
    p = tmp_path / "t.step"
    p.write_text(STEP)
    assert d.step_zeitstempel(p, date(2026, 12, 1))
    text = p.read_text()
    assert "FILE_NAME('Open CASCADE Shape Model','2026-12-01T00:00:00'" in text
    assert not d.step_zeitstempel(p, date(2026, 12, 1))
    d.step_zeitstempel(p, date(2026, 12, 1), name="wuerfel.step")
    assert "FILE_NAME('wuerfel.step','2026-12-01T00:00:00'" in p.read_text()
    p.write_text("kein Kopf")
    with pytest.raises(ValueError):
        d.step_zeitstempel(p, date(2026, 12, 1))


def test_json_schreiben(tmp_path: Path) -> None:
    p = tmp_path / "t.json"
    d.json_schreiben(p, {"b": 1.234567, "a": [-0.00001, (1.0, "ü")], "c": None})
    text = p.read_text(encoding="utf-8")
    assert text.endswith("}\n") and "ü" in text
    assert list(json.loads(text)) == ["a", "b", "c"]
    assert json.loads(text)["b"] == 1.2346
    assert json.loads(text)["a"][0] == 0.0 and "-0.0" not in text
    assert not d.json_schreiben(p, {"c": None, "a": [0.0, [1.0, "ü"]], "b": 1.23456})
