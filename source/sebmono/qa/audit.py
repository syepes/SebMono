"""Compare glyph order, coverage, advances and outlines between two builds."""

from concurrent.futures import ProcessPoolExecutor

from fontTools.ttLib import TTFont

from sebmono.engine import metadata
from sebmono.engine.model import FACES


def outline(font, name):
    glyph = font["glyf"][name]
    coords, ends, flags = glyph.getCoordinates(font["glyf"])
    start = 0
    contours = []
    for end in ends:
        ring = [(coords[i], flags[i] & 1) for i in range(start, end + 1)]
        # TrueType permits omitting midpoints between off-curve controls.
        ring = [
            (p, flag)
            for i, (p, flag) in enumerate(ring)
            if not flag
            or ring[i - 1][1]
            or ring[(i + 1) % len(ring)][1]
            or any(
                2 * v != a + b
                for v, a, b in zip(p, ring[i - 1][0], ring[(i + 1) % len(ring)][0])
            )
        ]
        if ring:
            low = min(ring)
            contours.append(
                min(ring[i:] + ring[:i] for i, v in enumerate(ring) if v == low)
            )
        start = end + 1
    return sorted(contours)


def audit(job):
    reference, root, face = job
    path = face.path("TTF")
    with TTFont(reference / path) as original, TTFont(root / path) as candidate:
        metadata.require(
            candidate.getGlyphOrder() == original.getGlyphOrder(), f"Glyph order {path}"
        )
        metadata.require(
            candidate.getBestCmap() == original.getBestCmap(), f"Encoding {path}"
        )
        changes = set()
        for name in original.getGlyphOrder():
            metadata.require(
                original["hmtx"][name][0] == candidate["hmtx"][name][0],
                f"{path} {name} advance",
            )
            if outline(original, name) != outline(candidate, name):
                changes.add(name)

        return face.stem, len(changes), sorted(changes)[:5]


def run(args):
    jobs = [
        (args.reference, args.out, face)
        for key, face in FACES.items()
        if not args.face or key == args.face
    ]
    errors = 0
    with ProcessPoolExecutor(args.jobs) as pool:
        for stem, count, names in pool.map(audit, jobs):
            print(f"{stem}  {count} changed {names}", flush=True)
            errors += count
    if errors:
        raise SystemExit(f"{errors} outlines require review")
