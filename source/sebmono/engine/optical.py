"""Optical corrections for text at small sizes, in master coordinates."""

from math import dist, hypot

from sebmono.engine.metadata import X_HEIGHT

# Work on simple text outlines. Composites inherit their base corrections once.
# Keep operator joins, symbols and box drawing on the original grid.
LOWER = frozenset("abcdefghijklmnopqrstuvwxyz") | {
    "dotlessi",
    "uni0237",
    "ae",
    "oe",
    "oslash",
    "germandbls",
    "eth",
    "thorn",
}
UPPER = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ") | {
    "AE",
    "OE",
    "Oslash",
    "Eth",
    "Thorn",
}
FIGURES = frozenset("zero one two three four five six seven eight nine".split())
PUNCTUATION = frozenset(
    "period comma uniA78F exclam question quotesingle quoteleft quoteright".split()
)
TEXT = LOWER | UPPER | FIGURES | PUNCTUATION


ABOVE = frozenset(
    "uni02CA uni02CB circumflex tilde breve caron dieresis ring hungarumlaut dotaccent uni02C9".split()
)


def raise_marks(pattern, coords):
    """Keep the original space above lowercase bases without moving capital accents."""
    if not pattern or pattern[0] not in LOWER:
        return coords
    result = coords.copy()
    for i, component in enumerate(pattern):
        if component in ABOVE:
            result[6 * i + 5] += X_HEIGHT - 520
    return result


def add_flag(pattern, coords, width):
    """Give l a short top flag, following the slope of the left stem."""
    i = coords[1::2].index(max(coords[1::2]))
    x, y = coords[2 * i : 2 * i + 2]
    prev_x, prev_y = coords[2 * i - 2 : 2 * i]
    thickness = round(0.9 * (coords[2 * i + 2] - x))
    offset = round(thickness * (x - prev_x) / (y - prev_y))
    length = round(width * 0.22)
    flag = [
        x - offset,
        y - thickness,
        x - offset - length,
        y - thickness,
        x - length,
        y,
    ]
    return (
        pattern[:i] + "qq" + pattern[i:],
        coords[: 2 * i] + flag + coords[2 * i + 2 :],
    )


def inset(ring, distance):
    """Move the TrueType control polygon towards the ink on its right."""
    edges = []
    for i, (x, y) in enumerate(ring):
        u, v = ring[i - 1]
        length = hypot(x - u, y - v)
        edges.append(((y - v) / length, (u - x) / length) if length else (0, 0))

    offsets = []
    for i, (x, y) in enumerate(ring):
        a, b = edges[i]
        c, d = edges[(i + 1) % len(edges)]
        # Bound the miter at narrow joins such as the valleys of W.
        factor = distance / max(0.55, 1 + a * c + b * d)
        offsets.append((factor * (a + c), factor * (b + d)))

    # Shift close points together so shortening a terminal cannot turn its
    # last few units back on themselves. Start after a long edge to wrap safely.
    long_edges = [
        i for i, pt in enumerate(ring) if dist(pt, ring[i - 1]) > 3 * distance
    ]
    if not long_edges:
        return ring
    for start, end in zip(long_edges, long_edges[1:] + [long_edges[0] + len(ring)]):
        if end - start > 1:
            indices = [j % len(ring) for j in range(start, end)]
            dx, dy = zip(*(offsets[j] for j in indices))
            shift = sum(dx) / len(dx), sum(dy) / len(dy)
            for j in indices:
                offsets[j] = shift
    return [(x + dx, y + dy) for (x, y), (dx, dy) in zip(ring, offsets, strict=True)]


def lift(y):
    # Raise the body of lowercase letters, tapering to zero at the ascenders.
    return (X_HEIGHT - 520) * max(0, min(y / 520, 1, (720 - y) / 180))


def terminal(name, x, y, width):
    """Shorten the ends of open bowls, fading into their shoulders."""
    right = min(1, max(0, (x / width - 0.48) * 5))
    left = min(1, max(0, (0.52 - x / width) * 5))
    if name == "c":
        return right * (
            max(0, 44 - abs(y - 350) * 0.37) - max(0, 44 - abs(y - 170) * 0.37)
        )
    if name == "e":
        return -right * max(0, 24 - abs(y - 145) * 0.4)
    if name == "s":
        return 12 * (
            right * max(0, 1 - abs(y - 385) / 75) - left * max(0, 1 - abs(y - 135) / 75)
        )
    if name == "a":
        return left * max(0, 12 - abs(y - 375) * 0.15)
    return 0


def refine(name, width, pattern, coords, reduction, weight):
    if isinstance(pattern, list):
        return raise_marks(pattern, coords)
    if name not in TEXT or not coords:
        return coords
    points = list(zip(coords[::2], coords[1::2]))
    # Leave more ink in bold strokes and in small punctuation.
    distance = reduction / 2 * (1 - 0.3 * (weight - 400) / 300)
    if name in PUNCTUATION:
        distance *= 0.65
    start = 0
    adjusted = []
    for end, flag in enumerate(pattern, 1):
        if flag.isupper():
            adjusted.extend(inset(points[start:end], distance))
            start = end

    # Restore baseline and extrema without expanding into adjacent cells.
    low, high = min(coords[1::2]), max(coords[1::2])
    ys = [y for _, y in adjusted]
    bottom, top = min(ys), max(ys)
    result = []
    for (x, y), (u, v) in zip(points, adjusted, strict=True):
        if top > bottom and name not in PUNCTUATION:
            v = low + (v - bottom) * (high - low) / (top - bottom)
        if name in LOWER:
            v += lift(y) + terminal(name, x, y, width)
        result.extend((round(u), round(v)))
    return result
