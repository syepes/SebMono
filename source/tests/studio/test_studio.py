"""Simulate a Fontra point edit in an isolated UFO and save it into a test design."""

import plistlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sebmono.engine import model
from sebmono.engine.edits import revision, store
from sebmono.engine.ufo import glif
from sebmono.studio import projects


class RoundTripTests(unittest.TestCase):
    def test_move_preview_apply_undo(self):
        face = model.Face("Nano")
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work).resolve()
            path = folder / "edits.json"
            with (
                patch.object(model, "EDITS", path),
                patch.object(projects, "WORK", folder),
                patch.object(
                    projects, "store", lambda rev, edits: store(rev, edits, path)
                ),
            ):
                data = dict(
                    stem=face.stem,
                    revision=revision(face),
                    name="zero",
                    scope="pair",
                    controls={},
                )
                directory = folder / data["revision"] / (face.stem + ".ufo") / "glyphs"
                directory.mkdir(parents=True)
                (directory / "contents.plist").write_bytes(
                    plistlib.dumps({"zero": "zero.glif"})
                )
                width, pattern, coords = model.Model(face).glyph("zero")
                shifted = coords.copy()
                shifted[0] += 6
                file = directory / "zero.glif"
                file.write_text(glif("zero", (width, pattern, shifted)))
                preview = projects.handle("preview", data)
                self.assertEqual(preview["count"], 2)
                self.assertEqual(len(preview["proofs"]), 5)
                self.assertNotEqual(
                    preview["proofs"][0]["before"], preview["proofs"][0]["after"]
                )
                data["token"] = preview["token"]
                shifted[0] += 4
                file.write_text(glif("zero", (width, pattern, shifted)))
                with self.assertRaises(ValueError):
                    projects.handle("apply", data)
                data["token"] = projects.handle("preview", data)["token"]
                self.assertEqual(projects.handle("apply", data)["saved"], 2)
                self.assertEqual(model.Model(face).glyph("zero")[2], shifted)
                self.assertEqual(
                    model.Model(model.Face("Nano", "Regular", True)).glyph("zero")[2],
                    shifted,
                )
                data["revision"] = revision(face)
                projects.handle("undo", data)
                self.assertEqual(model.Model(face).glyph("zero")[2], coords)
