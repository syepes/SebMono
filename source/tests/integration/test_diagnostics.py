"""Exercise the diagnostic and release QA interfaces without changing host fonts."""

import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from PIL import Image

from sebmono.engine.edits import propose_delta
from sebmono.engine.model import Model, Face
from sebmono.paths import ROOT
from sebmono.qa import doctor, visual
from sebmono.studio.preview import sample, measurements


class DiagnosticsTests(unittest.TestCase):
    def test_terminal_measures_and_fallback(self):
        output = b'0 x_adv=11.2 cells=1 glyph=zero,19 wezterm.font("SebMono Micro")\n  /user/SebMonoMicro-Regular.ttf, CoreText\n1 x_adv=13 cells=1 glyph=oct,4 wezterm.font("Symbols Nerd Font Mono")\n  <built-in>, BuiltIn\n'
        with patch.object(
            doctor.subprocess, "run", return_value=SimpleNamespace(stdout=output)
        ) as run:
            result = doctor.terminal("SebMono Micro", "0\uf418")
            self.assertEqual(result["measured"][0]["advance"], 11.2)
            self.assertIn("Symbols Nerd Font Mono", result["measured"][1]["renderer"])
            self.assertIn("--skip-config", run.call_args.args[0])
        with patch.object(
            doctor.subprocess, "run", side_effect=FileNotFoundError("unavailable")
        ):
            self.assertIn("unavailable", doctor.terminal("SebMono Micro", "test"))

    def test_compiled_diagnostics(self):
        face = Face("Nano", "Regular", True)
        path = ROOT / face.path("TTF")
        if not path.exists():
            self.skipTest("Build Nano Code Regular first")
        args = SimpleNamespace(
            family="Nano", edition="Code", style="Regular", text="->  ", terminal=None
        )
        result = doctor.diagnose(args, [dict(stem=face.stem, file=str(path))] * 2)
        self.assertEqual(result["duplicates"], [face.stem])
        self.assertEqual(result["offline"]["powerline"]["supported"], 16)
        self.assertEqual(result["offline"]["cellUnits"], 416)
        self.assertTrue(result["offline"]["shapingChanged"])
        self.assertIn("U+F418", result["offline"]["missing"])
        json.dumps(result)

    def test_stroke_and_live_text(self):
        face = Face("Nano")
        initial = Model(face, [])
        glyph = initial.glyph("a")
        delta = propose_delta(glyph, glyph[1:], {"stroke": 6})
        self.assertTrue(any(delta))
        with self.assertRaises(ValueError):
            propose_delta(glyph, glyph[1:], {"stroke": 100})
        from sebmono.engine.model import digest

        changed = Model(
            face,
            [
                dict(
                    glyph="a",
                    targets={
                        face.stem: dict(base=digest(list(glyph[1:])), delta=delta)
                    },
                )
            ],
        )
        self.assertGreater(measurements(changed, "a")[2], measurements(initial, "a")[2])
        if (ROOT / face.path("TTF")).exists():
            run = sample(initial, changed, "aa", "")
            self.assertNotEqual(run["before"], run["after"])
            self.assertEqual(run["width"], 2 * face.width)
            alt = sample(initial, changed, "aa", "cv04")
            self.assertNotEqual(alt["before"], run["before"])
            self.assertEqual(alt["before"], alt["after"])

    def test_pixel_comparison_catches_lost_stroke(self):
        before = Image.new("L", (90, 24))
        after = before.copy()
        after.paste(255, (28, 2, 29, 18))
        with self.assertRaisesRegex(ValueError, "Pixel drift"):
            visual.compare(before, after)
