"""Check cell metrics and OpenType shaping in either output format."""

from io import BytesIO

import uharfbuzz as hb
import unicodedata2 as unicodedata
from fontTools.ttLib import TTFont

from sebmono.engine.metadata import CAP_HEIGHT, X_HEIGHT, require, style_label

OPERATORS = "-> <- => <= >= == != === !== /= |> <| <=> <-> <> && || ++ -- ::".split()


def shape(font, text, enabled):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"calt": enabled, "liga": enabled, "clig": enabled})
    return [
        (g.codepoint, g.cluster, p.x_advance)
        for g, p in zip(buf.glyph_infos, buf.glyph_positions)
    ]


def check(path, family, width, leading, code):
    font = TTFont(path, recalcTimestamp=False)
    style = path.stem.split("-")[-1]
    label = style_label(style) + (" Code" if code else "")
    require(
        font["name"].getDebugName(16) == family
        and font["name"].getDebugName(17) == label
        and font["name"].getDebugName(6) == path.stem,
        f"Family or style mismatch in {path}",
    )
    require(
        font["head"].unitsPerEm == 1000
        and font["post"].isFixedPitch
        and font["OS/2"].panose.bProportion == 9,
        f"Pitch metadata in {path}",
    )
    h = font["hhea"]
    require(
        h.ascent - h.descent + h.lineGap == leading, f"Unexpected line height in {path}"
    )
    require(
        (font["OS/2"].sxHeight, font["OS/2"].sCapHeight) == (X_HEIGHT, CAP_HEIGHT),
        f"Letter heights in {path}",
    )
    require("kern" not in font, f"Unexpected kerning table in {path}")
    require(
        all(a in {0, width} for a, _ in font["hmtx"].metrics.values()),
        f"Mixed cell sizes in {path}",
    )
    cmap = font.getBestCmap()
    for cp, name in cmap.items():
        category = unicodedata.category(chr(cp))
        advance = font["hmtx"][name][0]
        if category in {"Mn", "Me"}:
            require(advance == 0, f"Spacing accent U+{cp:04X} in {path}")
        elif category not in {"Cf", "Cc", "Zl", "Zp"}:
            require(advance == width, f"U+{cp:04X} has advance {advance} in {path}")
    if font.flavor:
        font.flavor = None
        raw = BytesIO()
        font.save(raw)
        data = raw.getvalue()
    else:
        data = path.read_bytes()
    face = hb.Font(hb.Face(data))
    for sample in OPERATORS + [
        "".join(chr(i) for i in range(32, 127)),
        "│└─┐█▂✓→",
        "ÀÉçÿñ",
    ]:
        off = shape(face, sample, False)
        on = shape(face, sample, True)
        for run in (off, on):
            require(
                len(run) == len(sample)
                and all(
                    gid and index == cluster and advance == width
                    for index, (gid, cluster, advance) in enumerate(run)
                ),
                f"{path}: cell drift in {sample!r}",
            )
        if sample in OPERATORS:
            require(
                (on != off) == code,
                f"{path}: unexpected ligature behavior for {sample!r}",
            )
    require(
        sum(s[2] for s in shape(face, "e\u0301", True)) == width,
        f"Accent positioning in {path}",
    )
    return len(cmap)
