"""Protect optical corrections independently of release hashes."""

import unittest
from types import SimpleNamespace

from fontTools.ttLib import TTFont, newTable

from sebmono.engine import geometry, metadata, optical
from sebmono.engine.model import Face, Model
from sebmono.qa import density


class ReadabilityTests(unittest.TestCase):
    def test_regular_stems_and_heights(self):
        for family, target in zip(metadata.SIZES, (68, 68, 67, 65, 64), strict=True):
            with self.subTest(family=family):
                model = Model(Face(family))
                width, pattern, coords = model.glyph("o")
                self.assertEqual(width, metadata.SIZES[family][0])
                # The two upright rings have vertical sides at their left extrema.
                inner = 2 * (pattern.index("O") + 1)
                self.assertEqual(min(coords[inner::2]) - min(coords[::2]), target)
                self.assertEqual(max(model.glyph("x")[2][1::2]), metadata.X_HEIGHT)
                self.assertEqual(max(model.glyph("H")[2][1::2]), metadata.CAP_HEIGHT)
                code = Model(Face(family, code=True))
                for name in ("o", "c", "e", "l", "zero", "aacute"):
                    self.assertEqual(model.glyph(name), code.glyph(name))

    def test_control_edges_keep_direction_across_all_masters(self):
        for family in metadata.SIZES:
            for style in sorted(metadata.STYLES):
                model = Model(Face(family, style))
                weight = model.face.weight
                for name in sorted(optical.TEXT):
                    branch = geometry.topology(model.masters[name], weight)
                    pattern = branch[1]
                    if isinstance(pattern, list):
                        continue
                    coords = geometry.coordinates(branch, weight)
                    adjusted = optical.refine(
                        name,
                        model.face.width,
                        pattern,
                        coords,
                        model.settings["strokeReduction"],
                        weight,
                    )
                    start = 0
                    for end, flag in enumerate(pattern):
                        if not flag.isupper():
                            continue
                        for i in range(start, end + 1):
                            a = 2 * (end if i == start else i - 1)
                            b = 2 * i
                            dx = coords[b] - coords[a]
                            dy = coords[b + 1] - coords[a + 1]
                            if dx or dy:
                                u = adjusted[b] - adjusted[a]
                                v = adjusted[b + 1] - adjusted[a + 1]
                                self.assertGreater(
                                    dx * u + dy * v,
                                    0,
                                    f"{model.face.stem} {name} at point {i}",
                                )
                        start = end + 1

    def test_short_terminal_does_not_reverse(self):
        ring = [(0, 0), (0, 100), (3, 100), (3, 0)]
        a, b, c, d = optical.inset(ring, 7)
        self.assertEqual(c[0] - b[0], 3)
        self.assertEqual(d[0] - a[0], 3)

    def test_stroke_direction_and_counter(self):
        outer = [(0, 0), (0, 100), (100, 100), (100, 0)]
        self.assertEqual(optical.inset(outer, 5)[0], (5, 5))
        self.assertEqual(optical.inset(outer[::-1], 5)[0], (105, -5))

    def test_accents_and_italic_flag(self):
        for style in ("Regular", "BoldItalic"):
            model = Model(Face("Nano", style))
            self.assertEqual(model.glyph("aacute")[2][-1], metadata.X_HEIGHT - 520)
            self.assertEqual(model.glyph("Aacute")[2][-1], 175)
            width, pattern, points = model.glyph("l")
            self.assertEqual(len(pattern) * 2, len(points))
            top = max(points[1::2])
            i = points[1::2].index(top)
            self.assertEqual(points[2 * i + 3], top)
            self.assertGreater(points[2 * i + 2] - points[2 * i], width * 0.3)

    def test_comparison_rejects_changed_advance(self):
        def fixture(advance):
            font = TTFont()
            font["head"] = SimpleNamespace(unitsPerEm=1000)
            font["hhea"] = SimpleNamespace(ascent=940, descent=-200, lineGap=60)
            font["OS/2"] = SimpleNamespace(
                sTypoAscender=940,
                sTypoDescender=-200,
                sTypoLineGap=60,
                usWinAscent=940,
                usWinDescent=260,
            )
            font["hmtx"] = newTable("hmtx")
            font["hmtx"].metrics = {"a": (advance, 40)}
            font["cmap"] = newTable("cmap")
            font["cmap"].tables = []
            return font

        original = fixture(416)
        density.compare_fonts(original, fixture(416), "Nano")
        with self.assertRaisesRegex(ValueError, "glyph advances"):
            density.compare_fonts(original, fixture(417), "Nano")
