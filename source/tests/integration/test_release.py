"""Exercise menu naming, packaging, lock isolation and rollback."""

import plistlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fontTools.ttLib import TTFont, newTable

from sebmono import cli, locking
from sebmono.build import assemble, pipeline, publication
from sebmono.engine import metadata
from sebmono.paths import DESIGN, ROOT, SOURCE


class FamilyTests(unittest.TestCase):
    def test_license_replaces_original_records_on_both_platforms(self):
        font = TTFont()
        names = font["name"] = newTable("name")
        font["OS/2"] = newTable("OS/2")
        font["OS/2"].fsSelection = 0
        license_text = (DESIGN / "OFL.txt").read_text()
        expected = {
            0: "\n".join(license_text.splitlines()[:2]),
            8: "Sebastian YEPES",
            9: "Sebastian YEPES",
            13: license_text,
            14: "https://openfontlicense.org/",
        }
        for platform in ((1, 0, 0), (3, 1, 1033)):
            for name_id in expected:
                names.setName("old", name_id, *platform)
        metadata.name_face(font, "SebMono Nano", "Regular", False)
        for record in names.names:
            self.assertEqual(record.toUnicode(), expected[record.nameID])

    def test_grouped_names_and_paths(self):
        pairs = metadata.family_pairs()
        self.assertEqual(len(pairs), 5)
        paths = set()
        for pair in pairs.values():
            standard, code = pair["Standard"], pair["Code"]
            family = metadata.family_name(standard)
            self.assertEqual(metadata.family_name(code), family)
            for key in (standard, code):
                for path in (
                    path
                    for form in ("TTF", "WOFF2")
                    for path in assemble.family_files(key, form)
                ):
                    self.assertEqual(Path(path).parent.name, family)
                    self.assertNotIn(path, paths)
                    paths.add(path)
        self.assertEqual(len(paths), 160)

    def test_style_names_and_legacy_links(self):
        labels = set()
        for code in (False, True):
            for style in metadata.STYLES:
                font = TTFont()
                names = font["name"] = newTable("name")
                font["OS/2"] = newTable("OS/2")
                font["OS/2"].fsSelection = 0
                for name_id in (1, 3, 4, 6, 16, 17, 21, 22):
                    names.setName("source", name_id, 3, 1, 0x409)
                metadata.name_face(font, "SebMono Nano", style, code)
                label = names.getDebugName(17)
                labels.add(label)
                self.assertEqual(names.getDebugName(16), "SebMono Nano")
                self.assertEqual(names.getDebugName(4), f"SebMono Nano {label}")
                self.assertEqual(label.endswith(" Code"), code)
                self.assertEqual(bool(font["OS/2"].fsSelection & 256), not code)
                self.assertEqual(
                    names.getDebugName(21), "SebMono Nano Code" if code else None
                )
                if style == "SemiBoldItalic" and code:
                    self.assertEqual(
                        names.getDebugName(1), "SebMono Nano Code SemiBold"
                    )
                    self.assertEqual(
                        names.getDebugName(6), "SebMonoNanoCode-SemiBoldItalic"
                    )
        self.assertEqual(len(labels), 16)
        self.assertTrue({"Regular", "Regular Code", "Bold Italic Code"} <= labels)

    def test_editions_share_a_desktop_family(self):
        directory = ROOT / "build/TTF/SebMono Nano"
        if not directory.is_dir():
            self.skipTest("Requires a complete desktop release")
        for suffix, style in (("", "Regular"), ("Code", "Regular Code")):
            with TTFont(directory / f"SebMonoNano{suffix}-Regular.ttf") as font:
                self.assertEqual(font["name"].getDebugName(16), "SebMono Nano")
                self.assertEqual(font["name"].getDebugName(17), style)
                self.assertEqual(
                    font["name"].getDebugName(6), f"SebMonoNano{suffix}-Regular"
                )


class TemporaryRoot(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()


class ExportTests(TemporaryRoot):
    def export_args(self):
        return cli.parser().parse_args(
            [
                "export",
                "--out",
                str(self.root),
                "--family",
                "Nano",
                "--style",
                "Regular",
                "--edition",
                "Code",
            ]
        )

    def test_export_carries_the_font_license(self):
        license_path = self.root / "OFL.txt"
        ofl = (DESIGN / "OFL.txt").read_text()
        pipeline.export_sources(self.export_args())
        self.assertEqual(license_path.read_text(), ofl)
        info = plistlib.loads(
            (self.root / "SebMonoNanoCode-Regular.ufo/fontinfo.plist").read_bytes()
        )
        self.assertEqual(info["xHeight"], metadata.X_HEIGHT)
        self.assertEqual(info["capHeight"], metadata.CAP_HEIGHT)
        self.assertEqual(info["copyright"], "\n".join(ofl.splitlines()[:2]))
        self.assertEqual(info["openTypeNameLicense"], ofl)
        self.assertEqual(info["openTypeNameLicenseURL"], "https://openfontlicense.org/")
        for key in ("openTypeNameDesigner", "openTypeNameManufacturer"):
            self.assertEqual(info[key], "Sebastian YEPES")

    def test_export_preserves_an_unrelated_license(self):
        license_path = self.root / "OFL.txt"
        license_path.write_text("existing license")
        with self.assertRaisesRegex(ValueError, "Different license"):
            pipeline.export_sources(self.export_args())
        self.assertEqual(license_path.read_text(), "existing license")
        self.assertFalse(list(self.root.glob("*.ufo")))


class PublicationTests(TemporaryRoot):
    def test_rollback_after_second_replacement_fails(self):
        first = self.root / "Compare.html"
        first.write_text("before")
        second = self.root / "build/OFL.txt"
        with self.assertRaises(OSError):
            with publication.staging(self.root) as stage:
                (stage / "Compare.html").write_text("new")
                (stage / "build").mkdir()
                (stage / "build/OFL.txt").write_text("license")
                replace = Path.replace

                def fail_second(path, target):
                    if target == second:
                        self.assertEqual(first.read_text(), "new")
                        raise OSError("write failed")
                    return replace(path, target)

                with patch.object(Path, "replace", fail_second):
                    publication.commit(self.root, stage, set())
        self.assertEqual(first.read_text(), "before")
        self.assertFalse(second.exists())

    def test_directory_collision_does_not_leave_rollback_journal(self):
        (self.root / "Compare.html").mkdir()
        with self.assertRaisesRegex(ValueError, "Expected a file"):
            with publication.staging(self.root) as stage:
                (stage / "Compare.html").touch()
                publication.commit(self.root, stage, set())
        self.assertFalse((self.root / ".sebmono/pending").exists())

    def test_restart_after_killed_writer(self):
        target = self.root / "Compare.html"
        target.write_text("interrupted")
        pending = self.root / ".sebmono/pending"
        (pending / "previous").mkdir(parents=True)
        (pending / "previous/Compare.html").write_text("before")
        new = self.root / "build/new.ttf"
        new.parent.mkdir()
        new.touch()
        publication.write_state(
            pending / "changes.json", {"Compare.html": True, "build/new.ttf": False}
        )
        with publication.staging(self.root):
            self.assertEqual(target.read_text(), "before")
            self.assertFalse(new.exists())
        self.assertFalse(pending.exists())

    def test_writer_waits_for_lock(self):
        program = """
import sys
from sebmono import locking
from pathlib import Path
print("ready", flush=True)
with locking.locked(Path(sys.argv[1])):
    print("locked", flush=True)
"""
        with locking.locked(self.root):
            child = subprocess.Popen(
                [sys.executable, "-B", "-c", program, str(self.root)],
                cwd=SOURCE,
                text=True,
                stdout=subprocess.PIPE,
            )
            self.addCleanup(child.kill)
            self.assertEqual(child.stdout.readline().strip(), "ready")
            with self.assertRaises(subprocess.TimeoutExpired):
                child.wait(timeout=0.15)
        with child:
            self.assertEqual(child.communicate(timeout=10)[0].strip(), "locked")

    def test_reject_escaping_output(self):
        with self.assertRaises(ValueError):
            publication.destination(self.root, "build/../source/sebmono/cli.py")
