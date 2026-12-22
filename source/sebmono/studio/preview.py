"""Shape using the last build, then draw from the live design and proposed edits."""

from functools import lru_cache

import uharfbuzz as hb
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

from sebmono.engine.edits import Outline
from sebmono.engine.extensions import FEATURES
from sebmono.paths import ROOT


def measurements(model, name):
    outline = Outline(model, name)
    bounds = BoundsPen(outline)
    area = AreaPen(outline)
    outline.draw(bounds)
    outline.draw(area)
    width = model.face.width
    left, _, right, _ = bounds.bounds or (0, 0, width, 0)
    return [
        round(left),
        round(width - right),
        round(100 * abs(area.value) / (1000 * width), 1),
    ]


@lru_cache(maxsize=10)
def font(path, modified):
    return hb.Font(hb.Face(path.read_bytes()))


def sample(model, proposal, text, tag):
    path = ROOT / model.face.path("TTF")
    if not text or not path.is_file():
        return None
    if (
        tag
        and tag not in ("zero", "frac", "onum", "lnum", "off")
        and not any(tag in group for group in FEATURES.values())
    ):
        raise ValueError("Invalid feature")
    face = font(path, path.stat().st_mtime_ns)
    buf = hb.Buffer()
    buf.add_str(text[:180])
    buf.guess_segment_properties()
    options = {"calt": tag != "off" and tag not in FEATURES["operators"]}
    if tag and tag != "off":
        options[tag] = True
    hb.shape(face, buf, options)

    def paths(source):
        pen = SVGPathPen(Outline(source, ".notdef"))
        x = 0
        for g, p in zip(buf.glyph_infos, buf.glyph_positions, strict=True):
            name = face.get_glyph_name(g.codepoint)
            if name not in source.masters and name not in source.order:
                raise ValueError("Rebuild this face to update the preview.")
            Outline(source, name).draw(
                TransformPen(pen, (1, 0, 0, 1, x + p.x_offset, p.y_offset))
            )
            x += p.x_advance
        return pen.getCommands(), x

    before, width = paths(model)
    after = paths(proposal)[0] if proposal is not model else before
    return dict(before=before, after=after, width=width)
