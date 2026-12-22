"""Exercise the release workflow without installing the font toolchain."""

import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote
from zipfile import ZipFile

from sebmono.engine.version import SOURCE_VERSION, font_revision, font_version
from sebmono.paths import SOURCE
from sebmono.release import package


class TagTests(unittest.TestCase):
    def test_local_build_uses_source_version(self):
        self.assertEqual(font_version(None, "2.3.4"), "2.3.4")

    def test_numeric_revision_matches_decimal_prefix_of_name_id_5(self):
        for version, number in (("1.0.0", 1.0), ("1.1.0", 1.1), ("10.12.345", 10.12)):
            self.assertEqual(font_revision(version), number)

    def test_numeric_tag(self):
        for version in ("0.0.0", "1.0.0", "10.12.345"):
            self.assertEqual(font_version(f"v{version}", version), version)

    def test_invalid_tag_even_if_version_matches(self):
        for tag in ("1.0.0", "V1.0.0", "v1.0", "v1x0x0", "v1.0.0-beta", "v١.0.0"):
            with self.subTest(tag=tag), self.assertRaisesRegex(ValueError, "Expected"):
                font_version(tag, tag.removeprefix("v"))

    def test_mismatch_reports_both_versions(self):
        with self.assertRaisesRegex(ValueError, r"v1\.1\.0.*1\.0\.0"):
            font_version("v1.1.0", "1.0.0")

    def test_font_metadata_rejects_a_mismatched_build_tag(self):
        tag = "v0.0.0" if SOURCE_VERSION != "0.0.0" else "v1.0.0"
        result = subprocess.run(
            [sys.executable, "-S", "-c", "from sebmono.engine import metadata"],
            cwd=SOURCE,
            env={**os.environ, "SEBMONO_RELEASE_TAG": tag},
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(
            f"Tag {tag} does not match source project.version {SOURCE_VERSION}",
            result.stderr,
        )


class PackageTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.build = Path(temporary.name) / "build"
        self.output = Path(temporary.name) / "assets"
        self.fonts = {}
        for form in ("TTF", "WOFF2"):
            font = (
                self.build
                / form
                / "SebMono Nano"
                / f"SebMonoNano-Regular.{form.lower()}"
            )
            font.parent.mkdir(parents=True)
            font.write_bytes(form.encode())
            self.fonts[form] = [font]
        (self.build / "OFL.txt").write_bytes(b"font license")
        (self.build / "SHA256SUMS.txt").write_bytes(b"individual font hashes")
        (self.build / "TTF/unrelated.ttf").touch()
        self.css = self.build / "WOFF2/seb-mono.css"
        self.css.write_text('src: url("SebMono%20Nano/SebMonoNano-Regular.woff2")')

    def test_format_contents_and_archive_checksums(self):
        package(self.build, self.output, "v1.0.0", self.fonts)
        desktop = self.output / "SebMono-v1.0.0-TTF.zip"
        web = self.output / "SebMono-v1.0.0-WOFF2.zip"
        manifest = self.output / "SHA256SUMS.txt"
        self.assertEqual(set(self.output.iterdir()), {desktop, web, manifest})
        with ZipFile(desktop) as archive:
            font = "SebMono Nano/SebMonoNano-Regular.ttf"
            self.assertCountEqual(archive.namelist(), ["OFL.txt", font])
            self.assertEqual(archive.read("OFL.txt"), b"font license")
            self.assertEqual(archive.read(font), b"TTF")
        with ZipFile(web) as archive:
            url = archive.read("seb-mono.css").decode().split('"')[1]
            font = unquote(url)
            self.assertCountEqual(archive.namelist(), ["OFL.txt", "seb-mono.css", font])
            self.assertEqual(archive.read("OFL.txt"), b"font license")
            self.assertEqual(archive.read(font), b"WOFF2")
        self.assertEqual(
            manifest.read_text().splitlines(),
            [
                f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}"
                for p in (desktop, web)
            ],
        )

    def test_missing_input_stops_packaging(self):
        for path in (self.css, self.fonts["TTF"][0], self.build / "OFL.txt"):
            with self.subTest(path=path):
                path.unlink()
                with self.assertRaises(FileNotFoundError):
                    package(self.build, self.output, "v1.0.0", self.fonts)
                self.assertFalse((self.output / "SHA256SUMS.txt").exists())
                path.touch()
