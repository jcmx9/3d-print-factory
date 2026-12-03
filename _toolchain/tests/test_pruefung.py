from __future__ import annotations

import csv
import shutil
import subprocess
from pathlib import Path

import pytest
from toolchain import pruefung as p

TOOLCHAIN = Path(__file__).resolve().parents[1]

DE = """# Teil

Version 2026.12.0 · Stand 2026-12-01 · [English](README.en.md)

## Zweck

```bash
# kein Titel
```

## Teile
### Unterpunkt
"""
EN = DE.replace("Zweck", "Purpose").replace(
    "[English](README.en.md)", "[Deutsch](README.md)"
)


def _stufen(befunde: list[p.Befund]) -> list[str]:
    return [b.stufe for b in befunde]


def test_readme_paritaet(tmp_path: Path) -> None:
    assert _stufen(p.readme_paritaet(tmp_path)) == [p.HINWEIS]  # beide fehlen
    assert _stufen(p.readme_paritaet(tmp_path, gate=True)) == [p.FEHLER]
    (tmp_path / "README.md").write_text(DE)
    b = p.readme_paritaet(tmp_path)
    assert _stufen(b) == [p.HINWEIS] and "README.en.md" in b[0].text
    assert _stufen(p.readme_paritaet(tmp_path, gate=True)) == [p.FEHLER]
    (tmp_path / "README.en.md").write_text(EN)
    assert p.readme_paritaet(tmp_path) == []
    (tmp_path / "README.en.md").write_text(
        EN.replace("### Unterpunkt", "## Unterpunkt")
    )
    assert _stufen(p.readme_paritaet(tmp_path)) == [p.FEHLER]
    (tmp_path / "README.en.md").write_text(
        EN.replace("Stand 2026-12-01", "Stand 2026-12-02")
    )
    assert "Kopfzeile" in p.readme_paritaet(tmp_path)[0].text


def _vorlage(ordner: Path, version: str) -> Path:
    ordner.mkdir(parents=True)
    (ordner / "VERSION").write_text(version + "\n")
    (ordner / "a.py").write_text("A = 1\n")
    (ordner / "tests").mkdir()
    (ordner / "tests" / "test_x.py").write_text("")
    p.manifest_schreiben(ordner)
    return ordner


def test_manifest_format_wie_shasum(tmp_path: Path) -> None:
    o = _vorlage(tmp_path / "v", "2026.12.0")
    text = (o / p.MANIFEST).read_text()
    assert [z.split("  ")[1] for z in text.splitlines()] == ["VERSION", "a.py"]
    if shutil.which("shasum"):
        r = subprocess.run(
            ["shasum", "-a", "256", "-c", p.MANIFEST],
            cwd=o,
            capture_output=True,
            text=True,
            check=False,
        )
        assert r.returncode == 0, r.stdout + r.stderr


def test_vorlagen_abgleich(tmp_path: Path) -> None:
    kopie = _vorlage(tmp_path / "kopie", "2026.12.0")
    assert p.vorlagen_abgleich(kopie, None) == []
    assert p.vorlagen_abgleich(kopie, tmp_path / "gibt-es-nicht") == []
    std = _vorlage(tmp_path / "std", "2026.12.1")
    b = p.vorlagen_abgleich(kopie, std)
    assert _stufen(b) == [p.WARNUNG] and "veraltet" in b[0].text
    gleich = _vorlage(tmp_path / "gleich", "2026.12.0")
    (gleich / "a.py").write_text("A = 2\n")
    p.manifest_schreiben(gleich)
    assert _stufen(p.vorlagen_abgleich(kopie, gleich)) == [p.WARNUNG]
    (kopie / "a.py").write_text("A = 3\n")
    (kopie / "neu.py").write_text("")
    texte = [b.text for b in p.vorlagen_abgleich(kopie, None)]
    assert any("geändert: a.py" in t for t in texte)
    assert any("nicht im Manifest: neu.py" in t for t in texte)
    (kopie / p.MANIFEST).unlink()
    assert _stufen(p.vorlagen_abgleich(kopie, None)) == [p.FEHLER]


def test_eigenes_manifest_aktuell() -> None:
    """Die Toolchain selbst: MANIFEST.sha256 passt zum Inhalt."""
    assert p.vorlagen_abgleich(TOOLCHAIN, None) == []


def test_export_aktuell() -> None:
    stand = {"teile": "t", "platten": "p", "viewer": "v"}
    assert _stufen(p.export_aktuell({}, stand)) == [p.FEHLER]
    assert p.export_aktuell(stand, dict(stand)) == []
    b = p.export_aktuell(stand, {**stand, "viewer": "v2"})
    assert len(b) == 1 and b[0].text.startswith("viewer veraltet")
    assert "uv run build" in b[0].text
    b = p.export_aktuell(stand, {"teile": "t2", "platten": "p2", "viewer": "v"})
    assert [x.text.split()[0] for x in b] == ["platten", "teile"]
    alt = p.export_aktuell({"quellen": "q"}, stand)  # Stand vor 2026.12.1
    assert len(alt) == 3 and all("fehlt im Build-Stand" in x.text for x in alt)
    unvollstaendig = p.export_aktuell(stand, {"teile": "t"})
    assert _stufen(unvollstaendig) == [p.FEHLER, p.FEHLER]


@pytest.mark.skipif(shutil.which("git") is None, reason="git fehlt")
def test_git_stand(tmp_path: Path) -> None:
    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "-q")
    git("config", "user.email", "test@example.invalid")
    git("config", "user.name", "test")
    (tmp_path / "a.txt").write_text("a")
    git("add", "a.txt")
    git("commit", "-qm", "init")
    assert p.git_stand(tmp_path) == []
    (tmp_path / "a.txt").write_text("b")
    assert _stufen(p.git_stand(tmp_path)) == [p.HINWEIS]
    assert _stufen(p.git_stand(tmp_path, gate=True)) == [p.FEHLER]


LASTENHEFT = """# Lastenheft

## Anforderungen

| L-Nr. | Anforderung | Soll | Toleranz | Quelle | Prüfart |
|---|---|---|---|---|---|
| L1 | Breite | 10 mm | ±0,1 | Kunde | Test am Modell |
| L2 | Haptik | angenehm | – | Annahme | Druckprüfung |
| L3 | Farbe | grau | – | Kunde | Review Produktdesigner |
| L4 | Lage | liegend | – | Annahme | Drucklage |
| L5 | Griff | fest | – | Kunde | Test am Modell; Druck: Haptik |
| L6 | Kante | sauber | – | Kunde | Sichtprüfung |
| L10 | Höhe | 5 mm | ±0,1 | Kunde | Messung |

## Auslegungswerte

| V-Nr. | Wert | Quelle |
|---|---|---|
| V1 | Wand 1,2 mm | Statiker |
| V2 | Spiel 0,2 mm | fdm-regeln |

## Sicherheitsklasse

| V9 | nicht im Abschnitt | – |
"""


def test_l_nummern_matrix(tmp_path: Path) -> None:
    lh = tmp_path / "lastenheft.md"
    lh.write_text(LASTENHEFT)
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_masse.py").write_text(
        "def test_breite():  # L1\n    pass\n# L99 L1x\n"
    )
    matrix, befunde = p.l_nummern_matrix(lh, tests)
    zeilen = matrix.splitlines()
    assert zeilen[0].startswith("| L-Nr.") and len(zeilen) == 2 + 7
    assert "| L1 | Test am Modell | test_masse.py | Test |" in matrix
    assert "| L2 | Druckprüfung | – | am Druck/Sicht/Review |" in matrix
    fehler = [b.text.split(":")[0] for b in befunde if b.stufe == p.FEHLER]
    assert fehler == ["L4", "L5", "L10"]
    assert any(b.stufe == p.HINWEIS and "L99" in b.text for b in befunde)
    assert p.exit_code(befunde) == 1


@pytest.mark.parametrize(
    ("pruefart", "erlaubt"),
    [
        ("Druck", True),
        ("Druck: Messung mit Messschieber", True),
        ("Druckprüfung", True),
        ("druckprobe am Teil", True),
        ("Sichtprüfung", True),
        ("Sicht", True),
        ("Review Produktdesigner", True),
        ("REVIEW", True),
        ("Drucklage", False),
        ("Druckzeit", False),
        ("Test am Modell; Druck: Haptik", False),
        ("Prüfung am Druck", False),
        ("Messung am Druck", False),
        ("Reviewer", False),
        ("", False),
    ],
)
def test_ohne_test_erlaubt(pruefart: str, erlaubt: bool) -> None:
    assert p.ohne_test_erlaubt(pruefart) is erlaubt


def test_v_nummern_platten(tmp_path: Path) -> None:
    lh = tmp_path / "lastenheft.md"
    lh.write_text(LASTENHEFT)
    params, platten = tmp_path / "params.py", tmp_path / "platten.py"
    params.write_text("WAND = 1.2  # V1\n")
    platten.write_text("ABSTAND = 5  # V2 (fdm-regeln)\nX = 1  # V7\n")
    texte = [b.text for b in p.v_nummern(lh, [params, platten])]
    assert texte == ["'# V7' in platten.py, fehlt unter „Auslegungswerte“"]
    platten.write_text("ABSTAND = 5\n")
    texte = [b.text for b in p.v_nummern(lh, [params, platten])]
    assert texte == ["V2 im Lastenheft, kein '# V2' in params.py, platten.py"]
    assert p.v_nummern(lh, [params, tmp_path / "fehlt.py"])[0].text.startswith("V2")


def test_v_nummern(tmp_path: Path) -> None:
    lh = tmp_path / "lastenheft.md"
    lh.write_text(LASTENHEFT)
    params = tmp_path / "params.py"
    params.write_text("WAND = 1.2  # V1 (Statiker)\nSPIEL = 0.2  # V2\n")
    assert p.v_nummern(lh, params) == []
    params.write_text("WAND = 1.2  # V1\nV2 = 0.3\nX = 1  # V3\n")
    texte = [b.text for b in p.v_nummern(lh, params)]
    assert len(texte) == 2
    assert texte[0].startswith("V2 im Lastenheft") and "V3" in texte[1]


def test_melden(capsys: pytest.CaptureFixture[str]) -> None:
    p.melden([], "leer")
    p.melden([p.Befund(p.WARNUNG, "x", "w")], "x")
    aus = capsys.readouterr().out
    assert "OK [leer]" in aus and "WARNUNG [x] w" in aus and "OK [x]" in aus


PARAMS = """\
from typing import Final

SCHRAUBE_D: Final[float] = 3.0  # L4
MAGNET_D = 6.0
MAGNET_H = 2
NAME = "M3"
ABGELEITET = MAGNET_D * 2
"""


def test_param_werte(tmp_path: Path) -> None:
    params = tmp_path / "params.py"
    params.write_text(PARAMS + "import sys\nsys.exit(1)\n")  # nie importiert
    werte = p.param_werte(params)
    assert werte["SCHRAUBE_D"] == 3.0 and werte["MAGNET_H"] == 2
    assert werte["NAME"] == "M3" and "ABGELEITET" not in werte


@pytest.mark.parametrize("trenner", [",", ";", "\t"])
def test_zukaufteile(tmp_path: Path, trenner: str) -> None:
    params = tmp_path / "params.py"
    params.write_text(PARAMS)
    zeilen = [
        ["Teil", "Maß", "Parameter", "Preis"],
        ["Schraube", "3", "SCHRAUBE_D", "0,10"],
        ["Magnet", "6,0 mm", "MAGNET_D", "0,30"],
        ["Magnet H", "2.0000000001", "MAGNET_H", ""],
        ["Kleber", "–", "", "2"],
        ["Mutter", "5,5", "MUTTER_SW", ""],
        ["Magnet falsch", "6,1", "MAGNET_D", ""],
        ["Name", "3", "NAME", ""],
        ["Abgeleitet", "12", "ABGELEITET", ""],
        ["Ohne Zahl", "groß", "MAGNET_D", ""],
    ]
    csv_datei = tmp_path / "zukaufteile.csv"
    with csv_datei.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, delimiter=trenner).writerows(zeilen)  # quotet "6,0 mm" bei ","
    befunde = p.zukaufteile(csv_datei, params)
    assert all(b.stufe == p.FEHLER for b in befunde)
    assert [b.text.split(":")[0] for b in befunde] == [
        f"zukaufteile.csv Zeile {n}" for n in (6, 7, 8, 9, 10)
    ]
    assert "MUTTER_SW" in befunde[0].text and "6,1" in befunde[1].text


def test_zukaufteile_ohne_spalte_oder_datei(tmp_path: Path) -> None:
    params = tmp_path / "params.py"
    params.write_text(PARAMS)
    csv_datei = tmp_path / "zukaufteile.csv"
    assert p.zukaufteile(csv_datei, params) == []  # keine Zukaufteile
    csv_datei.write_text("Teil,Maß,Preis\nSchraube,3,0.1\n")
    assert p.zukaufteile(csv_datei, params) == []  # keine Spalte Parameter
    csv_datei.write_text("Teil,Parameter\nSchraube,SCHRAUBE_D\n")
    assert _stufen(p.zukaufteile(csv_datei, params)) == [p.FEHLER]


DRUCKBERICHT = """# Druckbericht

## Platte p01

| Feld | Wert |
|---|---|
| Bambu-Studio-Version | 02.09.02.62 |
"""


def test_bambu_version(tmp_path: Path) -> None:
    db = tmp_path / "druckbericht.md"
    assert _stufen(p.bambu_version(db, "02.09.02.62")) == [p.WARNUNG]
    assert _stufen(p.bambu_version(db, "02.09.02.62", gate=True)) == [p.FEHLER]
    db.write_text("# Druckbericht\nohne Version\n")
    assert _stufen(p.bambu_version(db, "02.09.02.62", gate=True)) == [p.FEHLER]
    db.write_text(DRUCKBERICHT)
    assert p.bambu_version(db, "02.09.02.62", gate=True) == []
    assert p.bambu_version(db, "2.9.2.62", gate=True) == []
    assert _stufen(p.bambu_version(db, "02.10.00.01")) == [p.WARNUNG]
    b = p.bambu_version(db, "02.10.00.01", gate=True)
    assert _stufen(b) == [p.FEHLER] and "02.09.02.62" in b[0].text
    assert _stufen(p.bambu_version(db, None, gate=True)) == [p.HINWEIS]
    db.write_text(DRUCKBERICHT + "\nBambu Studio Version: 02.10.00.01\n")
    assert len(p.bambu_version(db, "02.10.00.01", gate=True)) == 1


def test_standard_stand(tmp_path: Path) -> None:
    std = tmp_path / "std"
    std.mkdir()
    (std / "VERSION").write_text("2026.12.0\n")
    proj = tmp_path / "proj"
    (proj / "docs").mkdir(parents=True)
    assert p.standard_stand(proj, std)[0].stufe == p.FEHLER  # fehlt
    (proj / "docs" / "standard.txt").write_text("2026.11.0\n")
    befunde = p.standard_stand(proj, std)
    assert befunde[0].stufe == p.FEHLER and "Migration" in befunde[0].text
    (proj / "docs" / "standard.txt").write_text("2026.12.0\n")
    assert p.standard_stand(proj, std) == []
    assert p.standard_stand(proj, tmp_path / "nichts")[0].stufe == p.HINWEIS


def _slice(status: str = "offen", basis: str = "abc1234", extra: str = "") -> str:
    return (
        "# Slice 1\n\n"
        "- **Ziel:** Halter tragen\n"
        "- **Spec:** docs/lastenheft.md L1\n"
        "- **Scope:** src/demo/teile/halter.py\n"
        "- **Abnahme:** `uv run check`\n"
        f"- **Basis:** {basis}\n"
        f"- **Status:** {status}\n" + extra
    )


def test_slices_ohne_ordner_und_ohne_git(tmp_path: Path) -> None:
    b = p.slices(tmp_path)
    assert _stufen(b) == [p.HINWEIS] and "keine Slices" in b[0].text
    ordner = tmp_path / "docs" / "slices"
    ordner.mkdir(parents=True)
    (ordner / "s1.md").write_text(_slice())
    if shutil.which("git") is None or (
        subprocess.run(
            ["git", "rev-parse", "--git-dir"],
            cwd=tmp_path,
            capture_output=True,
            check=False,
        ).returncode
        == 0
    ):
        pytest.skip("tmp_path liegt in einem Git-Repository oder git fehlt")
    b = p.slices(tmp_path)
    assert _stufen(b) == [p.HINWEIS] and "ungeprüft" in b[0].text


def test_slices_felder(tmp_path: Path) -> None:
    ordner = tmp_path / "docs" / "slices"
    ordner.mkdir(parents=True)
    (ordner / "a.md").write_text(_slice().replace("- **Scope:**", "- Scope:"))
    (ordner / "b.md").write_text(_slice(status="erledigt"))
    (ordner / "c.md").write_text(
        _slice().replace("`uv run check`", "läuft durch").replace("abc1234", "neu")
    )
    (ordner / "d.md").write_text(_slice(status="fertig"))
    texte = [x.text for x in p.slices(tmp_path) if x.stufe == p.FEHLER]
    assert "docs/slices/a.md: Feld 'Scope' fehlt" in texte
    assert any(t.startswith("docs/slices/b.md: Status 'erledigt'") for t in texte)
    assert "docs/slices/c.md: Abnahme ohne Befehl in Backticks" in texte
    assert "docs/slices/c.md: Basis ohne Commit-Hash" in texte
    assert any(t.startswith("docs/slices/d.md: Status fertig ohne") for t in texte)


@pytest.mark.skipif(shutil.which("git") is None, reason="git fehlt")
def test_slices_git(tmp_path: Path) -> None:
    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=tmp_path, check=True, capture_output=True, text=True
        ).stdout.strip()

    git("init", "-q")
    git("config", "user.email", "test@example.invalid")
    git("config", "user.name", "test")
    (tmp_path / "a.txt").write_text("a")
    git("add", "a.txt")
    git("commit", "-qm", "init")
    basis = git("rev-parse", "HEAD")
    ordner = tmp_path / "docs" / "slices"
    ordner.mkdir(parents=True)
    datei = ordner / "s1.md"
    datei.write_text(_slice(basis=basis[:7]))
    assert p.slices(tmp_path) == []
    datei.write_text(_slice("fertig", basis, f"- **Commit:** {basis[:10]}\n"))
    assert p.slices(tmp_path) == []
    datei.write_text(_slice("fertig", basis, "- **Commit:** deadbeef00\n"))
    b = p.slices(tmp_path)
    assert _stufen(b) == [p.FEHLER] and "Commit deadbeef00 nicht im Git" in b[0].text
    datei.write_text(_slice(basis="0000000"))
    assert "Basis 0000000 nicht im Git" in p.slices(tmp_path)[0].text


def test_phasen(tmp_path: Path) -> None:
    assert p.phasen(tmp_path) == []
    (tmp_path / "export" / "3MF" / "single").mkdir(parents=True)
    assert p.phasen(tmp_path) == []  # leere Ordner sind keine Druckdaten
    (tmp_path / "export" / "3MF" / "single" / "halter.3mf").write_bytes(b"x")
    b = p.phasen(tmp_path)
    assert _stufen(b) == [p.FEHLER]
    assert b[0].text == "Druckdaten ohne Freigabe von Lastenheft und Entwurf"
    (tmp_path / "docs").mkdir()
    ent = tmp_path / "docs" / "entscheidungen.md"
    ent.write_text("| 2026-12-03 | Konzept | … |\n")
    assert _stufen(p.phasen(tmp_path)) == [p.FEHLER]
    ent.write_text("| 2026-12-03 | Freigabe Lastenheft und Entwurf: ausstehend |\n")
    assert p.phasen(tmp_path)[0].stufe == p.FEHLER  # ohne Commit-Hash
    ent.write_text(
        "| 2026-12-03 | Freigabe Lastenheft und Entwurf, Commit 1b8e008 | Kunde |\n"
    )
    assert p.phasen(tmp_path) == []
