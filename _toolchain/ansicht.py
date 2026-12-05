"""Schneller SVG-Export für Ansichten (gleiche Ausgabe, Byte für Byte).

``build123d.ExportSVG._bspline_segments`` liest die Pole jedes Bézier-Stücks mit
``for p in bezier.Poles()``; das Iterieren eines ``TColgp_Array1OfPnt`` kostet in
OCP 7.8 rund 6 ms je Aufruf, ``Pole(i)`` etwa 1 µs. Bei Freiformteilen sind das
20–40 s je Ansicht (Gridfinity, 2026-12-02: 25 s → 1,5–1,9 s).

:func:`svg_klasse` liefert eine Unterklasse mit derselben Zerlegung, die die Pole
per Index liest – nur für geprüfte build123d-Versionen (:data:`GEPRUEFT`), sonst
die Originalklasse. Die Methode ist intern in build123d; deshalb die Versionsprüfung.
"""

from __future__ import annotations

from importlib.metadata import version
from typing import Any

#: build123d-Versionen (Major.Minor), deren ``_bspline_segments`` nachgebildet ist.
GEPRUEFT = ("0.10", "0.13")


def _major_minor(text: str) -> str:
    return ".".join(text.split(".")[:2])


def svg_klasse() -> Any:
    """``ExportSVG`` mit schneller Bézier-Zerlegung oder, bei ungeprüfter
    build123d-Version, die Originalklasse."""
    from build123d import ExportSVG

    if _major_minor(version("build123d")) not in GEPRUEFT:
        return ExportSVG

    import svgpathtools as PT
    from build123d.exporters import Export2D
    from OCP.GeomConvert import GeomConvert_BSplineCurveToBezierCurve

    class SchnellesSVG(ExportSVG):  # type: ignore[misc,valid-type]
        def _bspline_segments(self, edge: Any, reverse: bool) -> list[Any]:
            edge = edge.to_splines()
            adaptor = edge.geom_adaptor()
            spline = adaptor.Curve().Curve().Copy()
            u1 = adaptor.FirstParameter()
            u2 = adaptor.LastParameter()
            if not edge or edge.location is None:
                raise ValueError(f"Edge is empty {edge}.")
            spline.Transform(edge.location.wrapped.Transformation())
            zerlegung = GeomConvert_BSplineCurveToBezierCurve(
                spline, u1, u2, Export2D.PARAMETRIC_TOLERANCE
            )

            def stueck(bezier: Any) -> Any:
                n = bezier.NbPoles()
                p = [self._path_point(bezier.Pole(i)) for i in range(1, n + 1)]
                if reverse:
                    p.reverse()
                if len(p) == 2:
                    return PT.Line(start=p[0], end=p[1])
                if len(p) == 3:
                    return PT.QuadraticBezier(start=p[0], control=p[1], end=p[2])
                if len(p) == 4:
                    return PT.CubicBezier(
                        start=p[0], control1=p[1], control2=p[2], end=p[3]
                    )
                raise ValueError(f"Surprising Bézier of degree {bezier.Degree()}!")

            ergebnis = [
                stueck(zerlegung.Arc(i)) for i in range(1, zerlegung.NbArcs() + 1)
            ]
            if reverse:
                ergebnis.reverse()
            return ergebnis

    return SchnellesSVG
