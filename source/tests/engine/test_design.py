"""Contract checks shared by editor, native compiler and release gate."""

import json
import tempfile
import unittest
from pathlib import Path

import sebmono_geometry as geo

from sebmono.engine.edits import Outline, adapt, matches, plan, read_draft, store
from sebmono.engine.geometry import coordinates, topology
from sebmono.engine.model import CMAP, FACES, Face, Model, digest
from sebmono.engine.ufo import glif
from sebmono.paths import DESIGN


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.face = Face("Nano")
        cls.model = Model(cls.face, [])

    def test_inventory(self):
        self.assertEqual(len(FACES), 80)
        self.assertEqual(len(CMAP), 7746)
        self.assertEqual(len(self.model.order), 9162)
        self.assertTrue(set(CMAP).issubset(self.model.order))
        for name in self.model.order:
            width, pattern, coords = self.model.glyph(name)
            self.assertIn(width, (416, 0))
            self.assertEqual(
                len(coords), len(pattern) * (6 if isinstance(pattern, list) else 2)
            )

    def test_blending(self):
        data = [[1, "qQ", [10, 20, 20, 30], {"400": [], "500": [2, 0, 4, 0]}]]
        self.assertEqual(coordinates(topology(data, 450), 450), [11, 20, 22, 30])
        with self.assertRaises(ValueError):
            topology(data, 550)
        with self.assertRaises(ValueError):
            geo.blend([1], [1, 2], 0.5)

    def test_roundtrip(self):
        for name in (
            "zero",
            "O",
            "one",
            "l",
            "I",
            "a",
            "g",
            "at",
            "ampersand",
            "colon",
            "eacute",
            "uni2500",
            "space",
        ):
            glyph = self.model.glyph(name)
            self.assertEqual(read_draft(glif(name, glyph), name, glyph[0]), glyph[1:])
            if name != "space":
                self.assertIn("M", Outline(self.model, name).path())

    def test_scope_and_conflict(self):
        for scope, count in zip(("face", "pair", "family", "all"), (1, 2, 16, 80)):
            self.assertEqual(
                sum(matches(self.face, f, scope) for f in FACES.values()), count
            )
        name = "zero"
        source = self.model.glyph(name)
        entry, conflicts = plan(self.face, name, "pair", source[1:], {"dx": 5}, [])
        self.assertFalse(conflicts)
        self.assertEqual(len(entry["targets"]), 2)
        for code in (False, True):
            changed = Model(Face("Nano", code=code), [entry]).glyph(name)
            self.assertEqual(changed[0], source[0])
            self.assertEqual(changed[2][0], source[2][0] + 5)
        with self.assertRaisesRegex(ValueError, "rebasing"):
            Model(self.face, [entry, entry]).glyph(name)
        with self.assertRaisesRegex(ValueError, "Topology"):
            plan(self.face, name, "pair", ("qQ", [1, 2, 3, 4]), {}, [])
        with self.assertRaisesRegex(ValueError, "cell widths"):
            read_draft(glif(name, source), name, 435)

    def test_adaptation(self):
        glyph = (400, "qqQ", [100, 0, 200, 0, 150, 100])
        target = (500, "qqqQ", [250, 0, 187, 100, 125, 0, 170, 0])
        self.assertEqual(adapt(glyph, [8, 2] * 3, target, 1.25), [10, 2] * 4)
        with self.assertRaises(ValueError):
            adapt(glyph, [8, 2] * 3, (500, "qQqQ", target[2]), 1.25)

    def test_atomic_history(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "edits.json"
            store(digest([]), [1], path)
            with self.assertRaises(ValueError):
                store(digest([]), [2], path)
            self.assertEqual(json.loads(path.read_text()), [1])
            store(digest([1]), [], path)
            self.assertEqual(json.loads(path.read_text()), [])

    def test_narrow_dots(self):
        params = json.loads((DESIGN / "parameters.json").read_text())
        del params["families"]["Nano"]["dotGain"]
        neutral = Model(self.face, [], params)
        self.assertEqual(neutral.glyph("O"), self.model.glyph("O"))
        for name in ("period", "uniA78F"):
            original = neutral.glyph(name)
            new = self.model.glyph(name)
            self.assertEqual(original[0], new[0])
            self.assertLess(min(new[2][::2]), min(original[2][::2]))


if __name__ == "__main__":
    unittest.main()
