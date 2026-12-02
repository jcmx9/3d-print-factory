"""Feste Zeitstempel und byte-gleiche Ausgaben (Gate „Reproduzierbar“).

Einzige Quelle aller festen Zeitstempel ist das Release-Datum: „Stand JJJJ-MM-TT“ in
der Kopfzeile von ``README.md``, 00:00 UTC; solange es keine ``README.md`` gibt
(Erstanlage), das Datum des ersten Freigabe-Eintrags in ``docs/entscheidungen.md``. ZIP/3MF, STEP-Kopf, PDF und JSON werden
damit normalisiert. STEP und 3MF bekommen den Zeitstempel als Nachschritt nach dem
Zwischenspeicher, damit ein Release-Bump keinen Neubau der Geometrie erzwingt.
"""

from __future__ import annotations

import json
import re
import zipfile
from collections.abc import Mapping
from datetime import UTC, date, datetime
from pathlib import Path

#: ``Stand`` in den ersten Zeilen der Readme (Kopfzeile „Version … · Stand …“).
_STAND = re.compile(r"\bStand\W{0,3}(\d{4}-\d{2}-\d{2})\b")
KOPFZEILEN = 12

#: Feste ZIP-Parameter: Rechte ``rw-r--r--``, Unix als Ersteller, Deflate Stufe 6.
ZIP_RECHTE = 0o644 << 16
ZIP_SYSTEM = 3
ZIP_STUFE = 6

#: Nachkommastellen für Gleitkommazahlen in JSON-Ausgaben.
JSON_STELLEN = 4

_STEP_KOPF = re.compile(rb"FILE_NAME\(\s*'((?:[^']|'')*)'\s*,\s*'[^']*'")


class FehlendesReleaseDatum(ValueError):
    """Kein Release-Datum: README.md ohne „Stand JJJJ-MM-TT“ oder weder README.md noch
    Freigabe-Eintrag in ``docs/entscheidungen.md``."""


#: Erste Zeile in ``docs/entscheidungen.md`` mit „Freigabe“ und ISO-Datum.
_FREIGABE = re.compile(r"freigabe", re.IGNORECASE)
_ISO = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")


def freigabe_datum(entscheidungen: Path) -> date | None:
    """Datum des ersten Eintrags (in Dateireihenfolge), dessen Zeile „Freigabe“
    (ohne Groß/Klein) und ein ISO-Datum enthält; sonst ``None``."""
    if not entscheidungen.is_file():
        return None
    for zeile in entscheidungen.read_text(encoding="utf-8").splitlines():
        if _FREIGABE.search(zeile) and (m := _ISO.search(zeile)):
            try:
                return date.fromisoformat(m.group(1))
            except ValueError:
                continue
    return None


def release_datum(wurzel: Path, ersatz: date | None = None) -> date:
    """Release-Datum des Projekts.

    1. ``README.md`` vorhanden: „Stand JJJJ-MM-TT“ in den ersten
       :data:`KOPFZEILEN` Zeilen; fehlt er, :class:`FehlendesReleaseDatum` (die
       Readme ist dann defekt, ein Ersatz gilt nicht).
    2. Keine ``README.md`` (Erstanlage): :func:`freigabe_datum` aus
       ``docs/entscheidungen.md``.
    3. Sonst ``ersatz``, falls übergeben, sonst :class:`FehlendesReleaseDatum`.
    """
    readme = wurzel / "README.md"
    if readme.is_file():
        kopf = readme.read_text(encoding="utf-8").splitlines()[:KOPFZEILEN]
        for zeile in kopf:
            if m := _STAND.search(zeile):
                return date.fromisoformat(m.group(1))
        raise FehlendesReleaseDatum(
            f"{readme}: Kopfzeile 'Version … · Stand JJJJ-MM-TT' fehlt"
        )
    entscheidungen = wurzel / "docs" / "entscheidungen.md"
    if (frei := freigabe_datum(entscheidungen)) is not None:
        return frei
    if ersatz is not None:
        return ersatz
    raise FehlendesReleaseDatum(
        f"kein Release-Datum: {readme} fehlt und {entscheidungen} hat keinen Eintrag "
        "mit 'Freigabe' und Datum JJJJ-MM-TT"
    )


def zeitpunkt(datum: date) -> datetime:
    """Release-Datum als Zeitpunkt 00:00 UTC."""
    return datetime(datum.year, datum.month, datum.day, tzinfo=UTC)


def unix_zeit(datum: date) -> int:
    """Sekunden seit 1970 für ``typst compile --creation-timestamp``."""
    return int(zeitpunkt(datum).timestamp())


def _zip_zeit(datum: date) -> tuple[int, int, int, int, int, int]:
    return (datum.year, datum.month, datum.day, 0, 0, 0)


def schreiben_wenn_anders(pfad: Path, daten: bytes) -> bool:
    """Schreibt nur bei geändertem Inhalt (Änderungszeit bleibt sonst stehen).
    Rückgabe: True, wenn geschrieben wurde."""
    if pfad.is_file() and pfad.read_bytes() == daten:
        return False
    pfad.parent.mkdir(parents=True, exist_ok=True)
    tmp = pfad.with_name(pfad.name + ".tmp")
    tmp.write_bytes(daten)
    tmp.replace(pfad)
    return True


def zip_schreiben(
    ziel: Path,
    dateien: Mapping[str, bytes | str],
    datum: date,
    stufe: int = ZIP_STUFE,
) -> bool:
    """ZIP/3MF reproduzierbar schreiben: Einträge sortiert, fester ``date_time``,
    feste Rechte, Deflate mit fester Stufe. Rückgabe wie
    :func:`schreiben_wenn_anders`."""
    import io

    puffer = io.BytesIO()
    with zipfile.ZipFile(puffer, "w") as zf:
        for name in sorted(dateien):
            inhalt = dateien[name]
            b = inhalt.encode("utf-8") if isinstance(inhalt, str) else inhalt
            info = zipfile.ZipInfo(name, date_time=_zip_zeit(datum))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = ZIP_RECHTE
            info.create_system = ZIP_SYSTEM
            zf.writestr(info, b, compresslevel=stufe)
    return schreiben_wenn_anders(ziel, puffer.getvalue())


def zip_normalisieren(
    quelle: Path, datum: date, ziel: Path | None = None, stufe: int = ZIP_STUFE
) -> bool:
    """Liest ein ZIP/3MF und schreibt es normalisiert (siehe :func:`zip_schreiben`)
    nach ``ziel`` (Standard: an Ort und Stelle). Ordnereinträge entfallen."""
    with zipfile.ZipFile(quelle) as zf:
        dateien = {i.filename: zf.read(i) for i in zf.infolist() if not i.is_dir()}
    return zip_schreiben(ziel or quelle, dateien, datum, stufe)


def step_zeitstempel(pfad: Path, datum: date, name: str | None = None) -> bool:
    """Setzt im STEP-Kopf ``FILE_NAME('<name>','<JJJJ-MM-TT>T00:00:00', …)``.

    ``name`` ersetzt das erste Feld (Standard: unverändert). Rückgabe True, wenn die
    Datei geändert wurde. Fehlt der Kopf, :class:`ValueError`.
    """
    text = pfad.read_bytes()
    stempel = f"{datum.isoformat()}T00:00:00".encode()

    def ersetzen(m: re.Match[bytes]) -> bytes:
        feld = m.group(1) if name is None else name.replace("'", "''").encode()
        return b"FILE_NAME('" + feld + b"','" + stempel + b"'"

    neu, anzahl = _STEP_KOPF.subn(ersetzen, text, count=1)
    if anzahl != 1:
        raise ValueError(f"{pfad}: FILE_NAME-Kopf nicht gefunden")
    return schreiben_wenn_anders(pfad, neu)


def runden(wert: object, stellen: int = JSON_STELLEN) -> object:
    """Rundet Gleitkommazahlen rekursiv (``-0.0`` wird ``0.0``); Tupel werden Listen."""
    if isinstance(wert, float):
        r = round(wert, stellen)
        return 0.0 if r == 0 else r
    if isinstance(wert, Mapping):
        return {str(k): runden(v, stellen) for k, v in wert.items()}
    if isinstance(wert, list | tuple):
        return [runden(v, stellen) for v in wert]
    return wert


def json_text(daten: object, stellen: int = JSON_STELLEN) -> str:
    """JSON mit sortierten Schlüsseln, fester Rundung, UTF-8 und Zeilenende."""
    return (
        json.dumps(runden(daten, stellen), indent=2, sort_keys=True, ensure_ascii=False)
        + "\n"
    )


def json_schreiben(pfad: Path, daten: object, stellen: int = JSON_STELLEN) -> bool:
    """Schreibt :func:`json_text`; Rückgabe wie :func:`schreiben_wenn_anders`."""
    return schreiben_wenn_anders(pfad, json_text(daten, stellen).encode("utf-8"))
