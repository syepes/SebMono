"""Additional one-cell symbols and optional forms, in the same model as the masters."""

import json
from math import radians, tan

from sebmono.paths import DESIGN

FEATURES = json.loads((DESIGN / "features.json").read_text())
LONG = dict(zip(range(0x27F5, 0x2800), "←→↔⇐⇒⇔↤↦⤆⤇⤳", strict=True))
SYMBOLS = {f"uni{cp:04X}": cp for cp in (*LONG, 0x2934, 0x2935, 0x2937, 0x2A75, 0x2A76)}
VARIANTS = {char: tag for tag, (char, _) in FEATURES["variants"].items()}
PUNCT = {".": "period", ",": "comma", ":": "colon", ";": "semicolon", "!": "exclam"}
MATH = {"-": "hyphen", "+": "plus", "=": "equal"}
CONTEXT = {"r": "nm", "m": "mw", "i": "il", ".": ".", ",": ","}
EXTRA = {
    "strong.upper": "upper",
    **SYMBOLS,
    **{"alt." + t: c for c, t in VARIANTS.items()},
    **{"strong." + n: c for c, n in PUNCT.items()},
    **{"math." + n: c for c, n in MATH.items()},
    **{"space." + str(ord(c)): c for c in CONTEXT},
}


def outline(model, name, weight):
    width, pattern, coords = draw(model, name, weight)
    if coords and isinstance(pattern, str):
        # Contain the ink even when italic shear or heavier strokes reach a cell edge.
        xs = coords[::2]
        lo, hi = min(xs), max(xs)
        if lo < 4 or hi > width - 4:
            scale = min(1, (width - 8) / (hi - lo)) if hi > lo else 1
            origin = max(4, min(lo, width - 4 - (hi - lo) * scale))
            coords[::2] = [round(origin + (x - lo) * scale) for x in xs]
    return width, pattern, coords


def draw(model, name, weight):
    width = model.face.width
    half = width / 2
    shear = tan(radians(-model.meta["angle"]))
    stem = 66 + (weight - 400) * 0.115 + (475 - width) * 0.035
    bar = stem * 0.89
    char = EXTRA[name]
    parts = []

    def contour(*points):
        # A third coordinate denotes a quadratic off-curve control.
        parts.append(points)

    def rect(left, bottom, right, top):
        contour((left, bottom), (left, top), (right, top), (right, bottom))

    def scaled(base, sx=1, sy=1, dx=0, dy=0, center=340):
        _, pattern, coords = model.master(base, weight)
        if isinstance(pattern, list):
            raise ValueError(f"{base} must have a simple outline")
        points = []
        for x, y in zip(coords[::2], coords[1::2]):
            points.extend(
                [
                    round(half + (x - half) * sx + dx),
                    round(center + (y - center) * sy + dy),
                ]
            )
        return width, pattern, points

    if name in SYMBOLS:
        if char in LONG:
            # Extend the shaft, retaining the arrowhead angles and stroke.
            _, pat, coords = scaled(f"uni{ord(LONG[char]):04X}")
            coords[::2] = [
                round(x + (1 if x > half else -1) * min(9, abs(x - half) * 0.1))
                for x in coords[::2]
            ]
            return width, pat, coords
        if char in (0x2A75, 0x2A76):
            count = char - 0x2A73
            slot = (width - 32) / count
            for i in range(count):
                for y in (254, 410):
                    rect(
                        16 + i * slot + 12,
                        y - bar / 2,
                        16 + (i + 1) * slot - 12,
                        y + bar / 2,
                    )
        else:
            # Right, turning upward. Reflect or transpose the complete contour.
            x = width * 0.66
            t = bar * 0.82
            h = width * 0.245
            contour(
                (24, 146),
                (24, 146 + t),
                (x - t / 2, 146 + t, 1),
                (x - t / 2, 382),
                (x - t / 2, 480),
                (x - h, 410),
                (x - h - t * 0.45, 410 + t * 0.62),
                (x, 604),
                (x + h + t * 0.45, 410 + t * 0.62),
                (x + h, 410),
                (x + t / 2, 480),
                (x + t / 2, 382),
                (x + t / 2, 146, 1),
            )
            if char == 0x2935:
                parts[0] = [(a, 720 - b, *c) for a, b, *c in reversed(parts[0])]
            if char == 0x2937:
                parts[0] = [
                    (b * width / 740, 660 - a * 580 / width, *c)
                    for a, b, *c in parts[0]
                ]
        shear = 0
    elif name.startswith("strong."):
        if char == "upper":
            return scaled("uniA78F", 1.16, 1.12, center=467)
        if char in ":;":
            return (
                width,
                ["strong.period" if char == ":" else "strong.comma", "strong.upper"],
                [1, 0, 0, 1, 0, 0] * 2,
            )
        if char == "!":
            return scaled("exclam", 1.14)
        return scaled(PUNCT[char], 1.16, 1.12, center=55)
    elif name.startswith("math."):
        if char == "-":
            return scaled("hyphen", 1.12, 0.91)
        return scaled(MATH[char], 1.06, 1.1)
    elif name.startswith("space."):
        if char == "i":
            _, pattern, coords = model.master("i", weight)
            if isinstance(pattern, list):
                coords = coords.copy()
                coords[4::6] = [x - 12 for x in coords[4::6]]
                return width, pattern, coords
            return scaled("i", 0.95, dx=-10)
        if char in ".,":
            return scaled(PUNCT[char], 1.09, dx=-9)
        return scaled(char, 0.945, dx=-9)
    elif char == "l":
        x = half - stem * 0.43
        contour(
            (width * 0.16, 720 - bar),
            (width * 0.16, 720),
            (x + stem, 720),
            (x + stem, bar),
            (width * 0.84, bar),
            (width * 0.84, 0),
            (x, 0),
            (x, 720 - bar),
        )
    elif char == "I":
        return scaled("I", 0.77)
    elif char == "1":
        x = half - stem * 0.22
        contour(
            (x, 0),
            (x, 695 - bar),
            (width * 0.19, 508),
            (width * 0.11, 508 + bar * 0.7),
            (x, 695),
            (x + stem, 695),
            (x + stem, 0),
        )
    elif char in "ag":
        left = width * 0.08
        right = width * 0.91
        x = right - stem
        contour(
            (x, 64),
            (half, -8, 1),
            (left, -8, 1),
            (left, 273),
            (left, 554, 1),
            (half, 554, 1),
            (x, 482),
            (x, 546),
            (right, 546),
            *(
                ([(right, 0), (x, 0)])
                if char == "a"
                else [
                    (right, 0),
                    (right, -208, 1),
                    (half, -208),
                    (left, -208, 1),
                    (left, -70),
                    (left + stem, -70),
                    (left + stem, -208 + bar, 1),
                    (half, -208 + bar),
                    (x, -208 + bar, 1),
                    (x, 0),
                ]
            ),
        )
        # Inner bowl winds opposite the exterior.
        contour(
            (x, 273),
            (x, bar - 8, 1),
            (half, bar - 8),
            (left + stem, bar - 8, 1),
            (left + stem, 273),
            (left + stem, 554 - bar, 1),
            (half, 554 - bar),
            (x, 554 - bar, 1),
        )
        parts[-1] = [parts[-1][0], *reversed(parts[-1][1:])]
    elif char == "i":
        x = half - stem * 0.5
        rect(x, 0, x + stem, 546)
        rect(x - stem * 0.18, 650, x + stem * 1.18, 650 + stem * 1.36)
    elif char == "@":
        return scaled("at", 0.92, 0.88, dy=28)
    elif char == "&":
        return scaled("ampersand", 0.86, dx=-6)
    elif char == "*":
        return scaled("asterisk", 0.88, 0.88, dy=155)
    else:
        _, pat, coords = scaled("dollar")
        coords[1::2] = [min(746, max(-50, y)) for y in coords[1::2]]
        return width, pat, coords
    pattern = ""
    points = []
    for part in parts:
        flags = "".join("o" if len(p) == 3 else "q" for p in part)
        pattern += flags[:-1] + flags[-1].upper()
        for x, y, *_ in part:
            points.extend([round(x + shear * (y - 330)), round(y)])
    return width, pattern, points
