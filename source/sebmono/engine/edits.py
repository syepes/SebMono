"""Plan, preview and atomically save scoped edits against immutable sources."""

import json
import math
import os
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

import sebmono_geometry as geo
from fontTools.pens.pointPen import PointToSegmentPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ufoLib.glifLib import readGlyphFromString

from sebmono.engine.optical import inset
from sebmono.engine.model import EDITS, FACES, Model, digest, read_edits
from sebmono.engine.ufo import ATTRS, DEFAULT, glif
from sebmono.locking import locked
from sebmono.paths import DESIGN

SCOPES = ("face", "pair", "family", "all")


def matches(source, target, scope):
    if scope not in SCOPES:
        raise ValueError("Invalid scope")
    return (
        scope == "all"
        or source.family == target.family
        and (
            scope == "family"
            or source.style == target.style
            and (scope == "pair" or source.code == target.code)
        )
    )


def read_draft(data, name, width):
    root = ET.fromstring(data)
    if (
        root.get("name") != name
        or float(root.find("advance").get("width", "0")) != width
    ):
        raise ValueError("Glyph names and cell widths are fixed")
    pattern = []
    coords = []
    components = []
    for obj in root.find("outline"):
        if obj.tag == "component":
            components.append(obj.get("base"))
            coords.extend(float(obj.get(k, v)) for k, v in zip(ATTRS, DEFAULT))
        elif obj.tag == "contour" and len(obj):
            for point in obj:
                kind = point.get("type", "offcurve")
                if kind not in ("line", "qcurve", "offcurve"):
                    raise ValueError("Only closed quadratic contours are supported")
                pattern.append("o" if kind == "offcurve" else "q")
                coords.extend(float(point.get(axis)) for axis in ("x", "y"))
            pattern[-1] = pattern[-1].upper()
        else:
            raise ValueError("Unsupported outline change")
    if pattern and components:
        raise ValueError("Mixed contours and components")
    if not all(math.isfinite(x) and abs(x) < 32768 for x in coords):
        raise ValueError("Invalid control point")
    return components or "".join(pattern), coords


def propose_delta(glyph, draft, controls):
    width, pattern, base = glyph
    shape, coords = draft
    if pattern != shape:
        raise ValueError(
            "Topology changed. Restore the original points or revise the master branch."
        )
    matrix = [
        width / 2,
        *[
            float(controls.get(key, default))
            for key, default in (
                ("scaleX", 1),
                ("scaleY", 1),
                ("shear", 0),
                ("dx", 0),
                ("dy", 0),
            )
        ],
    ]
    if not (
        0.7 <= matrix[1] <= 1.3
        and 0.7 <= matrix[2] <= 1.3
        and abs(matrix[3]) <= 0.3
        and max(map(abs, matrix[4:])) <= 200
    ):
        raise ValueError("Transform outside design limits")
    composite = isinstance(shape, list)
    points = geo.transform(coords, matrix, composite)
    stroke = float(controls.get("stroke", 0))
    if stroke:
        if composite or not -16 <= stroke <= 16:
            raise ValueError("Adjust stroke on a simple glyph within ±16 units")
        start = 0
        adjusted = []
        for i, flag in enumerate(shape):
            if flag.isupper():
                ring = list(
                    zip(
                        points[start : 2 * i + 2 : 2], points[start + 1 : 2 * i + 2 : 2]
                    )
                )
                # Use the same short-edge protection for growing and thinning.
                offsets = inset(ring, abs(stroke) / 2)
                for pt, inset_pt in zip(ring, offsets, strict=True):
                    adjusted.extend(
                        round(a + (b - a) * (-1 if stroke > 0 else 1))
                        for a, b in zip(pt, inset_pt)
                    )
                start = 2 * i + 2
        points = adjusted
    delta = [a - b for a, b in zip(points, base, strict=True)]
    if composite and any(v for i, v in enumerate(delta) if i % 6 < 4):
        raise ValueError("Component scale and rotation must stay fixed")
    return delta


def adapt(glyph, delta, target, ratio):
    _, pattern, points = glyph
    _, shape, other = target
    if isinstance(pattern, list) or isinstance(shape, list):
        if pattern != shape:
            raise ValueError("Different component structure")
        return [round(d * ratio) if i % 6 == 4 else d for i, d in enumerate(delta)]
    if not points or sum(c.isupper() for c in pattern) != sum(
        c.isupper() for c in shape
    ):
        raise ValueError("Different contour structure")
    # Weight masters can rotate contours or introduce extra points. Transfer
    # a continuous displacement field in normalized cell coordinates.
    if pattern == shape and points == other:
        return delta
    anchors = [
        (x * ratio, y, dx * ratio, dy)
        for x, y, dx, dy in zip(points[::2], points[1::2], delta[::2], delta[1::2])
    ]
    result = []
    for x, y in zip(other[::2], other[1::2]):
        near = sorted(
            (((x - a) ** 2 + (y - b) ** 2, dx, dy) for a, b, dx, dy in anchors)
        )[:4]
        if near[0][0] > 160**2:
            raise ValueError("No matching control point")
        weights = [1 / (1 + dist) for dist, _, _ in near]
        for axis in (1, 2):
            result.append(
                round(sum(w * p[axis] for w, p in zip(weights, near)) / sum(weights))
            )
    return result


def plan(face, name, scope, draft, controls, edits):
    origin = Model(face, edits).glyph(name)
    delta = propose_delta(origin, draft, controls)
    targets = {}
    conflicts = []
    if any(delta):
        for other in sorted(FACES.values(), key=lambda f: f.frame):
            if not matches(face, other, scope):
                continue
            try:
                model = Model(other, edits)
                if name not in model.order:
                    raise ValueError("Absent glyph")
                glyph = model.glyph(name)
                offsets = adapt(origin, delta, glyph, other.width / face.width)
                if not any(offsets):
                    raise ValueError("No corresponding movement")
                if any(
                    abs(a + b) >= 32768 for a, b in zip(glyph[2], offsets, strict=True)
                ):
                    raise ValueError("Out of range")
                targets[other.stem] = dict(base=digest(list(glyph[1:])), delta=offsets)
            except (KeyError, ValueError) as err:
                conflicts.append(f"{other.stem}: {err}")
    return dict(glyph=name, origin=face.stem, scope=scope, targets=targets), conflicts


def store(expected, new, path=EDITS):
    with locked(path.parent / ".edit-lock"):
        current = json.loads(path.read_text()) if path.exists() else []
        if digest(current) != expected:
            raise ValueError("Another session changed the design. Reopen this face.")
        with tempfile.NamedTemporaryFile(
            dir=path.parent, delete=False, mode="w"
        ) as file:
            json.dump(new, file, indent=2, sort_keys=True)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        Path(file.name).replace(path)


class Outline:
    def __init__(self, model, name):
        self.model = model
        self.name = name

    def __getitem__(self, name):
        return Outline(self.model, name)

    def draw(self, pen):
        readGlyphFromString(
            glif(self.name, self.model.glyph(self.name)),
            pointPen=PointToSegmentPen(pen),
        )

    def path(self):
        pen = SVGPathPen(self)
        self.draw(pen)
        return pen.getCommands()


def revision(face):
    return digest(
        [
            digest(read_edits()),
            (DESIGN / "parameters.json").read_text(),
            (DESIGN / "features.json").read_text(),
            (DESIGN / "operators.json").read_text(),
            (DESIGN / "code.fea").read_text(),
            Path(__file__).with_name("extensions.py").read_text(),
            *(
                os.stat(DESIGN / section / (face.frame + ".json.gz")).st_mtime_ns
                for section in ("masters", "inventory")
            ),
        ]
    )
