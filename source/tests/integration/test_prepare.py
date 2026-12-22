"""Test release transactions with a real Git index and a disposable bare remote."""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from unittest.mock import patch

from sebmono import prepare
from sebmono.build.publication import RELEASE_FILES, STATE
from sebmono.changelog import REPO, promote, release_notes
from sebmono.release_git import Snapshot, git

CHANGELOG = f"""# Changelog

## [Unreleased]

### Added

- Try [this feature](docs/features.md#controls) or [the site](https://example.org).

## [1.0.0] - 2026-01-01

- Earlier release

[Unreleased]: {REPO}/compare/v1.0.0...HEAD
[1.0.0]: {REPO}/releases/tag/v1.0.0
"""


class NotesTests(unittest.TestCase):
    def test_promote_and_extract(self):
        text = promote(CHANGELOG, "1.0.0", "1.1.0", date(2026, 2, 1))
        self.assertIn("## [Unreleased]\n\n## [1.1.0] - 2026-02-01", text)
        self.assertIn("compare/v1.0.0...v1.1.0", text)
        self.assertIn("compare/v1.1.0...HEAD", text)
        self.assertEqual(promote(text, "1.1.0", "1.1.0", date(2026, 3, 1)), text)
        notes = release_notes(text, "1.1.0")
        self.assertIn(f"{REPO}/blob/v1.1.0/docs/features.md#controls", notes)
        self.assertIn("(https://example.org)", notes)
        for name in (
            "SebMono-v1.1.0-TTF.zip",
            "SebMono-v1.1.0-WOFF2.zip",
            "SHA256SUMS.txt",
        ):
            self.assertIn(f"/download/v1.1.0/{name}", notes)
        self.assertNotIn("Earlier release", notes)
        self.assertEqual(release_notes(text, "1.0.0"), "- Earlier release\n")

    def test_missing_empty_duplicate(self):
        for text in ("", CHANGELOG.replace("- Try", "Try"), CHANGELOG * 2):
            with self.subTest(text=text), self.assertRaises(ValueError):
                promote(text, "1.0.0", "1.1.0", date.today())
        for text in ("", CHANGELOG.replace("- Earlier", "Earlier"), CHANGELOG * 2):
            with self.subTest(text=text), self.assertRaises(ValueError):
                release_notes(text, "1.0.0")

    def test_version_limits(self):
        for bad in (
            "v1.1.0",
            "01.1.0",
            "1.01.0",
            "1.2",
            "1.2.3-beta",
            "32768.0.0",
        ):
            with self.subTest(version=bad), self.assertRaises(ValueError):
                prepare.version_key(bad)

    def test_only_own_versions_and_hashes_can_change(self):
        old = (
            "| SebMono Nano | 1.0.0 | 416 |\n"
            + "a" * 64
            + "  SebMonoNano-Regular.ttf\n"
        )
        new = old.replace("1.0.0", "1.1.0").replace("a" * 64, "b" * 64)
        self.assertEqual(prepare.comparable(old), prepare.comparable(new))
        self.assertNotEqual(
            prepare.comparable(old), prepare.comparable(new.replace("416", "417"))
        )
        self.assertNotEqual(
            prepare.comparable(old.replace("SebMono", "Ref")),
            prepare.comparable(new.replace("SebMono", "Ref")),
        )


class PrepareTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name).resolve()
        self.remote = base / "origin.git"
        self.root = root = base / "repo"
        git(base, "init", "--bare", "-b", "main", str(self.remote))
        git(base, "init", "-b", "main", str(root))
        git(root, "config", "user.name", "Test")
        git(root, "config", "user.email", "test@example.invalid")
        git(root, "config", "commit.gpgsign", "false")
        git(root, "config", "tag.gpgsign", "false")
        git(root, "remote", "add", "origin", str(self.remote))
        for name in RELEASE_FILES:
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text("original")
        (root / prepare.PROJECT).write_text('[project]\nversion = "1.0.0"\n')
        (root / prepare.README).write_text("# SebMono 1.0.0\n\nExample 1.0.0\n")
        (root / prepare.CHANGELOG).write_text(CHANGELOG)
        (root / "source/file").write_text("base")
        git(root, "add", ".")
        git(root, "commit", "-m", "base")
        (root / "source/file").write_text("staged")
        git(root, "add", "source/file")
        (root / "source/file").write_text("staged and unstaged")
        (root / "extra").write_text("untracked")
        self.start = Snapshot.capture(root)

    def fake_build(self, work, version):
        self.assertEqual((work / "source/file").read_text(), "staged")
        self.assertFalse((work / "extra").exists())
        (work / "build").mkdir()
        (work / "build/font").write_text(version)
        (work / STATE).parent.mkdir()
        (work / STATE).write_text("state")
        for name in (prepare.LOCK, prepare.COMPARE, prepare.BASELINE):
            (work / name).write_text(version)

    def release(self, *, dry_run=False, publish=False, build=None, version="1.1.0"):
        with (
            patch.object(prepare, "build", side_effect=build or self.fake_build),
            redirect_stdout(io.StringIO()),
        ):
            prepare.prepare(self.root, version, dry_run=dry_run, publish=publish)

    def test_dry_run(self):
        before = (self.root / ".git/index").read_bytes()
        self.release(dry_run=True, publish=True)
        self.assertEqual(before, (self.root / ".git/index").read_bytes())
        self.assertFalse((self.root / ".sebmono").exists())
        self.assertEqual((self.root / prepare.CHANGELOG).read_text(), CHANGELOG)
        self.assertEqual(git(self.remote, "tag"), "")

    def test_prepare_repeat_and_publish_staged_only(self):
        self.release()
        before = prepare.hashes(self.root)
        self.release()
        self.assertEqual(before, prepare.hashes(self.root))
        self.start.check()
        self.assertEqual(git(self.root, "tag"), "")
        self.release(publish=True)
        self.assertEqual(git(self.remote, "cat-file", "-t", "v1.1.0").strip(), "tag")
        self.assertEqual(
            git(self.remote, "rev-parse", "v1.1.0^{}"),
            git(self.remote, "rev-parse", "main"),
        )
        self.assertEqual(git(self.remote, "show", "main:source/file"), "staged")
        self.assertEqual(
            git(self.remote, "show", "main:README.md"),
            "# SebMono 1.1.0\n\nExample 1.0.0\n",
        )
        self.assertEqual((self.root / "source/file").read_text(), "staged and unstaged")
        self.assertEqual((self.root / "extra").read_text(), "untracked")
        self.assertEqual(
            git(self.remote, "ls-tree", "main", "extra", "build", ".sebmono"), ""
        )
        with self.assertRaisesRegex(ValueError, "already exists locally"):
            self.release()
        git(self.root, "tag", "-d", "v1.1.0")
        with self.assertRaisesRegex(ValueError, "already exists on origin"):
            self.release(publish=True)

    def test_stop_before_overwriting_unstaged_release_edit(self):
        self.release()
        (self.root / prepare.README).write_text("edited")
        with self.assertRaisesRegex(ValueError, "README.md"):
            self.release(publish=True)
        self.assertEqual((self.root / prepare.README).read_text(), "edited")
        self.start.check()

    def test_failure_leaves_previous_files_intact(self):
        before = prepare.hashes(self.root)
        with self.assertRaisesRegex(ValueError, "invalid build"):
            self.release(build=ValueError("invalid build"))
        with self.assertRaisesRegex(ValueError, "downgrade"):
            self.release(version="0.9.9")
        self.start.check()
        self.assertEqual(before, prepare.hashes(self.root))
        self.assertFalse((self.root / "build").exists())

    def test_staged_change_during_build_aborts(self):
        def change_index(work, version):
            self.fake_build(work, version)
            git(self.root, "add", "extra")

        with self.assertRaisesRegex(ValueError, "staged files changed"):
            self.release(build=change_index, publish=True)
        self.assertEqual((self.root / prepare.CHANGELOG).read_text(), CHANGELOG)
        self.assertEqual(git(self.remote, "tag"), "")
