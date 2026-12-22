"""Compare FreeType rasters and check critical terminal geometry."""

from pathlib import Path
import argparse

from PIL import Image, ImageChops, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

from sebmono.engine.extensions import EXTRA
from sebmono.engine.metadata import SIZES, require
from sebmono.engine.model import FACES, Face
from sebmono.paths import ROOT, SOURCE


def pixels(root):
    # No host fonts, labels, antialiasing adjustments or post-render scaling.
    image = Image.new("L", (360, 24 * len(SIZES) * 4 * 3))
    draw = ImageDraw.Draw(image)
    row = 0
    for family in SIZES:
        for style in ("Regular", "Italic", "Bold", "BoldItalic"):
            face = Face(family, style, True)
            for size in (10, 12, 14):
                font = ImageFont.truetype(
                    str(root / face.path("TTF")),
                    size,
                    layout_engine=ImageFont.Layout.BASIC,
                )
                draw.text(
                    (3, row * 24 + 17),
                    "0O1Il rn mm .,:;! Áéçñ a@g -> == │─┤█",
                    fill=255,
                    font=font,
                    anchor="ls",
                )
                row += 1
    return image


def compare(actual, expected):
    require(actual.size == expected.size, "Wrong size for visual baseline")
    diff = ImageChops.difference(actual, expected)
    for y in range(0, diff.height, 24):
        row = diff.crop((0, y, diff.width, y + 24))
        # Tolerate small FreeType rounding differences while catching lost strokes.
        require(
            sum(row.histogram()[64:]) <= 3,
            f"Pixel drift in raster row {y // 24 + 1} at {row.getbbox()}",
        )


def inspect(path, width):
    with TTFont(path) as font:
        cmap = font.getBestCmap()
        outlines = font["glyf"]

        def glyph(c):
            return outlines[cmap[ord(c)]]

        for c in "─━█":
            g = glyph(c)
            require(g.xMin <= 0 and g.xMax >= width, f"{path}: horizontal seam {c}")
        for c in "│┃█":
            g = glyph(c)
            require(
                g.yMax - g.yMin
                >= font["hhea"].ascent - font["hhea"].descent + font["hhea"].lineGap,
                f"{path}: vertical seam {c}",
            )
        for a, b in (("e", "é"), ("a", "å"), ("n", "ñ"), ("A", "Á")):
            require(
                glyph(a).yMax + 30 < glyph(b).yMax <= 960,
                f"{path}: misplaced accent {b}",
            )
        for name in EXTRA:
            g = outlines[name]
            require(
                -260 <= g.yMin < g.yMax <= 940 and 0 <= g.xMin < g.xMax <= width,
                f"{path}: clipped {name}",
            )
        for pair in ("rn", "mm", "mw", "ii", "il", "..", ",,"):
            alternate = outlines["space." + str(ord(pair[0]))]
            require(
                alternate.xMax < width + glyph(pair[1]).xMin,
                f"{path}: collision in {pair}",
            )
    for size in (10, 12, 14):
        font = ImageFont.truetype(str(path), size)
        for char in ".,;:!":
            require(font.getmask(char).getbbox(), f"{path}: invisible {char} at {size}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--record", type=Path, help="Write a new reference image for review"
    )
    args = parser.parse_args()
    image = pixels(args.root)
    if args.record:
        with args.record.open("xb") as f:
            image.save(f, "PNG")
        return
    with Image.open(SOURCE / "tests/visual.png") as baseline:
        compare(image, baseline)
    for face in FACES.values():
        inspect(args.root / face.path("TTF"), face.width)
    print(
        "Verified small-size pixels, accents, punctuation, collisions, clipping and terminal joins."
    )


if __name__ == "__main__":
    main()
