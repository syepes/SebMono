"""Exercise the installed command with both supported working directories."""

import json
import subprocess
import sys
import unittest

from sebmono import cli
from sebmono.paths import ROOT, SOURCE, UI, WORK


class CommandTests(unittest.TestCase):
    def command(self, cwd, *args):
        return subprocess.run(
            ["sebmono", *args], cwd=cwd, check=True, capture_output=True, text=True
        ).stdout

    def test_help(self):
        for command in (
            "build",
            "release",
            "install",
            "list",
            "doctor",
            "uninstall",
            "studio",
            "verify",
            "inspect",
            "compare",
            "audit",
            "proof",
            "export",
        ):
            with self.subTest(command=command):
                self.assertIn(
                    f"sebmono {command}", self.command(SOURCE, command, "--help")
                )

    def test_checkout_paths(self):
        self.assertEqual(cli.parser().parse_args(["verify"]).root, ROOT)
        self.assertEqual(WORK, SOURCE / "studio-work")
        self.assertTrue((UI / "index.html").is_file())
        for cwd in (ROOT, SOURCE):
            with self.subTest(cwd=cwd):
                output = self.command(cwd, "inspect", "SebMonoNano-Regular", "0")
                self.assertEqual(json.loads(output)["glyph"], "zero")

    def test_build_parser_does_not_load_studio(self):
        code = """
import sys
from sebmono.cli import parser
parser().parse_args(["build"])
assert "fontra" not in sys.modules and "sebmono.studio.server" not in sys.modules
"""
        subprocess.run([sys.executable, "-c", code], cwd=ROOT, check=True)
