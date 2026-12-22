"""Compile quadratic contours and components directly in memory."""

from array import array

from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

from sebmono.engine.model import CMAP


def outline(pattern, points):
    g = Glyph()
    if isinstance(pattern, list):
        g.numberOfContours = -1
        g.components = []
        for i, name in enumerate(pattern):
            component = GlyphComponent()
            component.glyphName = name
            a, b, c, d, x, y = points[6 * i : 6 * i + 6]
            if (a, b, c, d) != (1, 0, 0, 1):
                component.transform = [[a, b], [c, d]]
            component.x, component.y = round(x), round(y)
            component.flags = 4
            g.components.append(component)
    elif pattern:
        g.coordinates = GlyphCoordinates(zip(points[::2], points[1::2]))
        g.flags = array("B", (int(c.lower() == "q") for c in pattern))
        g.endPtsOfContours = [i for i, c in enumerate(pattern) if c.isupper()]
        g.numberOfContours = len(g.endPtsOfContours)
        g.program = Program()
        g.program.fromBytecode(b"")
    return g


def compile_direct(model, target):
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(model.order)
    fb.setupCharacterMap({cp: name for name, cp in CMAP.items()})
    glyphs = {}
    advances = {}
    for name in model.order:
        advance, pattern, coords = model.glyph(name)
        glyphs[name] = outline(pattern, coords)
        advances[name] = advance
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(
        {n: (advances[n], getattr(g, "xMin", 0)) for n, g in glyphs.items()}
    )
    fb.setupHorizontalHeader(ascent=940, descent=-200)
    fb.setupPost(keepGlyphNames=True)
    fb.setupMaxp()
    fb.save(target)
