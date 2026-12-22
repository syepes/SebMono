"""Compare layout with an older release while allowing the outlines to change."""

from fontTools.ttLib import TTFont
import uharfbuzz as hb

from sebmono.engine.extensions import EXTRA, SYMBOLS
from sebmono.engine.metadata import require
from sebmono.engine.model import FACES
from sebmono.qa.shaping import OPERATORS, shape

PROSE = "Observability across components and services. " * 4
SAMPLES = [PROSE, "0OQ 1Il rn m é e\u0301 │└─┐█", *OPERATORS]


def metrics(font):
    h = font["hhea"]
    os2 = font["OS/2"]
    return (
        font["head"].unitsPerEm,
        h.ascent,
        h.descent,
        h.lineGap,
        os2.sTypoAscender,
        os2.sTypoDescender,
        os2.sTypoLineGap,
        os2.usWinAscent,
        os2.usWinDescent,
    )


def compare_fonts(before, after, label):
    require(metrics(before) == metrics(after), f"{label}: line metrics changed")
    old, new = before.getBestCmap(), after.getBestCmap()
    require(
        old == new
        or (
            old is not None
            and (old | {cp: name for name, cp in SYMBOLS.items()}) == new
        ),
        f"{label}: mapping changed",
    )
    widths = {g: w for g, (w, _) in before["hmtx"].metrics.items()}
    require(
        widths
        == {
            g: w
            for g, (w, _) in after["hmtx"].metrics.items()
            if g in widths or g not in EXTRA
        },
        f"{label}: glyph advances changed",
    )


def check(reference, candidate, faces=FACES.values()):
    for face in faces:
        for form in ("TTF", "WOFF2"):
            path = face.path(form)
            with TTFont(reference / path) as before, TTFont(candidate / path) as after:
                compare_fonts(before, after, path)
        path = face.path("TTF")
        original, revised = (
            hb.Font(hb.Face((root / path).read_bytes()))
            for root in (reference, candidate)
        )
        for text in SAMPLES:
            for features in (False, True):
                require(
                    shape(original, text, features) == shape(revised, text, features),
                    f"{path}: shaping changed for {text!r}",
                )
    print("Verified original glyph advances, coverage, line metrics and shaping.")
