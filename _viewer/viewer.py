"""Viewer-Vorlage des 3D-Druck-Standards.

Erzeugt aus build123d-Teilen eine einzige, offline lauffähige HTML-Datei mit
three-cad-viewer. Die Vorlage wird unverändert nach ``src/<paket>/web/`` kopiert;
Projekte ändern sie nicht, sondern übernehmen neue Versionen aus
``~/3D-Druck/_viewer/``. ``MANIFEST.sha256`` hält die Prüfsummen aller Dateien
der Vorlage (Format von ``shasum -a 256``); ``pruefe_kopie`` prüft eine
Projektkopie dagegen.

Knotennamen (Gleichteile): Ein Teil, das mehrfach eingebaut ist, wird als
mehrere ``Teil`` mit gleichem ``name`` übergeben. Die Knoten im Viewer heißen in
Reihenfolge des Auftretens ``name``, ``name_2``, ``name_3`` …; ``knotennamen``
liefert sie. ``Schritt.teile`` nennt Knotennamen, nicht Basisnamen.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
from dataclasses import dataclass, field
from importlib.metadata import version as _paketversion
from pathlib import Path

from ocp_tessellate.convert import numpy_to_buffer_json, tessellate_group, to_ocpgroup

HIER = Path(__file__).parent
VORLAGE_VERSION = (HIER / "VERSION").read_text(encoding="utf-8").strip()
MANIFEST = "MANIFEST.sha256"

# Getestet mit ocp-tessellate 3.7.0; andere Minor-Versionen können ein anderes
# Datenformat erzeugen. Bereich: MIN <= Version < MAX (nur Major.Minor zählt).
OCP_TESSELLATE_MIN = (3, 7)
OCP_TESSELLATE_MAX = (3, 8)

# Anzeigenetz, nur zur Darstellung (gedruckt wird die STL): relative
# Abweichung laut ocp-tessellate (0,1 = Standard) und Winkeltoleranz in rad.
ANZEIGE_ABWEICHUNG = 0.1
ANZEIGE_WINKEL = 0.2

# Deckkraft transparenter Teile (z. B. Gegenstück), 0 = unsichtbar, 1 = deckend.
TRANSPARENZ = 0.35

# Wartezeit, bis der Viewer gezeichnet hat, bevor die Seite aufgibt (ms).
BEREIT_FRIST_MS = 10000


@dataclass(frozen=True)
class Teil:
    """Ein eingebautes Teil: Basisname, Geometrie in Einbaulage, Farbe.

    Gleicher ``name`` mehrfach = Gleichteil, mehrfach eingebaut (siehe
    ``knotennamen``)."""

    name: str
    form: object
    farbe: str = "#9aa3ab"
    transparent: bool = False  # z. B. für das Gegenstück


@dataclass(frozen=True)
class Schritt:
    """Ein Montageschritt: Knoten, die in diesem Schritt eingebaut werden,
    und ihre Verschiebung in der Explosionsansicht (mm, Einbaulage)."""

    teile: dict[str, tuple[float, float, float]] = field(default_factory=dict)


_STIL = """
:root{--bg:#f4f5f6;--fg:#1d2125;--sub:#5b636b}
@media (prefers-color-scheme:dark){:root{--bg:#16191c;--fg:#e8eaed;--sub:#9aa3ab}}
html,body{margin:0;height:100%;overflow:hidden;background:var(--bg);color:var(--fg);
  font-family:system-ui,-apple-system,sans-serif}
header{display:flex;gap:12px;align-items:baseline;padding:8px 12px 0;height:28px}
header h1{font-size:17px;font-weight:600;margin:0}
header span{font-size:13px;color:var(--sub)}
#cad_view{margin:0 6px}
"""

_SKRIPT = """
const { Display, Viewer } = CadViewer;
const BAUM = 240, KOPF = 36, RAND = 12;
function masse() {
  return {
    cadWidth: Math.max(320, window.innerWidth - BAUM - RAND - 12),
    height: Math.max(300, window.innerHeight - KOPF - RAND - 46),
  };
}
const STUDIO = {
  studioEnvironment: "studio", studioToneMapping: "neutral",
  studioBackground: "gradient", studio4kEnvMaps: false,
  studioShadowIntensity: 0.5, studioShadowSoftness: 0.2, studioAOIntensity: 0.6,
};
const container = document.getElementById("cad_view");
const m0 = masse();
const anzeige = {
  cadWidth: m0.cadWidth, height: m0.height,
  treeWidth: BAUM, theme: "browser", pinning: false, glass: false,
};
const display = new Display(container, anzeige);
const viewerOptions = Object.assign(
  {}, anzeige, { target: [0, 0, 0], up: "Z", collapse: 1 }, STUDIO,
);
const viewer = new Viewer(display, viewerOptions, () => {});
// Bereit-Signal der Bibliothek: onAfterRender läuft nach jedem gezeichneten Bild.
let gezeichnet = false;
viewer.onAfterRender = () => { gezeichnet = true; };
viewer.render(DATEN, {
  ambientIntensity: 1.0, directIntensity: 1.1, metalness: 0.0, roughness: 0.6,
  edgeColor: 0x707070, defaultOpacity: __TRANSPARENZ__, normalLen: 0,
}, viewerOptions);

// Nur eingebaute Umgebungen: alles, was aus dem Netz nachlädt, wird entfernt.
function nurOffline() {
  const sel = container.querySelector(".tcv_studio_environment");
  if (sel) {
    for (const opt of Array.from(sel.options)) {
      if (opt.value !== "studio" && opt.value !== "none") opt.remove();
    }
    for (const grp of Array.from(sel.querySelectorAll("optgroup"))) {
      if (!grp.children.length) grp.remove();
    }
  }
  const cb = container.querySelector(".tcv_studio_4k_env_maps");
  if (cb) {
    const zeile = cb.closest("div") || cb;
    zeile.style.display = "none";
  }
}

// Zeichenfläche füllt das Fenster: Lage der größten Canvas messen und anpassen.
function passend() {
  const flaechen = Array.from(container.querySelectorAll("canvas"));
  if (!flaechen.length) return;
  const c = flaechen.reduce((a, b) =>
    a.width * a.height >= b.width * b.height ? a : b);
  const r = c.getBoundingClientRect();
  viewer.resizeCadView(
    Math.max(320, Math.floor(window.innerWidth - r.left - 8)), BAUM,
    Math.max(300, Math.floor(window.innerHeight - r.top - 8)), false,
  );
}
let warte = null;
window.addEventListener("resize", () => {
  clearTimeout(warte);
  warte = setTimeout(passend, 120);
});

const MONTAGE = __MONTAGE__;
function einrichten() {
  viewer.setActiveTab("studio");
  nurOffline();
  passend();
  if (MONTAGE.spuren.length) {
    for (const s of MONTAGE.spuren) {
      viewer.addPositionTrack(s.pfad, MONTAGE.zeiten, s.lagen);
    }
    viewer.initAnimation(MONTAGE.zeiten[MONTAGE.zeiten.length - 1], 1, "A", false);
    viewer.setRelativeTime(0);
  }
  document.body.dataset.viewer = "bereit";
}

// Warten, bis der Viewer bereit ist und mindestens ein Bild gezeichnet hat;
// Abbruch mit sichtbarer Meldung nach der Frist.
const FRIST = __FRIST__, T0 = performance.now();
function warteBereit() {
  if (viewer.ready && gezeichnet) {
    viewer.onAfterRender = null;
    einrichten();
  } else if (performance.now() - T0 > FRIST) {
    document.body.dataset.viewer = "fehler";
    const hinweis = document.querySelector("header span");
    hinweis.textContent += " · Viewer nicht bereit (Zeitüberschreitung)";
    console.error("Viewer nach " + FRIST + " ms nicht bereit");
  } else {
    requestAnimationFrame(warteBereit);
  }
}
requestAnimationFrame(warteBereit);
"""

_LIB_START = '<script id="tcv-lib">'
_LIB_ENDE = "</script>"
_URL = re.compile(r"https?://", re.IGNORECASE)


def _major_minor(ist: str) -> tuple[int, int] | None:
    """Major.Minor aus einer PEP-440-Version, z. B. ``3.7.0.post1`` → (3, 7),
    ``3.8rc1`` → (3, 8); ``None``, wenn nicht lesbar."""
    treffer = re.match(r"\s*v?(\d+)\.(\d+)", ist)
    return (int(treffer[1]), int(treffer[2])) if treffer else None


def _pruefe_ocp_tessellate() -> None:
    ist = _paketversion("ocp-tessellate")
    mm = _major_minor(ist)
    soll_min = ".".join(map(str, OCP_TESSELLATE_MIN))
    soll_max = ".".join(map(str, OCP_TESSELLATE_MAX))
    if mm is None or not OCP_TESSELLATE_MIN <= mm < OCP_TESSELLATE_MAX:
        raise RuntimeError(
            f"Viewer-Vorlage {VORLAGE_VERSION} braucht ocp-tessellate "
            f">= {soll_min}, < {soll_max} (getestet mit 3.7.0), installiert ist "
            f"{ist!r}. Im Projekt festlegen: "
            f'"ocp-tessellate>={soll_min},<{soll_max}"'
        )


def knotennamen(teile: list[Teil]) -> list[str]:
    """Knotennamen in Reihenfolge der Teile: erstes Auftreten ``name``, jedes
    weitere ``name_2``, ``name_3`` …"""
    zaehler: dict[str, int] = {}
    knoten = []
    for t in teile:
        if not t.name or "/" in t.name:
            raise ValueError(f"Ungültiger Teilename {t.name!r} (leer oder mit '/')")
        zaehler[t.name] = zaehler.get(t.name, 0) + 1
        k = zaehler[t.name]
        knoten.append(t.name if k == 1 else f"{t.name}_{k}")
    doppelt = sorted({k for k in knoten if knoten.count(k) > 1})
    if doppelt:
        raise ValueError(
            f"Knotennamen kollidieren mit Gleichteil-Zählung: {doppelt} "
            "(Basisnamen nicht auf _<Zahl> enden lassen)"
        )
    return knoten


def _pruefe_montage(knoten: list[str], schritte: list[Schritt]) -> None:
    bekannt = set(knoten)
    gesehen: dict[str, int] = {}
    for nr, schritt in enumerate(schritte, start=1):
        fremd = set(schritt.teile) - bekannt
        if fremd:
            raise ValueError(
                f"Montageschritt {nr} nennt unbekannte Knoten: {sorted(fremd)}"
            )
        for name in schritt.teile:
            if name in gesehen:
                raise ValueError(
                    f"Knoten {name!r} steht in Schritt {gesehen[name]} und {nr}"
                )
            gesehen[name] = nr


def _montage_spuren(wurzel: str, schritte: list[Schritt]) -> dict[str, object]:
    """Explosion als Animation: t = 0 montiert, t = n vollständig explodiert.
    Ausgebaut wird in umgekehrter Montagefolge, je Schritt eine Zeiteinheit."""
    n = len(schritte)
    spuren = []
    for nr, schritt in enumerate(schritte, start=1):
        start = n - nr  # letzter Schritt geht zuerst
        for name, versatz in schritt.teile.items():
            ziel = [float(v) for v in versatz]
            lagen = [[0.0, 0.0, 0.0] if t <= start else ziel for t in range(n + 1)]
            spuren.append({"pfad": f"{wurzel}/{name}", "lagen": lagen})
    return {"zeiten": [float(t) for t in range(n + 1)], "spuren": spuren}


def _pfade(knoten: dict[str, object]) -> set[str]:
    """Alle Knoten-IDs (Pfade) im erzeugten Formbaum."""
    pfade = {str(knoten["id"])}
    for kind in knoten.get("parts", []) or []:  # type: ignore[attr-defined]
        pfade |= _pfade(kind)
    return pfade


def _daten(teile: list[Teil], knoten: list[str]) -> dict[str, object]:
    """Tesselliert die Teile; gleiche Geometrie wird nur einmal eingebettet."""
    gruppe, instanzen = to_ocpgroup(
        *[t.form for t in teile],
        names=knoten,
        colors=[t.farbe for t in teile],
        alphas=[TRANSPARENZ if t.transparent else 1.0 for t in teile],
    )
    netze, formen, _ = tessellate_group(
        gruppe,
        instanzen,
        {"deviation": ANZEIGE_ABWEICHUNG, "angular_tolerance": ANZEIGE_WINKEL},
    )
    return numpy_to_buffer_json({"instances": netze, "shapes": formen})


def _json_html(wert: object) -> str:
    """JSON zum Einbetten in <script>: ``</`` wird zu ``<\\/`` maskiert."""
    text = json.dumps(wert, separators=(",", ":"), sort_keys=True)
    return text.replace("</", "<\\/")


def erzeuge_viewer(
    ziel: Path,
    titel: str,
    version: str,
    teile: list[Teil],
    montage: list[Schritt] | None = None,
) -> Path:
    """Schreibt ``ziel`` (z. B. ``export/web/index.html``) deterministisch.

    ``montage`` nennt Knotennamen (siehe ``knotennamen``); jeder Knoten darf in
    höchstens einem Schritt stehen."""
    _pruefe_ocp_tessellate()
    if not teile:
        raise ValueError("Viewer braucht mindestens ein Teil")
    knoten = knotennamen(teile)
    schritte = montage or []
    _pruefe_montage(knoten, schritte)

    daten = _daten(teile, knoten)
    formen = daten["shapes"]
    assert isinstance(formen, dict)
    wurzel = str(formen["id"])
    spuren = _montage_spuren(wurzel, schritte)
    vorhanden = _pfade(formen)
    gesucht = [f"{wurzel}/{name}" for s in schritte for name in s.teile]
    fehlend = [pfad for pfad in gesucht if pfad not in vorhanden]
    if fehlend:
        raise ValueError(f"Spurpfade fehlen in den Viewer-Daten: {fehlend}")

    css = (HIER / "three-cad-viewer.css").read_text(encoding="utf-8")
    lib = (HIER / "three-cad-viewer.min.js").read_text(encoding="utf-8")
    kopf = html.escape(titel)
    skript = (
        _SKRIPT.replace("__MONTAGE__", _json_html(spuren))
        .replace("__TRANSPARENZ__", repr(TRANSPARENZ))
        .replace("__FRIST__", str(BEREIT_FRIST_MS))
    )
    seite = (
        '<!doctype html>\n<html lang="de">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<!-- Viewer-Vorlage {VORLAGE_VERSION} · three-cad-viewer (MIT) -->\n"
        f"<title>{kopf}</title>\n<style>{css}\n{_STIL}</style>\n</head>\n<body>\n"
        f"<header><h1>{kopf}</h1><span>Version {html.escape(version)}</span>"
        "</header>\n"
        '<div id="cad_view"></div>\n'
        f"{_LIB_START}{lib}{_LIB_ENDE}\n"
        f"<script>\nconst DATEN = {_json_html(daten)};\n{skript}</script>\n"
        "</body>\n</html>\n"
    )
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(seite, encoding="utf-8")
    return ziel


def pruefe_offline(seite: Path) -> list[str]:
    """Fundstellen von http(s)-URLs in einer erzeugten Seite außerhalb des
    eingebetteten Bibliothekscodes; leere Liste = offline."""
    text = seite.read_text(encoding="utf-8")
    anfang = text.find(_LIB_START)
    if anfang < 0:
        return [f"{seite}: Bibliotheksblock {_LIB_START} fehlt"]
    ende = text.find(_LIB_ENDE, anfang + len(_LIB_START))
    rest = text[:anfang] + text[ende:]
    return [
        f"{seite}: {rest[m.start() : m.start() + 60]!r}" for m in _URL.finditer(rest)
    ]


def _sha256(datei: Path) -> str:
    return hashlib.sha256(datei.read_bytes()).hexdigest()


def pruefe_kopie(ordner: Path) -> list[str]:
    """Prüft eine Kopie der Vorlage gegen ihr eigenes ``MANIFEST.sha256``.

    Meldet fehlende, veränderte und nicht gelistete Dateien (ausgenommen
    ``__pycache__`` und versteckte Dateien); leere Liste = unverändert."""
    manifest = ordner / MANIFEST
    if not manifest.is_file():
        return [f"{manifest} fehlt"]
    soll: dict[str, str] = {}
    abweichungen = []
    for nr, zeile in enumerate(
        manifest.read_text(encoding="utf-8").splitlines(), start=1
    ):
        treffer = re.fullmatch(r"([0-9a-f]{64}) [ *](.+)", zeile)
        if not treffer:
            abweichungen.append(f"{MANIFEST} Zeile {nr} unlesbar: {zeile!r}")
            continue
        soll[treffer[2]] = treffer[1]
    for name, summe in sorted(soll.items()):
        datei = ordner / name
        if not datei.is_file():
            abweichungen.append(f"{name}: fehlt")
        elif _sha256(datei) != summe:
            abweichungen.append(f"{name}: Prüfsumme weicht ab")
    for datei in sorted(ordner.iterdir()):
        if datei.name in soll or datei.name == MANIFEST:
            continue
        if datei.name.startswith(".") or datei.name == "__pycache__":
            continue
        abweichungen.append(f"{datei.name}: nicht im {MANIFEST}")
    return abweichungen
