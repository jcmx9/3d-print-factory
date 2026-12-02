"""Bambu-Studio-Kommandozeile: finden, Version, Presets auflösen, slicen, auswerten.

Workarounds (Belege in ``~/3D-Druck/_reference/p2s-ams2pro.md``, „Bekannte Fallstricke“):

* ``result.json`` entsteht im Arbeitsverzeichnis, auch bei ``--help``. Jeder Lauf
  bekommt deshalb einen eigenen Arbeitsordner als ``cwd`` und ``--outputdir`` – sonst
  überschreiben parallele Läufe gegenseitig ihre ``result.json``.
* Eigenes ``--datadir`` je Lauf: keine Einstellungen oder Sperren der laufenden GUI.
* ``stdin`` geschlossen, Zeitlimit, Wiederholung nach Zeitüberschreitung (Hänger beim
  Start in ``name_tbb_thread_pool_threads_set_locale``, Vase ``bambu.py``).
* Exit-Code und Ergebnisdatei werden beide geprüft; Absturz (SIGSEGV) wird benannt.
* ``inherits``/``include`` löst die Kommandozeile nicht auf → :func:`preset_flach`.
* Projekt-3MF brauchen ``Application = BambuStudio-<Version>`` im Modellkopf
  (:func:`anwendungs_kennung`), sonst ignoriert Bambu Studio ``project_settings.config``.

Der Slicer ist nicht deterministisch genug für byte-gleiche G-Code-3MF; byte-gleich muss
die *Projekt*-3MF sein. Ein Slice-Ergebnis wird deshalb wiederverwendet, sobald der
Platten-Schlüssel gleich ist – auch bei ``--frisch``.
"""

from __future__ import annotations

import json
import os
import plistlib
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from functools import cache as _merken
from pathlib import Path
from typing import Any

from .cache import Cache, platten_schluessel, preset_schluessel
from .parallel import budget

#: Standardort unter macOS; ``BAMBU_STUDIO`` (Pfad zum Binary) hat Vorrang.
APP = Path("/Applications/BambuStudio.app")
UMGEBUNG = "BAMBU_STUDIO"
#: Zeitlimit je Lauf in Sekunden (``BAMBU_TIMEOUT`` überschreibt).
SLICE_TIMEOUT = int(os.environ.get("BAMBU_TIMEOUT", "600"))
#: Wiederholungen nach Zeitüberschreitung oder Absturz durch Signal.
SLICE_WIEDERHOLUNGEN = 1
#: Gleichzeitige Slicer-Läufe höchstens (zusätzlich durch das Budget begrenzt).
SLICE_PARALLEL = 2
#: Kennzeichnung von Zahlen ohne Slicer-Lauf.
SCHAETZUNG = "Schätzung"

PresetDict = dict[str, Any]


# ---------------------------------------------------------------------------
# Finden und Version
# ---------------------------------------------------------------------------


def finden() -> Path | None:
    """Pfad zum Binary oder ``None``. ``BAMBU_STUDIO`` hat Vorrang (auch zum Abschalten
    mit einem nicht existierenden Pfad, z. B. in Tests)."""
    wert = os.environ.get(UMGEBUNG)
    kandidat = Path(wert) if wert else APP / "Contents" / "MacOS" / "BambuStudio"
    return kandidat if kandidat.is_file() and os.access(kandidat, os.X_OK) else None


def _app_ordner(binary: Path) -> Path:
    return binary.resolve().parents[1]  # …/BambuStudio.app/Contents


@_merken
def version(binary: Path) -> str:
    """Version (z. B. ``02.09.02.62``): aus ``Info.plist``, sonst aus ``--help``
    (Lauf in einem Wegwerf-Ordner, weil auch ``--help`` ``result.json`` schreibt)."""
    plist = _app_ordner(binary) / "Info.plist"
    if plist.is_file():
        with plist.open("rb") as f:
            wert = plistlib.load(f).get("CFBundleShortVersionString")
        if isinstance(wert, str) and wert:
            return wert
    with tempfile.TemporaryDirectory(prefix="bambu-help-") as tmp:
        r = subprocess.run(
            [str(binary), "--help"],
            cwd=tmp,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=120,
            check=False,
        )
    m = re.search(r"BambuStudio-([\d.]+)", r.stdout + r.stderr)
    return m.group(1) if m else "unbekannt"


def anwendungs_kennung(bambu_version: str) -> str:
    """Wert für ``<metadata name="Application">`` im Modellkopf der Projekt-3MF.

    Ohne ``BambuStudio-<Version>`` ignoriert Bambu Studio ``project_settings.config``
    und rechnet mit Werksvorgaben (Test1, ``docs/entscheidungen.md`` 2026-11-26)."""
    return f"BambuStudio-{bambu_version}"


#: Platten-Metadaten in ``Metadata/model_settings.config`` (``<plate>``), ohne die die
#: Kommandozeile nach dem Slicen abstürzt (Test1 ``dreimf.py``, 02.09.02.62).
PLATTEN_METADATEN: Mapping[str, str] = {
    "filament_map_mode": "Auto For Flush",
    "filament_maps": "1",
    "filament_volume_maps": "0",
}


def gui_laeuft() -> bool:
    """True, wenn die GUI läuft (nur zur Meldung; Läufe nutzen ein eigenes datadir)."""
    try:
        r = subprocess.run(
            ["pgrep", "-x", "BambuStudio"], capture_output=True, check=False
        )
    except FileNotFoundError:
        return False
    return r.returncode == 0


# ---------------------------------------------------------------------------
# Presets
# ---------------------------------------------------------------------------


def profilordner(binary: Path) -> Path:
    """Systempresets ``…/Contents/Resources/profiles/BBL``."""
    return _app_ordner(binary) / "Resources" / "profiles" / "BBL"


@_merken
def _index(profile: Path, art: str) -> dict[str, Path]:
    ergebnis: dict[str, Path] = {}
    for pfad in sorted((profile / art).rglob("*.json")):
        try:
            name = json.loads(pfad.read_text(encoding="utf-8")).get("name")
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        if isinstance(name, str):
            ergebnis.setdefault(name, pfad)
    return ergebnis


def _roh(profile: Path, art: str, name: str) -> tuple[Path, PresetDict]:
    index = _index(profile, art)
    if name not in index:
        raise KeyError(f"Preset nicht gefunden: {art}/{name!r} ({profile / art})")
    pfad = index[name]
    daten: PresetDict = json.loads(pfad.read_text(encoding="utf-8"))
    return pfad, daten


def preset_kette(profile: Path, art: str, name: str) -> list[Path]:
    """Alle Dateien, aus denen das Preset entsteht (Eltern zuerst, dann ``include``,
    dann das Preset selbst) – Eingabe für :func:`.cache.preset_schluessel`."""
    pfad, roh = _roh(profile, art, name)
    kette: list[Path] = []
    if eltern := roh.get("inherits"):
        kette += preset_kette(profile, art, str(eltern))
    for vorlage in roh.get("include", []):
        kette += preset_kette(profile, art, str(vorlage))
    kette.append(pfad)
    return list(dict.fromkeys(kette))


#: Schlüssel, die beim Auflösen nicht vererbt werden.
META_SCHLUESSEL = frozenset({"inherits", "include", "instantiation", "setting_id"})


def preset_flach(profile: Path, art: str, name: str) -> PresetDict:
    """Systempreset mit aufgelöstem ``inherits`` und ``include``.

    Reihenfolge: Eltern < ``include``-Vorlagen (ohne deren ``name``/``type``) < eigene
    Werte. ``art`` ist ``machine``, ``process`` oder ``filament``.
    """
    _, roh = _roh(profile, art, name)
    flach: PresetDict = {}
    if eltern := roh.get("inherits"):
        flach.update(preset_flach(profile, art, str(eltern)))
    for vorlage in roh.get("include", []):
        v = preset_flach(profile, art, str(vorlage))
        flach.update({k: w for k, w in v.items() if k not in ("name", "type")})
    flach.update(roh)
    for k in META_SCHLUESSEL:
        flach.pop(k, None)
    return flach


def flach_schreiben(
    profile: Path,
    art: str,
    name: str,
    ziel: Path,
    zusatz: Mapping[str, Any] | None = None,
) -> Path:
    """Flaches Preset als JSON für ``--load-settings``/``--load-filaments``.

    ``from`` bleibt ``system``, sonst meldet die Kommandozeile „process not compatible
    with printer“ (JC1 ``slicer.py``)."""
    daten = preset_flach(profile, art, name)
    daten["name"] = name
    daten["from"] = "system"
    daten.update(zusatz or {})
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(
        json.dumps(daten, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return ziel


def bauraum(profile: Path, maschine: str) -> tuple[float, float, float]:
    """Bauraum (x, y, z) in mm aus ``printable_area`` und ``printable_height``."""
    m = preset_flach(profile, "machine", maschine)
    punkte = [
        tuple(float(w) for w in str(p).lower().split("x")) for p in m["printable_area"]
    ]
    xs = [p[0] for p in punkte]
    ys = [p[1] for p in punkte]
    return max(xs) - min(xs), max(ys) - min(ys), float(m["printable_height"])


# ---------------------------------------------------------------------------
# Ergebnis
# ---------------------------------------------------------------------------


@dataclass
class SliceErgebnis:
    """Ergebnis eines Slice-Laufs oder einer Schätzung (``schaetzung=True``)."""

    platte: str
    ok: bool
    schaetzung: bool = False
    druckzeit_s: float | None = None
    gewicht_g: float | None = None
    wechsel: int | None = None
    spuelmasse_g: float | None = None
    filamente: list[dict[str, str]] = field(default_factory=list)
    warnungen: list[str] = field(default_factory=list)
    ausserhalb: bool = False
    bambu_version: str = ""
    schluessel: str = ""
    aus_cache: bool = False
    meldung: str = ""
    gcode_3mf: str | None = None
    vorschau: str | None = None

    @property
    def quelle(self) -> str:
        """„Slicer“ oder „Schätzung“ – Kennzeichnung für ``teile.json``."""
        return SCHAETZUNG if self.schaetzung else "Slicer"

    def als_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["quelle"] = self.quelle
        return d


class SliceFehler(RuntimeError):
    """Slice-Lauf fehlgeschlagen (nur von :func:`pruefen` ausgelöst)."""


def pruefen(ergebnis: SliceErgebnis) -> SliceErgebnis:
    """Löst :class:`SliceFehler` aus, wenn der Lauf nicht ``ok`` ist."""
    if not ergebnis.ok:
        raise SliceFehler(f"{ergebnis.platte}: {ergebnis.meldung}")
    return ergebnis


def schaetzung(
    platte: str, volumen_mm3: float, dichte_g_cm3: float, meldung: str
) -> SliceErgebnis:
    """Ohne Slicer: Gewicht als Vollkörper-Obergrenze (Volumen × Dichte), keine
    Druckzeit; ausdrücklich als Schätzung gekennzeichnet."""
    return SliceErgebnis(
        platte=platte,
        ok=False,
        schaetzung=True,
        gewicht_g=round(volumen_mm3 / 1000.0 * dichte_g_cm3, 1),
        meldung=f"{SCHAETZUNG} (Vollkörper, ohne Slicer): {meldung}",
    )


def _zahl(text: str | None) -> float | None:
    if text in (None, ""):
        return None
    try:
        return float(str(text))
    except ValueError:
        return None


def slice_info_lesen(
    gcode_3mf: Path, result_json: Path | None = None, platte: str = ""
) -> SliceErgebnis:
    """Wertet ``Metadata/slice_info.config`` der Ergebnis-3MF aus.

    Druckzeit ``prediction`` (s), Gewicht ``weight`` (g), Filamente, Warnungen,
    ``outside``. Wechsel und Spülmasse stehen nicht in ``slice_info.config``: aus
    ``result.json`` (``filament_change_times``, Spülmasse = Σ ``total_used_g`` −
    ``main_used_g``; JC1 ``slicer.py``), sonst ``None``.
    """
    with zipfile.ZipFile(gcode_3mf) as zf:
        wurzel = ET.fromstring(zf.read("Metadata/slice_info.config"))
    knoten = wurzel.find("plate")
    if knoten is None:
        return SliceErgebnis(platte, ok=False, meldung="slice_info.config ohne <plate>")
    meta = {m.get("key", ""): m.get("value", "") for m in knoten.findall("metadata")}
    filamente = [dict(f.attrib) for f in knoten.findall("filament")]
    warnungen = [
        " ".join(
            x
            for x in (w.get("level", ""), w.get("error_code", ""), w.get("msg", ""))
            if x
        )
        for w in knoten.findall("warning")
    ]
    wechsel: int | None = None
    spuel: float | None = None
    if result_json is not None and result_json.is_file():
        r = json.loads(result_json.read_text(encoding="utf-8"))
        platten = r.get("sliced_plates", [])
        if platten:
            wechsel = sum(int(p.get("filament_change_times", 0)) for p in platten)
            spuel = round(
                sum(
                    float(f.get("total_used_g", 0)) - float(f.get("main_used_g", 0))
                    for p in platten
                    for f in p.get("filaments", [])
                ),
                2,
            )
    return SliceErgebnis(
        platte=platte or gcode_3mf.name.removesuffix(".gcode.3mf"),
        ok=True,
        druckzeit_s=_zahl(meta.get("prediction")),
        gewicht_g=_zahl(meta.get("weight")),
        wechsel=wechsel,
        spuelmasse_g=spuel,
        filamente=filamente,
        warnungen=warnungen,
        ausserhalb=meta.get("outside") == "true",
    )


# ---------------------------------------------------------------------------
# Slicen
# ---------------------------------------------------------------------------


def _diagnose(code: int) -> str:
    if code in (-11, 139):
        return (
            " – Absturz (SIGSEGV). Bekannte Ursachen mit 02.09.02.62: Modellkopf ohne "
            "'Application = BambuStudio-<Version>', <plate> ohne filament_map_mode, "
            "Einstellungen je Objekt wie sparse_infill_density = 100 % (Test1)"
        )
    if code < 0:
        return f" – durch Signal {-code} beendet"
    return ""


def _auszug(ausgabe: str, zeilen: int = 12) -> str:
    treffer = [
        z
        for z in ausgabe.splitlines()
        if re.search(r"error|fail|conflict", z, re.IGNORECASE)
    ]
    return "\n".join(treffer[-zeilen:])


def _lauf(
    befehl: list[str], cwd: Path, log: Path, timeout: int, wiederholungen: int
) -> tuple[int, str]:
    """Startet die Kommandozeile kopflos; Befehl, Versuche und Ausgabe ins Log."""
    protokoll: list[str] = []
    ausgabe = ""
    code = -1
    for versuch in range(1, wiederholungen + 2):
        try:
            r = subprocess.run(
                befehl,
                cwd=cwd,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                errors="replace",
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            protokoll.append(
                f"Versuch {versuch}: Zeitlimit {timeout} s, Prozess beendet"
            )
            code, ausgabe = -1, ""
            continue
        code, ausgabe = r.returncode, (r.stdout or "") + (r.stderr or "")
        protokoll.append(f"Versuch {versuch}: Exit-Code {code}{_diagnose(code)}")
        if code >= 0:
            break
    log.write_text(
        " ".join(befehl) + "\n\n" + "\n".join(protokoll) + "\n\n" + ausgabe,
        encoding="utf-8",
    )
    return code, ausgabe if ausgabe else "\n".join(protokoll)


def _png_aus_3mf(gcode_3mf: Path, ziel: Path) -> bool:
    with zipfile.ZipFile(gcode_3mf) as zf:
        for n in ("Metadata/plate_1.png", "Metadata/top_1.png"):
            if n in zf.namelist():
                ziel.parent.mkdir(parents=True, exist_ok=True)
                ziel.write_bytes(zf.read(n))
                return True
    return False


def slicen(
    projekt_3mf: Path,
    arbeitsordner: Path,
    *,
    binary: Path | None = None,
    cache: Cache | None = None,
    presets: str = "",
    zusatz_args: Sequence[str] = (),
    vorschau: Path | None = None,
    png_lauf: bool = False,
    timeout: int = SLICE_TIMEOUT,
    wiederholungen: int = SLICE_WIEDERHOLUNGEN,
) -> SliceErgebnis:
    """Slict eine Projekt-3MF (alle Platten) und liest das Ergebnis aus.

    * Arbeitsordner je Platte: ``<arbeitsordner>/<name>/`` ist ``cwd`` und
      ``--outputdir`` (dort landen ``result.json``, ``plate_1.gcode``), dazu ein
      eigenes ``--datadir``. Nie das Projekt- oder Toolchain-Verzeichnis übergeben.
    * ``presets``: Hash der aufgelösten Preset-Dateien (:func:`.cache.preset_schluessel`
      über :func:`preset_kette`); geht in den Platten-Schlüssel ein.
    * ``zusatz_args``: weitere Argumente vor ``--slice`` (z. B. ``--load-settings``);
      gehen in den Schlüssel ein, deshalb keine wechselnden Pfade übergeben.
    * ``vorschau``: Plattenbild. Standard: ``Metadata/plate_1.png`` der Ergebnis-3MF
      (derselbe Lauf). ``png_lauf=True``: zusätzlicher Lauf ``--export-png 0`` – nicht
      mit ``--slice`` kombinierbar (Vase, Gridfinity).
    * ``cache``: Eintrag ``slice/<name>/<schlüssel>``; bei gleichem Schlüssel wird der
      Lauf nicht wiederholt (auch nicht bei ``--frisch``).
    * Ohne Bambu Studio: ``ok=False, schaetzung=True`` mit Meldung.
    """
    name = projekt_3mf.name.removesuffix(".3mf")
    binary = binary or finden()
    if binary is None:
        return SliceErgebnis(
            name,
            ok=False,
            schaetzung=True,
            meldung=f"Bambu Studio fehlt – {SCHAETZUNG}",
        )
    ver = version(binary)
    args = [*zusatz_args, "--slice", "0"]
    schluessel = platten_schluessel(
        projekt_3mf, ver, presets, [*args, f"png_lauf={png_lauf}"]
    )
    if cache is not None and (eintrag := cache.holen("slice", name, schluessel)):
        daten = json.loads((eintrag / "ergebnis.json").read_text(encoding="utf-8"))
        daten.pop("quelle", None)
        erg = SliceErgebnis(**daten)
        erg.aus_cache = True
        erg.gcode_3mf = str(eintrag / f"{name}.gcode.3mf")
        bild = eintrag / f"{name}.png"
        erg.vorschau = None
        if vorschau is not None and bild.is_file():
            vorschau.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(bild, vorschau)
            erg.vorschau = str(vorschau)
        return erg

    lauf = (arbeitsordner / name).resolve()
    if lauf.exists():
        shutil.rmtree(lauf)
    (lauf / "datadir").mkdir(parents=True)
    ergebnis_3mf = lauf / f"{name}.gcode.3mf"
    befehl = [
        str(binary),
        "--datadir",
        str(lauf / "datadir"),
        *args,
        "--outputdir",
        str(lauf),
        "--export-3mf",
        ergebnis_3mf.name,
        str(projekt_3mf.resolve()),
    ]
    code, ausgabe = _lauf(befehl, lauf, lauf / "bambu.log", timeout, wiederholungen)
    if code != 0 or not ergebnis_3mf.is_file():
        fehlt = "" if ergebnis_3mf.is_file() else ", keine Ergebnisdatei"
        return SliceErgebnis(
            name,
            ok=False,
            bambu_version=ver,
            schluessel=schluessel,
            meldung=f"Exit-Code {code}{_diagnose(code)}{fehlt}; Log {lauf / 'bambu.log'}\n"
            + _auszug(ausgabe),
        )
    erg = slice_info_lesen(ergebnis_3mf, lauf / "result.json", platte=name)
    erg.bambu_version, erg.schluessel = ver, schluessel

    bild = lauf / f"{name}.png"
    if png_lauf:
        png_ordner = lauf / "png"
        png_ordner.mkdir()
        befehl_png = [
            str(binary),
            "--datadir",
            str(lauf / "datadir"),
            *zusatz_args,
            "--export-png",
            "0",
            "--outputdir",
            str(png_ordner),
            str(projekt_3mf.resolve()),
        ]
        code_png, _ = _lauf(befehl_png, png_ordner, lauf / "png.log", timeout, 0)
        bilder = sorted(png_ordner.glob("*.png"))
        if code_png == 0 and bilder:
            shutil.copyfile(bilder[0], bild)
    if not bild.is_file():
        _png_aus_3mf(ergebnis_3mf, bild)

    if cache is not None:
        with cache.ablegen("slice", name, schluessel) as ablage:
            for datei in (ergebnis_3mf, lauf / "result.json", bild, lauf / "bambu.log"):
                if datei.is_file():
                    shutil.copyfile(datei, ablage / datei.name)
            daten = erg.als_dict()
            daten["gcode_3mf"] = daten["vorschau"] = None
            (ablage / "ergebnis.json").write_text(
                json.dumps(daten, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        erg.gcode_3mf = str(cache.pfad("slice", name, schluessel) / ergebnis_3mf.name)
    else:
        erg.gcode_3mf = str(ergebnis_3mf)
    if vorschau is not None and bild.is_file():
        vorschau.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(bild, vorschau)
        erg.vorschau = str(vorschau)
    return erg


def alle_slicen(
    projekte: Sequence[Path],
    arbeitsordner: Path,
    *,
    parallel: int | None = None,
    vorschau_ordner: Path | None = None,
    **optionen: Any,
) -> dict[str, SliceErgebnis]:
    """Slict mehrere Projekt-3MF in Threads (je Lauf eigener Arbeitsordner).

    ``parallel`` Standard: ``min(SLICE_PARALLEL, Budget)``. ``optionen`` gehen an
    :func:`slicen` (``cache``, ``presets``, …). Ergebnis Name → Ergebnis.
    """
    n = budget(parallel if parallel is not None else SLICE_PARALLEL)
    with ThreadPoolExecutor(max_workers=max(1, min(n, len(projekte) or 1))) as pool:
        laeufe = {
            p.name.removesuffix(".3mf"): pool.submit(
                slicen,
                p,
                arbeitsordner,
                vorschau=(
                    vorschau_ordner / f"{p.name.removesuffix('.3mf')}.png"
                    if vorschau_ordner is not None
                    else None
                ),
                **optionen,
            )
            for p in projekte
        }
        return {name: lauf.result() for name, lauf in laeufe.items()}


def presets_hash(profile: Path, presets: Mapping[str, Sequence[str]]) -> str:
    """Bequemer Preset-Hash: ``{"machine": [...], "process": [...], "filament": [...]}``
    → :func:`.cache.preset_schluessel` über alle :func:`preset_kette`."""
    dateien: list[Path] = []
    for art in sorted(presets):
        for name in presets[art]:
            dateien += preset_kette(profile, art, name)
    return preset_schluessel(dateien)
