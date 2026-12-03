"""Bausteine für ``uv run check``.

Jede Prüfung liefert eine Liste von :class:`Befund` (Stufe ``fehler``, ``warnung`` oder
``hinweis``). :func:`melden` gibt sie aus, :func:`exit_code` macht daraus den
Rückgabewert (1 bei mindestens einem Fehler). Prüfungen mit ``gate``-Parameter melden
im Gate-Modus (``uv run check --gate``, vor Druckfreigabe und Release) als Fehler, was
sonst nur Hinweis oder Warnung ist.
"""

from __future__ import annotations

import ast
import csv
import re
import subprocess
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from .cache import IGNORIERT, IGNORIERTE_ENDUNGEN, STAND_SCHLUESSEL, datei_sha

FEHLER = "fehler"
WARNUNG = "warnung"
HINWEIS = "hinweis"

MANIFEST = "MANIFEST.sha256"
#: Standardort der Vorlagen (nur gelesen).
STANDARD = Path.home() / "3D-Druck"


@dataclass(frozen=True)
class Befund:
    stufe: str
    pruefung: str
    text: str

    def __str__(self) -> str:
        return f"{self.stufe.upper()} [{self.pruefung}] {self.text}"


def melden(befunde: Iterable[Befund], pruefung: str = "") -> list[Befund]:
    """Gibt die Befunde aus; ohne Befund eine OK-Zeile. Rückgabe: die Befunde."""
    liste = list(befunde)
    for b in liste:
        print(b, flush=True)
    if pruefung and not any(b.stufe == FEHLER for b in liste):
        print(f"OK [{pruefung}]", flush=True)
    return liste


def exit_code(befunde: Iterable[Befund]) -> int:
    return 1 if any(b.stufe == FEHLER for b in befunde) else 0


# ---------------------------------------------------------------------------
# README-Parität
# ---------------------------------------------------------------------------

_KOPF = re.compile(r"Version\s+(\S+)\s*·\s*Stand\s+(\d{4}-\d{2}-\d{2})")


def ueberschriften(datei: Path) -> list[int]:
    """Ebenen der Markdown-Überschriften, Codeblöcke ausgenommen."""
    ebenen: list[int] = []
    im_code = False
    for zeile in datei.read_text(encoding="utf-8").splitlines():
        if zeile.lstrip().startswith(("```", "~~~")):
            im_code = not im_code
        elif not im_code and (m := re.match(r"^(#{1,6})\s+\S", zeile)):
            ebenen.append(len(m.group(1)))
    return ebenen


def readme_paritaet(wurzel: Path, gate: bool = False) -> list[Befund]:
    """``README.md`` und ``README.en.md``: gleiche Anzahl und Ebenen der
    Überschriften, gleiche Version und gleicher Stand in der Kopfzeile.

    Fehlt eine der beiden: Hinweis (Erstanlage, die Readmes schreibt der
    Engineer), im Gate-Modus Fehler."""
    p = "readme"
    de, en = wurzel / "README.md", wurzel / "README.en.md"
    fehlend = [d.name for d in (de, en) if not d.is_file()]
    if fehlend:
        return [Befund(FEHLER if gate else HINWEIS, p, f"fehlt: {', '.join(fehlend)}")]
    befunde: list[Befund] = []
    a, b = ueberschriften(de), ueberschriften(en)
    if len(a) != len(b):
        befunde.append(Befund(FEHLER, p, f"Überschriften: DE {len(a)}, EN {len(b)}"))
    for i, (x, y) in enumerate(zip(a, b, strict=False), start=1):
        if x != y:
            befunde.append(Befund(FEHLER, p, f"Überschrift {i}: Ebene DE {x} ≠ EN {y}"))
    kopf_de = _KOPF.search(de.read_text(encoding="utf-8"))
    kopf_en = _KOPF.search(en.read_text(encoding="utf-8"))
    if kopf_de and kopf_en and kopf_de.groups() != kopf_en.groups():
        befunde.append(
            Befund(
                FEHLER, p, f"Kopfzeile: DE {kopf_de.groups()} ≠ EN {kopf_en.groups()}"
            )
        )
    return befunde


# ---------------------------------------------------------------------------
# Vorlagen (Toolchain, Viewer)
# ---------------------------------------------------------------------------


def manifest_dateien(ordner: Path) -> list[Path]:
    """Dateien, die ins Manifest gehören: alles außer dem Manifest selbst, ``tests/``
    und Interpreter-/Werkzeugresten."""
    ergebnis: list[Path] = []
    for p in sorted(ordner.rglob("*")):
        rel = p.relative_to(ordner)
        if not p.is_file() or rel.as_posix() == MANIFEST or rel.parts[0] == "tests":
            continue
        if any(t in IGNORIERT for t in rel.parts) or p.suffix in IGNORIERTE_ENDUNGEN:
            continue
        ergebnis.append(p)
    return sorted(ergebnis, key=lambda p: p.relative_to(ordner).as_posix())


def manifest_text(ordner: Path) -> str:
    """Manifest im Format von ``shasum -a 256`` (zwei Leerzeichen), sortiert."""
    return "".join(
        f"{datei_sha(p)}  {p.relative_to(ordner).as_posix()}\n"
        for p in manifest_dateien(ordner)
    )


def manifest_schreiben(ordner: Path) -> Path:
    ziel = ordner / MANIFEST
    ziel.write_text(manifest_text(ordner), encoding="utf-8")
    return ziel


def manifest_lesen(datei: Path) -> dict[str, str]:
    eintraege: dict[str, str] = {}
    for zeile in datei.read_text(encoding="utf-8").splitlines():
        if zeile.strip():
            h, _, name = zeile.partition("  ")
            eintraege[name.strip()] = h.strip()
    return eintraege


def _calver(text: str) -> tuple[int, ...]:
    try:
        return tuple(int(t) for t in text.strip().split("."))
    except ValueError:
        return ()


def vorlagen_abgleich(kopie: Path, standard: Path | None) -> list[Befund]:
    """Projektkopie einer Vorlage prüfen.

    * Kopie gegen ihr eigenes ``MANIFEST.sha256``: fehlende, geänderte oder
      zusätzliche Dateien → Fehler (die Kopie wird nie von Hand geändert).
    * Gegen den Standard-Ordner (nur wenn er existiert): neuere ``VERSION`` →
      Warnung „veraltet“; gleiche Version, aber anderes Manifest → Warnung.
    """
    p = f"vorlage {kopie.name}"
    manifest = kopie / MANIFEST
    if not manifest.is_file():
        return [Befund(FEHLER, p, f"{manifest} fehlt")]
    soll = manifest_lesen(manifest)
    ist = {
        d.relative_to(kopie).as_posix(): datei_sha(d) for d in manifest_dateien(kopie)
    }
    befunde: list[Befund] = []
    for name in sorted(soll.keys() - ist.keys()):
        befunde.append(Befund(FEHLER, p, f"fehlt: {name}"))
    for name in sorted(ist.keys() - soll.keys()):
        befunde.append(Befund(FEHLER, p, f"nicht im Manifest: {name}"))
    for name in sorted(soll.keys() & ist.keys()):
        if soll[name] != ist[name]:
            befunde.append(
                Befund(FEHLER, p, f"geändert: {name} (Kopie nie bearbeiten)")
            )
    if standard is None or not standard.is_dir():
        return befunde
    v_kopie = (kopie / "VERSION").read_text(encoding="utf-8").strip()
    v_std_datei = standard / "VERSION"
    v_std = (
        v_std_datei.read_text(encoding="utf-8").strip() if v_std_datei.is_file() else ""
    )
    if _calver(v_std) > _calver(v_kopie):
        befunde.append(
            Befund(
                WARNUNG, p, f"veraltet: Kopie {v_kopie}, Standard {v_std} ({standard})"
            )
        )
    elif (
        v_std == v_kopie
        and (standard / MANIFEST).is_file()
        and manifest_lesen(standard / MANIFEST) != soll
    ):
        befunde.append(
            Befund(
                WARNUNG, p, f"Version {v_kopie} gleich, Inhalt anders als {standard}"
            )
        )
    return befunde


# ---------------------------------------------------------------------------
# Export aktuell, Git-Stand
# ---------------------------------------------------------------------------


#: Was ein veralteter Stand-Schlüssel betrifft (für die Meldung).
STAND_BEDEUTUNG = {
    "teile": "STEP/STL/Einzel-3MF",
    "platten": "Batch-3MF, Slicen, teile.json, Teileverzeichnis",
    "viewer": "export/web",
}


def standard_stand(wurzel: Path, standard: Path | None = STANDARD) -> list[Befund]:
    """Arbeitet das Projekt nach der aktuellen Standard-Version?

    ``docs/standard.txt`` im Projekt nennt die Version, nach der es migriert und
    reviewt ist; ``VERSION`` im Standard-Ordner die aktuelle. Fehlt die
    Projektdatei oder ist sie älter → Fehler (Migration laut ``MIGRATION.md``, siehe
    ``CLAUDE.md``, „Continuous Improvement Process“). Fehlt der Standard-Ordner
    → Hinweis.
    """
    p = "standard"
    if standard is None or not (standard / "VERSION").is_file():
        return [Befund(HINWEIS, p, "Standard-Ordner nicht gefunden, nicht geprüft")]
    v_std = (standard / "VERSION").read_text(encoding="utf-8").strip()
    datei = wurzel / "docs" / "standard.txt"
    if not datei.is_file():
        return [Befund(FEHLER, p, f"docs/standard.txt fehlt; Standard ist {v_std}")]
    v_proj = datei.read_text(encoding="utf-8").strip()
    if _calver(v_std) > _calver(v_proj):
        return [
            Befund(
                FEHLER,
                p,
                f"Projekt auf Standard {v_proj}, aktuell {v_std}: "
                "Migration laut MIGRATION.md nötig",
            )
        ]
    return []


def export_aktuell(
    stand: Mapping[str, str], aktuell: Mapping[str, str]
) -> list[Befund]:
    """Schlüssel des letzten Builds (``Cache.stand_lesen()``) gegen die aktuellen
    (``cache.stand_schluessel(…)``): ``teile``, ``platten``, ``viewer``.

    Je veraltetem oder fehlendem Schlüssel ein Fehler mit Name und Bedeutung."""
    p = "export"
    if not stand:
        return [Befund(FEHLER, p, "kein Build-Stand gefunden – uv run build")]
    befunde: list[Befund] = []
    for k in sorted(set(aktuell) | set(STAND_SCHLUESSEL)):
        was = STAND_BEDEUTUNG.get(k, k)
        if k not in aktuell:
            befunde.append(
                Befund(FEHLER, p, f"{k}: aktueller Schlüssel nicht übergeben")
            )
        elif k not in stand:
            befunde.append(
                Befund(FEHLER, p, f"{k} fehlt im Build-Stand ({was}) – uv run build")
            )
        elif stand[k] != aktuell[k]:
            befunde.append(Befund(FEHLER, p, f"{k} veraltet ({was}) – uv run build"))
    return befunde


def git_stand(wurzel: Path, gate: bool = False) -> list[Befund]:
    """Nicht committete Änderungen: Hinweis, im Gate-Modus Fehler."""
    p = "git"
    try:
        r = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=wurzel,
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return [Befund(FEHLER if gate else HINWEIS, p, "git nicht gefunden")]
    if r.returncode != 0:
        return [
            Befund(
                FEHLER if gate else HINWEIS, p, f"kein Git-Stand: {r.stderr.strip()}"
            )
        ]
    zeilen = [z for z in r.stdout.splitlines() if z.strip()]
    if not zeilen:
        return []
    auszug = "; ".join(z.strip() for z in zeilen[:8]) + (
        " …" if len(zeilen) > 8 else ""
    )
    return [
        Befund(
            FEHLER if gate else HINWEIS, p, f"{len(zeilen)} nicht committet: {auszug}"
        )
    ]


# ---------------------------------------------------------------------------
# Lastenheft: L-Nummern und Auslegungswerte
# ---------------------------------------------------------------------------

#: Prüfarten, die ohne Test am Modell zulässig sind: Die Prüfart *beginnt* mit dem
#: ganzen Wort „Druck“, „Sicht“ oder „Review“ bzw. „Druckprüfung“, „Druckprobe“,
#: „Druckkontrolle“, „Sichtprüfung“, „Sichtprobe“, „Sichtkontrolle“ (ohne Groß/Klein).
#: Nicht: „Drucklage“ (kein Prüfverfahren), „Test am Modell; Druck: …“ oder „Messung
#: am Druck“ – dort das Verfahren voranstellen („Druck: Messung …“).
OHNE_TEST_ERLAUBT = re.compile(
    r"\s*(?:(?:druck|sicht)(?:prüfung|probe|kontrolle)?|review)\b", re.IGNORECASE
)


def ohne_test_erlaubt(
    pruefart: str, muster: re.Pattern[str] = OHNE_TEST_ERLAUBT
) -> bool:
    """True, wenn die Prüfart laut :data:`OHNE_TEST_ERLAUBT` keinen Test braucht."""
    return muster.match(pruefart) is not None


def _zellen(zeile: str) -> list[str]:
    return [z.strip() for z in zeile.strip().strip("|").split("|")]


def lastenheft_tabellen(text: str, praefix: str) -> dict[str, dict[str, str]]:
    """Zeilen aller Markdown-Tabellen, deren erste Spalte ``<praefix><n>`` ist.

    Ergebnis: Nummer → {Spaltenkopf: Wert}. Die Kopfzeile ist die letzte
    Tabellenzeile vor der Trennzeile ``|---|``.
    """
    zeilen = text.splitlines()
    ergebnis: dict[str, dict[str, str]] = {}
    kopf: list[str] = []
    for i, zeile in enumerate(zeilen):
        if not zeile.lstrip().startswith("|"):
            kopf = []
            continue
        zellen = _zellen(zeile)
        if all(re.fullmatch(r":?-{2,}:?", z) for z in zellen if z):
            kopf = _zellen(zeilen[i - 1]) if i else []
            continue
        if kopf and re.fullmatch(rf"{praefix}\d+", zellen[0]):
            ergebnis[zellen[0]] = dict(zip(kopf, zellen, strict=False))
    return ergebnis


def _abschnitt(text: str, titel: str) -> str:
    """Text unter einer Überschrift, die ``titel`` enthält, bis zur nächsten gleich
    hohen oder höheren Überschrift."""
    zeilen = text.splitlines()
    for i, zeile in enumerate(zeilen):
        m = re.match(r"^(#{1,6})\s+(.*)", zeile)
        if m and titel.lower() in m.group(2).lower():
            ebene = len(m.group(1))
            rest: list[str] = []
            for z in zeilen[i + 1 :]:
                n = re.match(r"^(#{1,6})\s", z)
                if n and len(n.group(1)) <= ebene:
                    break
                rest.append(z)
            return "\n".join(rest)
    return ""


def _nr(s: str) -> int:
    return int(re.sub(r"\D", "", s) or 0)


def verweise_in_tests(tests: Path, praefix: str = "L") -> dict[str, list[str]]:
    """Nummer → Testdateien, die ``<praefix><n>`` als ganzes Wort nennen."""
    verweise: dict[str, list[str]] = {}
    if not tests.is_dir():
        return verweise
    for datei in sorted(tests.rglob("*.py")):
        text = datei.read_text(encoding="utf-8")
        for nr in sorted(set(re.findall(rf"\b{praefix}\d+\b", text))):
            verweise.setdefault(nr, []).append(datei.relative_to(tests).as_posix())
    return verweise


def l_nummern_matrix(
    lastenheft: Path,
    tests: Path,
    muster: re.Pattern[str] = OHNE_TEST_ERLAUBT,
) -> tuple[str, list[Befund]]:
    """Matrix L-Nummer × Prüfart × Tests als Markdown-Tabelle und Befunde.

    Fehler: L-Nummer ohne Verweis in ``tests/`` und ohne Prüfart, die laut ``muster``
    (:data:`OHNE_TEST_ERLAUBT`) ohne Test auskommt. Hinweis: Test nennt eine L-Nummer, die es im
    Lastenheft nicht gibt.
    """
    p = "l-nummern"
    if not lastenheft.is_file():
        return "", [Befund(FEHLER, p, f"{lastenheft} fehlt")]
    eintraege = lastenheft_tabellen(lastenheft.read_text(encoding="utf-8"), "L")
    verweise = verweise_in_tests(tests, "L")
    zeilen = ["| L-Nr. | Prüfart | Tests | Ergebnis |", "|---|---|---|---|"]
    befunde: list[Befund] = []
    for nr in sorted(eintraege, key=_nr):
        pruefart = next(
            (w for k, w in eintraege[nr].items() if k.lower().startswith("prüfart")), ""
        )
        dateien = verweise.get(nr, [])
        erlaubt = ohne_test_erlaubt(pruefart, muster)
        ok = bool(dateien) or erlaubt
        ergebnis = (
            "Test" if dateien else ("am Druck/Sicht/Review" if erlaubt else "FEHLT")
        )
        zeilen.append(
            f"| {nr} | {pruefart or '–'} | {', '.join(dateien) or '–'} | {ergebnis} |"
        )
        if not ok:
            befunde.append(
                Befund(FEHLER, p, f"{nr}: kein Test und Prüfart {pruefart or '–'!r}")
            )
    for nr in sorted(verweise.keys() - eintraege.keys(), key=_nr):
        befunde.append(
            Befund(
                HINWEIS, p, f"{nr} in {', '.join(verweise[nr])}, fehlt im Lastenheft"
            )
        )
    return "\n".join(zeilen) + "\n", befunde


def v_nummern(lastenheft: Path, quellen: Path | Sequence[Path]) -> list[Befund]:
    """Auslegungswerte ``V<n>`` (Tabelle im Lastenheft-Abschnitt „Auslegungswerte“)
    gegen Kommentare ``# V<n>`` in ``quellen`` (``params.py`` und ``platten.py``):
    beide Richtungen müssen stimmen. Fehlende Quelldateien werden übersprungen."""
    p = "v-nummern"
    if not lastenheft.is_file():
        return [Befund(FEHLER, p, f"{lastenheft} fehlt")]
    dateien = [quellen] if isinstance(quellen, Path) else list(quellen)
    namen = ", ".join(d.name for d in dateien)
    abschnitt = _abschnitt(lastenheft.read_text(encoding="utf-8"), "Auslegungswerte")
    soll = set(lastenheft_tabellen(abschnitt, "V"))
    ist: dict[str, list[str]] = {}
    for datei in dateien:
        if not datei.is_file():
            continue
        for zeile in datei.read_text(encoding="utf-8").splitlines():
            if "#" in zeile:
                for nr in re.findall(r"\bV\d+\b", zeile.split("#", 1)[1]):
                    if datei.name not in ist.setdefault(nr, []):
                        ist[nr].append(datei.name)
    befunde = [
        Befund(FEHLER, p, f"{nr} im Lastenheft, kein '# {nr}' in {namen}")
        for nr in sorted(soll - ist.keys(), key=_nr)
    ]
    befunde += [
        Befund(
            FEHLER,
            p,
            f"'# {nr}' in {', '.join(ist[nr])}, fehlt unter „Auslegungswerte“",
        )
        for nr in sorted(ist.keys() - soll, key=_nr)
    ]
    return befunde


# ---------------------------------------------------------------------------
# Zukaufteile gegen params.py, Bambu-Version im Druckbericht
# ---------------------------------------------------------------------------

#: Toleranz für den Vergleich „Maß“ (CSV) gegen den Parameterwert.
TOLERANZ_ZUKAUF = 1e-6
_ZAHL = re.compile(r"[-+]?\d+(?:[.,]\d+)?")


def param_werte(params: Path) -> dict[str, object]:
    """Werte der Zuweisungen auf oberster Ebene von ``params.py`` (``NAME = …`` und
    ``NAME: typ = …``), per :func:`ast.literal_eval` – nie per Import. Nicht als
    Literal auswertbare Ausdrücke fehlen im Ergebnis."""
    baum = ast.parse(params.read_text(encoding="utf-8"), filename=str(params))
    werte: dict[str, object] = {}
    for knoten in baum.body:
        ziele: list[ast.expr]
        if isinstance(knoten, ast.Assign):
            ziele, wert = knoten.targets, knoten.value
        elif isinstance(knoten, ast.AnnAssign) and knoten.value is not None:
            ziele, wert = [knoten.target], knoten.value
        else:
            continue
        try:
            ergebnis = ast.literal_eval(wert)
        except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
            continue
        for z in ziele:
            if isinstance(z, ast.Name):
                werte[z.id] = ergebnis
    return werte


def _zahl_aus(text: str) -> float | None:
    """Erste Zahl im Text, Dezimalkomma erlaubt (``"3,2 mm"`` → 3.2)."""
    m = _ZAHL.search(text)
    return float(m.group(0).replace(",", ".")) if m else None


def _spalte(kopf: Sequence[str], name: str) -> str | None:
    return next((k for k in kopf if k.strip().lower() == name.lower()), None)


def zukaufteile(csv_datei: Path, params: Path) -> list[Befund]:
    """``docs/zukaufteile.csv`` gegen ``params.py``.

    Spalte „Parameter“ (optional) nennt einen Parameter in ``params.py``, Spalte „Maß“
    den Wert (erste Zahl, Dezimalkomma erlaubt). Fehler: Parameter fehlt oder ist kein
    Literal, „Maß“ ohne Zahl, Wert weicht um mehr als :data:`TOLERANZ_ZUKAUF` ab. Zeilen
    mit leerer oder ohne Spalte „Parameter“ werden übersprungen. Fehlt die CSV, gibt es
    nichts zu prüfen. Trennzeichen ``,`` ``;`` oder Tab (erkannt).
    """
    p = "zukaufteile"
    if not csv_datei.is_file():
        return []
    text = csv_datei.read_text(encoding="utf-8-sig")
    try:
        dialekt: type[csv.Dialect] | csv.Dialect = csv.Sniffer().sniff(
            text.split("\n", 1)[0], delimiters=",;\t"
        )
    except csv.Error:
        dialekt = csv.excel
    leser = csv.DictReader(text.splitlines(), dialect=dialekt)
    kopf = list(leser.fieldnames or [])
    sp_param, sp_mass = _spalte(kopf, "Parameter"), _spalte(kopf, "Maß")
    if sp_param is None:
        return []
    if sp_mass is None:
        return [Befund(FEHLER, p, f"{csv_datei.name}: Spalte 'Parameter' ohne 'Maß'")]
    if not params.is_file():
        return [Befund(FEHLER, p, f"{params} fehlt")]
    werte = param_werte(params)
    befunde: list[Befund] = []
    for nr, zeile in enumerate(leser, start=2):
        name = (zeile.get(sp_param) or "").strip()
        if not name:
            continue
        ort = f"{csv_datei.name} Zeile {nr}"
        mass_text = (zeile.get(sp_mass) or "").strip()
        if name not in werte:
            befunde.append(
                Befund(FEHLER, p, f"{ort}: {name} nicht (als Literal) in {params.name}")
            )
            continue
        wert, soll = werte[name], _zahl_aus(mass_text)
        if soll is None:
            befunde.append(Befund(FEHLER, p, f"{ort}: Maß {mass_text!r} ohne Zahl"))
        elif isinstance(wert, bool) or not isinstance(wert, int | float):
            befunde.append(
                Befund(FEHLER, p, f"{ort}: {name} = {wert!r} ist keine Zahl")
            )
        elif abs(float(wert) - soll) > TOLERANZ_ZUKAUF:
            befunde.append(
                Befund(
                    FEHLER, p, f"{ort}: Maß {mass_text!r} ≠ {name} = {wert!r} (params)"
                )
            )
    return befunde


_BAMBU_VERSION = re.compile(r"Bambu[- ]?Studio[- ]?Version[^\d\n]*(\d+(?:\.\d+)+)")


def _version_tupel(text: str) -> tuple[int, ...]:
    return tuple(int(t) for t in text.split("."))


def bambu_version(
    druckbericht: Path, installiert: str | None, gate: bool = False
) -> list[Befund]:
    """„Bambu-Studio-Version“ im Druckbericht gegen die installierte Version
    (``bambu.version(bambu.finden())``).

    Verglichen wird numerisch je Feld (``02.09.02.62`` = ``2.9.2.62``); jede genannte
    Version muss passen. Abweichung, fehlender Druckbericht oder fehlender Eintrag:
    Warnung, im Gate-Modus Fehler. Ohne installiertes Bambu Studio: Hinweis."""
    p = "bambu-version"
    stufe = FEHLER if gate else WARNUNG
    if not druckbericht.is_file():
        return [Befund(stufe, p, f"{druckbericht} fehlt")]
    genannt = sorted(
        set(_BAMBU_VERSION.findall(druckbericht.read_text(encoding="utf-8")))
    )
    if not genannt:
        return [Befund(stufe, p, f"{druckbericht.name}: 'Bambu-Studio-Version' fehlt")]
    if installiert is None:
        return [
            Befund(
                HINWEIS, p, f"Bambu Studio nicht installiert, Druckbericht {genannt}"
            )
        ]
    try:
        ist = _version_tupel(installiert)
    except ValueError:
        return [Befund(stufe, p, f"installierte Version {installiert!r} unlesbar")]
    return [
        Befund(
            stufe,
            p,
            f"{druckbericht.name}: {v}, installiert {installiert} – neu slicen und "
            "Druckbericht nachführen",
        )
        for v in genannt
        if _version_tupel(v) != ist
    ]


# ---------------------------------------------------------------------------
# Slices und Phasen
# ---------------------------------------------------------------------------

#: Pflichtfelder einer Slice-Datei ``docs/slices/*.md`` (Aufzählungszeilen).
SLICE_FELDER = ("Ziel", "Spec", "Scope", "Abnahme", "Basis", "Status")
SLICE_STATUS = ("offen", "in Arbeit", "Review", "fertig")
_SLICE_FELD = re.compile(r"^\s*[-*]\s+\*\*([^*:]+):\*\*[ \t]*(.*)$", re.MULTILINE)
_HASH = re.compile(r"\b[0-9a-fA-F]{7,40}\b")
_BEFEHL = re.compile(r"`[^`\n]*\S[^`\n]*`")


def _slice_felder(text: str) -> dict[str, str]:
    """Feldname → Wert der ersten Zeile ``- **Feld:** Wert``."""
    felder: dict[str, str] = {}
    for m in _SLICE_FELD.finditer(text):
        felder.setdefault(m.group(1).strip(), m.group(2).strip())
    return felder


def _git_commit_vorhanden(wurzel: Path, hashwert: str) -> bool | None:
    """True/False: Commit existiert im Repository von ``wurzel``; None: kein Git."""
    try:
        repo = subprocess.run(
            ["git", "rev-parse", "--git-dir"],
            cwd=wurzel,
            capture_output=True,
            text=True,
            check=False,
        )
        if repo.returncode != 0:
            return None
        r = subprocess.run(
            ["git", "cat-file", "-e", f"{hashwert}^{{commit}}"],
            cwd=wurzel,
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return None
    return r.returncode == 0


def slices(wurzel: Path) -> list[Befund]:
    """Slice-Dateien ``docs/slices/*.md`` prüfen.

    Pflichtfelder (Aufzählungszeilen ``- **Feld:** Wert``, nicht leer):
    :data:`SLICE_FELDER`. Fehler: Feld fehlt, Status nicht in
    :data:`SLICE_STATUS`, Abnahme ohne Befehl in Backticks, Basis ohne Hash,
    Status „fertig“ ohne ``- **Commit:**`` mit Hash (7–40 Hex), Hash nicht im Git
    (``git cat-file -e <hash>^{commit}``). Ohne Git: Hinweis, Hashes ungeprüft.
    Ohne ``docs/slices``: Hinweis „keine Slices“."""
    p = "slices"
    ordner = wurzel / "docs" / "slices"
    dateien = sorted(ordner.glob("*.md")) if ordner.is_dir() else []
    if not dateien:
        return [Befund(HINWEIS, p, "keine Slices (docs/slices/*.md)")]
    befunde: list[Befund] = []
    ohne_git = False
    for datei in dateien:
        name = f"docs/slices/{datei.name}"
        felder = _slice_felder(datei.read_text(encoding="utf-8"))
        for feld in SLICE_FELDER:
            if not felder.get(feld):
                befunde.append(Befund(FEHLER, p, f"{name}: Feld '{feld}' fehlt"))
        status = felder.get("Status", "")
        if status and status not in SLICE_STATUS:
            befunde.append(
                Befund(
                    FEHLER,
                    p,
                    f"{name}: Status {status!r} unbekannt ({' | '.join(SLICE_STATUS)})",
                )
            )
        abnahme = felder.get("Abnahme", "")
        if abnahme and not _BEFEHL.search(abnahme):
            befunde.append(
                Befund(FEHLER, p, f"{name}: Abnahme ohne Befehl in Backticks")
            )
        hashes: list[tuple[str, str]] = []
        basis = felder.get("Basis", "")
        if basis:
            if m := _HASH.search(basis):
                hashes.append(("Basis", m.group(0)))
            else:
                befunde.append(Befund(FEHLER, p, f"{name}: Basis ohne Commit-Hash"))
        if status == "fertig":
            commit = felder.get("Commit", "")
            if m := _HASH.search(commit):
                hashes.append(("Commit", m.group(0)))
            else:
                befunde.append(
                    Befund(
                        FEHLER,
                        p,
                        f"{name}: Status fertig ohne '- **Commit:**' mit Hash",
                    )
                )
        for feld, hashwert in hashes:
            vorhanden = _git_commit_vorhanden(wurzel, hashwert)
            if vorhanden is None:
                ohne_git = True
            elif not vorhanden:
                befunde.append(
                    Befund(FEHLER, p, f"{name}: {feld} {hashwert} nicht im Git")
                )
    if ohne_git:
        befunde.append(Befund(HINWEIS, p, "kein Git-Repository, Hashes ungeprüft"))
    return befunde


#: Pflichteintrag in ``docs/entscheidungen.md``, bevor Druckdaten entstehen.
FREIGABE_ENTWURF = "Freigabe Lastenheft und Entwurf"


def phasen(wurzel: Path) -> list[Befund]:
    """Phasenfolge: Druckdaten (Dateien unter ``export/3MF/``) erst nach der
    Freigabe von Lastenheft und Entwurf (eine Zeile in ``docs/entscheidungen.md``
    mit :data:`FREIGABE_ENTWURF` und Commit-Hash), sonst Fehler. Ohne ``export/3MF``: nichts."""
    ordner = wurzel / "export" / "3MF"
    if not ordner.is_dir() or not any(d.is_file() for d in ordner.rglob("*")):
        return []
    entscheidungen = wurzel / "docs" / "entscheidungen.md"
    if entscheidungen.is_file():
        for zeile in entscheidungen.read_text(encoding="utf-8").splitlines():
            if FREIGABE_ENTWURF.lower() in zeile.lower() and re.search(
                r"\b[0-9a-f]{7,40}\b", zeile
            ):
                return []
    return [
        Befund(FEHLER, "phasen", "Druckdaten ohne Freigabe von Lastenheft und Entwurf")
    ]
