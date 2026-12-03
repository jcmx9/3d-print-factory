"""Zwischenspeicher ``build/cache/``: Schlüssel je Teil und je Platte.

Schlüssel sind SHA-256 über *Inhalte*, nie über Zeitstempel oder Dateidaten. Der
Release-Zeitstempel steckt deshalb nicht im Schlüssel: STEP und 3MF bekommen ihn erst
im Nachschritt (:mod:`.deterministisch`), ein Release-Bump erzwingt keinen Neubau.

Teil-Schlüssel (:func:`quellen_schluessel`, :func:`teil_schluessel`): alle Dateien in
``src/<paket>/`` (rekursiv, die Toolchain-Kopie eingeschlossen) außer ``platten.py``,
``montage.py`` und ``web/``; dazu ``uv.lock``, ``.python-version`` und die
Werkzeugversionen (:func:`werkzeug_versionen`). Bewusst grob: lieber einmal zu viel
neu rechnen als eine veraltete Geometrie ausliefern.

Platten-Schlüssel (:func:`platten_schluessel`): *Inhalt* der Projekt-3MF (sortierte
Eintragsnamen und -inhalte, nicht die ZIP-Bytes – das ZIP-Datum ist das Release-Datum),
Bambu-Version, Hash der aufgelösten Preset-Dateien und die Kommandozeilen-Argumente.

Build-Stand (:func:`stand_schluessel`, für ``pruefung.export_aktuell``): drei Schlüssel
``teile`` (= Quellen-Schlüssel), ``platten`` (``platten.py``, ``params.py``,
Teil-Schlüssel) und ``viewer`` (``montage.py``, ``params.py``, ``web/``,
Teil-Schlüssel).
"""

from __future__ import annotations

import ast
import json
import os
import platform
import re
import shutil
import sys
import zipfile
from collections.abc import Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from hashlib import sha256
from importlib import metadata
from io import BytesIO
from pathlib import Path

#: Dateien direkt in ``src/<paket>/``, die nicht in den Teil-Schlüssel eingehen
#: (sie betreffen nur Platten bzw. Montage, nicht die Geometrie der Teile).
AUSGENOMMEN_DATEIEN = frozenset({"platten.py", "montage.py", "check.py", "pruefung.py"})
#: Ordner direkt in ``src/<paket>/``, die nicht in den Teil-Schlüssel eingehen.
AUSGENOMMEN_ORDNER = frozenset({"web"})
#: Überall ignoriert: Interpreter- und Werkzeugreste.
IGNORIERT = frozenset(
    {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".DS_Store"}
)
IGNORIERTE_ENDUNGEN = frozenset({".pyc", ".pyo"})
#: Dokumentation geht nicht in den Teil-Schlüssel ein.
SCHLUESSEL_OHNE_ENDUNGEN = frozenset({".md", ".txt"})
#: Toolchain-Module, die die Ausgaben nicht beeinflussen (nur Prüfung, Messung).
TOOLCHAIN_OHNE_WIRKUNG = frozenset({"pruefung.py", "laufzeit.py"})

#: Pakete, deren Version in den Teil-Schlüssel eingeht (fehlende werden übersprungen).
WERKZEUG_PAKETE = (
    "build123d",
    "cadquery-ocp",
    "cadquery-ocp-novtk",
    "cadquery-ocp-proxy",
    "ocp-tessellate",
    "numpy",
)

#: Länge des Schlüssel-Präfixes in Ordnernamen.
KURZ = 16


def sha(*teile: bytes | str) -> str:
    """SHA-256 über mehrere Teile; jedes Teil mit Längenpräfix (keine Verwechslung
    von ``("ab", "c")`` und ``("a", "bc")``)."""
    h = sha256()
    for t in teile:
        b = t.encode("utf-8") if isinstance(t, str) else t
        h.update(len(b).to_bytes(8, "big"))
        h.update(b)
    return h.hexdigest()


def datei_sha(pfad: Path) -> str:
    """SHA-256 des Dateiinhalts; fehlende Datei ergibt einen festen Ersatzwert."""
    if not pfad.is_file():
        return sha("fehlt", pfad.name)
    h = sha256()
    with pfad.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def inhalt_sha(pfad: Path) -> str:
    """Wie :func:`datei_sha`, aber Python-Quellen werden ohne Kommentare und
    Docstrings verglichen (AST): reine Dokumentationsänderungen rechnen nichts neu.
    Nicht parsebare Dateien: Hash über die Bytes."""
    if pfad.suffix != ".py":
        return datei_sha(pfad)
    try:
        baum = ast.parse(pfad.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError):
        return datei_sha(pfad)
    for knoten in ast.walk(baum):
        if isinstance(
            knoten, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef
        ):
            rumpf = knoten.body
            if (
                rumpf
                and isinstance(rumpf[0], ast.Expr)
                and isinstance(rumpf[0].value, ast.Constant)
                and isinstance(rumpf[0].value.value, str)
            ):
                knoten.body = rumpf[1:] or [ast.Pass()]
    return sha("ast", ast.dump(baum, include_attributes=False))


def _ignoriert(pfad: Path) -> bool:
    return any(t in IGNORIERT for t in pfad.parts) or pfad.suffix in IGNORIERTE_ENDUNGEN


def quell_dateien(paket_ordner: Path) -> list[Path]:
    """Alle Dateien in ``src/<paket>/``, die den Teil-Schlüssel bilden (sortiert nach
    relativem Pfad)."""
    ergebnis: list[Path] = []
    for p in sorted(paket_ordner.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(paket_ordner)
        if _ignoriert(rel) or rel.suffix in SCHLUESSEL_OHNE_ENDUNGEN:
            continue
        if len(rel.parts) == 1 and rel.name in AUSGENOMMEN_DATEIEN:
            continue
        if len(rel.parts) > 1 and rel.parts[0] in AUSGENOMMEN_ORDNER:
            continue
        if rel.parts[0] == "toolchain" and rel.name in TOOLCHAIN_OHNE_WIRKUNG:
            continue
        ergebnis.append(p)
    return sorted(ergebnis, key=lambda p: p.relative_to(paket_ordner).as_posix())


def werkzeug_versionen(pakete: Iterable[str] = WERKZEUG_PAKETE) -> dict[str, str]:
    """Python, Architektur und installierte Paketversionen (fehlende fehlen)."""
    versionen = {
        "python": platform.python_version(),
        "implementierung": sys.implementation.name,
        "maschine": platform.machine(),
    }
    for paket in pakete:
        try:
            versionen[paket] = metadata.version(paket)
        except metadata.PackageNotFoundError:
            continue
    return versionen


def quellen_schluessel(
    wurzel: Path, paket: str, werkzeuge: Mapping[str, str] | None = None
) -> str:
    """Gemeinsamer Teil aller Teil-Schlüssel: Quelldateien, ``uv.lock``,
    ``.python-version``, Werkzeugversionen."""
    ordner = wurzel / "src" / paket
    if not ordner.is_dir():
        raise FileNotFoundError(f"Paketordner fehlt: {ordner}")
    w = dict(werkzeug_versionen() if werkzeuge is None else werkzeuge)
    teile: list[str] = ["quellen", paket, json.dumps(w, sort_keys=True)]
    for datei in quell_dateien(ordner):
        rel = datei.relative_to(ordner).as_posix()
        teile.append(f"{rel}:{inhalt_sha(datei)}")
    for name in ("uv.lock", ".python-version"):
        teile.append(f"{name}:{datei_sha(wurzel / name)}")
    return sha(*teile)


def teil_schluessel(quellen: str, teil: str, **parameter: object) -> str:
    """Schlüssel eines Teils aus dem Quellen-Schlüssel, dem Teilenamen und weiteren
    Parametern (z. B. STL-Toleranzen, falls sie nicht in ``params.py`` stehen)."""
    zusatz = json.dumps(parameter, sort_keys=True, default=str)
    return sha("teil", quellen, teil, zusatz)


def preset_schluessel(dateien: Iterable[Path]) -> str:
    """Hash über die aufgelösten Preset-Dateien (Name und Inhalt, Reihenfolge zählt)."""
    return sha("presets", *(f"{p.name}:{datei_sha(p)}" for p in dateien))


def zip_inhalt_schluessel(daten: bytes) -> str:
    """Hash über den *Inhalt* eines ZIP/3MF: sortierte Eintragsnamen und -inhalte.

    Unabhängig von ``date_time``, Rechten, Kompression und Reihenfolge der Einträge;
    Ordnereinträge zählen nicht. Kein gültiges ZIP: Hash über die Bytes."""
    try:
        with zipfile.ZipFile(BytesIO(daten)) as zf:
            eintraege = {
                i.filename: zf.read(i) for i in zf.infolist() if not i.is_dir()
            }
    except zipfile.BadZipFile:
        return sha("bytes", daten)
    teile: list[bytes | str] = ["zip"]
    for name in sorted(eintraege):
        teile += [name, _ohne_datum(eintraege[name])]
    return sha(*teile)


#: Datumsangaben im 3MF-Inhalt (``3D/3dmodel.model``), die aus dem Release-Datum
#: stammen; sie dürfen den Platten-Schlüssel nicht ändern (ein Release-Bump soll
#: nicht neu slicen).
_DATUM_META = re.compile(
    rb'(<metadata\s+name="(?:CreationDate|ModificationDate)"\s*>)[^<]*(</metadata>)'
)


def _ohne_datum(inhalt: bytes) -> bytes:
    return _DATUM_META.sub(rb"\1\2", inhalt)


def platten_schluessel(
    dreimf: Path | bytes,
    bambu_version: str,
    presets: str,
    cli_args: Sequence[str],
) -> str:
    """Schlüssel eines Slice-Laufs: Inhalt der 3MF (:func:`zip_inhalt_schluessel`),
    Bambu-Version, Preset-Hash (:func:`preset_schluessel`) und Argumente (ohne Pfade,
    die sich je Lauf ändern). Ein Release-Bump (nur ZIP-Datum neu) slict nicht neu."""
    daten = dreimf.read_bytes() if isinstance(dreimf, Path) else dreimf
    inhalt = zip_inhalt_schluessel(daten)
    return sha("platte", inhalt, bambu_version, presets, *cli_args)


#: Schlüssel in ``build/cache/stand.json`` (siehe :func:`stand_schluessel`).
STAND_SCHLUESSEL = ("teile", "platten", "viewer")


def _dateien_teile(ordner: Path, namen: Iterable[str]) -> list[str]:
    """``rel:sha`` je Datei oder Ordner (rekursiv, ohne Werkzeugreste) unter
    ``ordner``; Fehlendes geht mit festem Ersatzwert ein."""
    teile: list[str] = []
    for name in namen:
        pfad = ordner / name
        if pfad.is_dir():
            for d in sorted(pfad.rglob("*")):
                rel = d.relative_to(ordner)
                if d.is_file() and not _ignoriert(rel):
                    teile.append(f"{rel.as_posix()}:{datei_sha(d)}")
        else:
            teile.append(f"{name}:{datei_sha(pfad)}")
    return teile


def _teil_eintraege(teil_schluessel: Mapping[str, str] | None) -> list[str]:
    return [f"{k}={v}" for k, v in sorted((teil_schluessel or {}).items())]


def stand_schluessel(
    wurzel: Path,
    paket: str,
    teil_schluessel: Mapping[str, str] | None = None,
    werkzeuge: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Die drei Build-Stand-Schlüssel für :meth:`Cache.stand_schreiben` und
    ``pruefung.export_aktuell``.

    * ``teile``: :func:`quellen_schluessel` (STEP, STL, Einzel-3MF, Ansichten).
    * ``platten``: ``teile`` + ``platten.py`` + ``params.py`` + Teil-Schlüssel
      (Batch-3MF, Slicen, ``teile.json``, Teileverzeichnis).
    * ``viewer``: ``teile`` + ``montage.py`` + ``params.py`` + ``web/`` (rekursiv) +
      Teil-Schlüssel (``modell.glb``, ``index.html``).

    ``teil_schluessel`` (Teilename → :func:`teil_schluessel`) ist optional; Build und
    Check müssen ihn gleich übergeben.
    """
    teile = quellen_schluessel(wurzel, paket, werkzeuge)
    ordner = wurzel / "src" / paket
    eintraege = _teil_eintraege(teil_schluessel)
    platten_dateien = _dateien_teile(ordner, ("platten.py", "params.py"))
    viewer_dateien = _dateien_teile(ordner, ("montage.py", "params.py", "web"))
    platten = sha("platten", teile, *platten_dateien, *eintraege)
    viewer = sha("viewer", teile, *viewer_dateien, *eintraege)
    return {"teile": teile, "platten": platten, "viewer": viewer}


class Cache:
    """Ablage ``<wurzel>/build/cache/<art>/<name>/<schlüssel[:16]>/``.

    Ein Eintrag gilt erst, wenn die Marke ``.fertig`` (mit vollem Schlüssel) existiert;
    :meth:`ablegen` schreibt in einen temporären Ordner und benennt ihn am Ende um,
    sodass ein abgebrochener Lauf nie einen halben Eintrag hinterlässt.
    """

    MARKE = ".fertig"

    def __init__(self, wurzel: Path) -> None:
        self.ordner = wurzel / "build" / "cache"

    def pfad(self, art: str, name: str, schluessel: str) -> Path:
        return self.ordner / art / name / schluessel[:KURZ]

    def holen(self, art: str, name: str, schluessel: str) -> Path | None:
        """Ordner des Eintrags oder ``None``, wenn er fehlt oder nicht fertig ist."""
        p = self.pfad(art, name, schluessel)
        marke = p / self.MARKE
        if marke.is_file() and marke.read_text(encoding="utf-8").strip() == schluessel:
            return p
        return None

    @contextmanager
    def ablegen(self, art: str, name: str, schluessel: str) -> Iterator[Path]:
        """Kontext: liefert einen leeren Arbeitsordner; bei Erfolg wird er zum Eintrag,
        ältere Einträge desselben Namens werden entfernt; bei Fehler verworfen."""
        ziel = self.pfad(art, name, schluessel)
        tmp = ziel.with_name(f"{ziel.name}.tmp-{os.getpid()}")
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir(parents=True)
        try:
            yield tmp
        except BaseException:
            shutil.rmtree(tmp, ignore_errors=True)
            raise
        (tmp / self.MARKE).write_text(schluessel + "\n", encoding="utf-8")
        if ziel.exists():
            shutil.rmtree(ziel)
        tmp.rename(ziel)
        self.nur_behalten(art, name, {ziel.name})

    def nur_behalten(self, art: str, name: str, behalten: set[str]) -> None:
        """Entfernt alle Einträge unter ``<art>/<name>/`` außer ``behalten``."""
        ordner = self.ordner / art / name
        if not ordner.is_dir():
            return
        for p in ordner.iterdir():
            if p.name not in behalten and ".tmp-" not in p.name:
                shutil.rmtree(p) if p.is_dir() else p.unlink()

    def aufraeumen(self, art: str, namen: set[str]) -> None:
        """Entfernt unter ``<art>/`` alle Namen, die nicht mehr vorkommen
        (umbenannte oder gelöschte Teile und Platten)."""
        ordner = self.ordner / art
        if not ordner.is_dir():
            return
        for p in ordner.iterdir():
            if p.name not in namen:
                shutil.rmtree(p) if p.is_dir() else p.unlink()

    # -- Stand des letzten Builds (für ``pruefung.export_aktuell``) ----------------

    @property
    def stand_datei(self) -> Path:
        return self.ordner / "stand.json"

    def stand_schreiben(self, schluessel: Mapping[str, str]) -> None:
        """Hält die Schlüssel des erfolgreichen Builds fest: alle drei aus
        :data:`STAND_SCHLUESSEL` (:func:`stand_schluessel`), sonst :class:`ValueError`.
        Erst am Ende eines vollständigen Builds aufrufen."""
        fehlend = [k for k in STAND_SCHLUESSEL if not schluessel.get(k)]
        if fehlend:
            raise ValueError(f"Build-Stand unvollständig, fehlt: {', '.join(fehlend)}")
        self.ordner.mkdir(parents=True, exist_ok=True)
        text = json.dumps(dict(schluessel), indent=2, sort_keys=True) + "\n"
        self.stand_datei.write_text(text, encoding="utf-8")

    def stand_lesen(self) -> dict[str, str]:
        if not self.stand_datei.is_file():
            return {}
        daten = json.loads(self.stand_datei.read_text(encoding="utf-8"))
        return {str(k): str(v) for k, v in daten.items()}
