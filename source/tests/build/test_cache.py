"""Incremental scopes and source dependency rules."""

import json
import unittest
from copy import deepcopy
from unittest.mock import patch

from sebmono.build.cache import checksum, fingerprints
from sebmono.engine.model import FACES, Face
from sebmono.paths import DESIGN, GEOMETRY


class CacheTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = json.loads((DESIGN / "parameters.json").read_text())
        cls.baseline = fingerprints(cls.params, [])

    def changed(self, params, edits):
        current = fingerprints(params, edits)
        return {key for key, old in self.baseline.items() if old != current[key]}

    def test_scoped_edit(self):
        target = Face("Nano", "Regular", True).stem
        record = {
            "glyph": "zero",
            "targets": {target: {"base": "abc", "delta": [1, 2]}},
        }
        self.assertEqual(self.changed(self.params, [record]), {target})

    def test_family_and_inherited_parameters(self):
        params = deepcopy(self.params)
        params["families"]["Nano"]["dotGain"] = 0.08
        self.assertEqual(
            self.changed(params, []),
            {s for s, f in FACES.items() if f.family == "Nano"},
        )
        params["shared"]["shear"] = 0.05
        self.assertEqual(self.changed(params, []), set(FACES))

    def test_backend_change(self):
        alternate = fingerprints(self.params, [], "fontc")
        self.assertTrue(all(self.baseline[k] != alternate[k] for k in FACES))

    def test_shared_inputs_invalidate_all_faces(self):
        for shared in (GEOMETRY / "src/lib.rs", DESIGN / "OFL.txt"):

            def changed_checksum(path, target=shared):
                return "changed" if path == target else checksum(path)

            with self.subTest(shared=shared):
                with patch("sebmono.build.cache.checksum", changed_checksum):
                    self.assertEqual(self.changed(self.params, []), set(FACES))
                self.assertEqual(self.changed(self.params, []), set())
