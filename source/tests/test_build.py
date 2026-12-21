"""Focused build tests. No npm installation or release writes are required."""

import subprocess
import sys
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from fontTools.ttLib import TTFont, newTable

import build
import compatibility
import engine_cache as cache
import finish
import publication

NANO = "SebMonoNano"
NANO_PLANS = ["SebMonoNanoCode", NANO]
SLIM = "SebMonoSlim"


class FamilyTests(unittest.TestCase):
    def test_grouped_names_and_paths(self):
        pairs = finish.family_pairs()
        self.assertEqual(len(pairs), 5)
        paths = set()
        for pair in pairs.values():
            standard, code = pair["Standard"], pair["Code"]
            family = finish.family_name(standard)
            self.assertEqual(finish.family_name(code), family)
            for key in (standard, code):
                for path in build.paths(key):
                    self.assertEqual(Path(path).parent.name, family)
                    self.assertNotIn(path, paths)
                    paths.add(path)
        self.assertEqual(len(paths), 160)

    def test_style_names_and_legacy_links(self):
        labels = set()
        for code in (False, True):
            for style in finish.STYLES:
                font = TTFont()
                names = font["name"] = newTable("name")
                font["OS/2"] = newTable("OS/2")
                font["OS/2"].fsSelection = 0
                for name_id in (1, 3, 4, 6, 16, 17, 21, 22):
                    names.setName("source", name_id, 3, 1, 0x409)
                finish.name_face(font, "SebMono Nano", style, code)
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

    def test_compatibility_font_keeps_shaping_and_outlines(self):
        # Use the shipped font as an integration fixture when available.
        path = (
            finish.SOURCE.parent / "build/TTF/SebMono Nano/SebMonoNanoCode-Regular.ttf"
        )
        if not path.is_file():
            self.skipTest("Requires a complete desktop release")
        data = path.read_bytes()
        split = compatibility.split_face(data, "SebMonoNanoCode", "Regular")
        with TTFont(BytesIO(data)) as original, TTFont(BytesIO(split)) as separate:
            self.assertEqual(separate["name"].getDebugName(16), "SebMono Nano Code")
            self.assertEqual(separate["name"].getDebugName(17), "Regular")
            for table in ("GSUB", "GPOS", "glyf", "hmtx", "cmap"):
                self.assertEqual(original.reader[table], separate.reader[table])


class TemporaryRoot(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()


class SelectionTests(TemporaryRoot):
    def setUp(self):
        super().setUp()
        self.plans = {key: cache.digest(plan) for key, plan in finish.PLANS.items()}
        outputs = {}
        for key in self.plans:
            for name in build.paths(key):
                path = self.root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"verified")
                outputs[name] = cache.checksum(path)
        self.previous = dict(
            shared="original", plans=self.plans.copy(), outputs=outputs, complete=True
        )

    def select(self, family=NANO, shared="original", clean=False):
        return build.select(self.root, self.previous, shared, self.plans, family, clean)

    def test_no_change_and_clean_build(self):
        self.assertEqual(self.select(None), [])
        self.assertEqual(self.select(), [])
        self.assertCountEqual(self.select(clean=True), NANO_PLANS)
        self.assertEqual(self.select(None, clean=True), list(self.plans))

    def test_local_and_shared_edits(self):
        self.plans[NANO] = "changed"
        self.assertEqual(self.select(), [NANO])
        self.assertEqual(self.select(None), [NANO])
        self.assertEqual(self.select(shared="new macro"), list(self.plans))

    def test_cross_plan_inheritance_invalidates_shared_inputs(self):
        plans = {"A": {"weights": {"inherits": "buildPlans.B"}}, "B": {}}
        config = {"buildPlans": plans}
        before = cache.digest(cache.shared_settings(config))
        plans["B"]["weights"] = {"Regular": 410}
        self.assertNotEqual(before, cache.digest(cache.shared_settings(config)))

    def test_invalid_siblings_are_repaired(self):
        (self.root / build.paths(NANO)[-1]).unlink()
        (self.root / build.paths(SLIM)[0]).write_bytes(b"broken")
        self.assertCountEqual(self.select(), [NANO, SLIM])

    def test_unknown_fonts_are_never_silently_removed(self):
        extra = self.root / "build/TTF/other.ttf"
        extra.write_bytes(b"other")
        with self.assertRaisesRegex(ValueError, "Untracked font"):
            self.select()
        self.assertEqual(extra.read_bytes(), b"other")

    def test_old_output_is_untrusted_but_new_preview_is_narrow(self):
        self.previous = {}
        self.assertEqual(self.select(), list(self.plans))
        self.root = self.root / "experiment"
        self.assertCountEqual(self.select(), NANO_PLANS)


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
        cache.write_state(
            pending / "changes.json", {"Compare.html": True, "build/new.ttf": False}
        )
        with publication.staging(self.root):
            self.assertEqual(target.read_text(), "before")
            self.assertFalse(new.exists())
        self.assertFalse(pending.exists())

    def test_writer_waits_for_lock(self):
        program = """
import publication,sys
from pathlib import Path
print("ready", flush=True)
with publication.locked(Path(sys.argv[1])):
    print("locked", flush=True)
"""
        with publication.locked(self.root):
            child = subprocess.Popen(
                [sys.executable, "-B", "-c", program, str(self.root)],
                cwd=build.SOURCE,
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
            publication.destination(self.root, "build/../source/build.py")


class EngineTests(TemporaryRoot):
    def test_year_template_invalidates_fonts_but_keeps_dependencies(self):
        parameters = self.root / "params/parameters.toml"
        parameters.parent.mkdir()
        parameters.write_text('naming.copyright = "2026-{{currentYear}}"')
        with (
            patch.object(cache, "ENGINE", self.root),
            patch.object(cache.subprocess, "check_output", return_value="locked"),
            patch.object(cache, "date") as clock,
        ):
            clock.today.return_value.year = 2026
            files, dependencies, shared = cache.inputs()
            clock.today.return_value.year = 2027
            updated_files, updated_dependencies, updated_shared = cache.inputs()
            self.assertNotEqual(files, updated_files)
            self.assertNotEqual(shared, updated_shared)
            self.assertEqual(dependencies, updated_dependencies)
            parameters.write_text('naming.copyright = "2026"')
            fixed = cache.inputs()
            clock.today.return_value.year = 2028
            self.assertEqual(cache.inputs(), fixed)

    def test_missing_source_is_not_an_empty_tree(self):
        with self.assertRaises(FileNotFoundError):
            cache.tree(self.root / "missing", source=True)

    def test_damaged_build_record_forces_fresh_selection(self):
        record = self.root / "state.json"
        cache.write_state(record, {"shared": "original"})
        record.write_text(record.read_text().replace("original", "edited"))
        self.assertEqual(cache.read_state(record), {})

    def test_reuse_invalidation_and_failure(self):
        engine = self.root / "inputs"
        engine.mkdir()
        stub = engine / "example.ptl"
        stub.write_text("drawing")
        work = self.root / "cache"
        work.mkdir()
        with (
            patch.object(cache, "CACHE", work),
            patch.object(cache, "ENGINE", engine),
            patch.object(cache.subprocess, "run") as run,
        ):

            def generate(deps="locked", clean=False):
                run.reset_mock()
                cache.generate([NANO], 1, clean, cache.tree(engine), deps)
                return [call.args[0][1] for call in run.call_args_list]

            self.assertEqual(generate(), ["ci", "run"])
            self.assertEqual(generate(), ["run"])
            stub.write_text("edited")
            self.assertEqual(generate(), ["run"])
            self.assertEqual((work / "engine/example.ptl").read_text(), "edited")
            stub.unlink()
            self.assertEqual(generate(), ["run"])
            self.assertFalse((work / "engine/example.ptl").exists())
            (work / "engine/broken").touch()
            self.assertEqual(generate(), ["ci", "run"])
            self.assertEqual(generate("different"), ["ci", "run"])
            self.assertEqual(generate(clean=True), ["ci", "run"])
            run.side_effect = OSError("interrupted")
            with self.assertRaises(OSError):
                generate()
            run.side_effect = None
            self.assertEqual(generate(), ["ci", "run"])


class WorkflowTests(TemporaryRoot):
    """Drive the publisher and real hash checks with a small stand-in for npm."""

    def setUp(self):
        super().setUp()
        self.shared = "engine-v1"
        self.preview = "template-v1"
        self.plans = {key: plan.copy() for key, plan in finish.PLANS.items()}
        for context in (
            patch.object(cache, "CACHE", self.root / "work"),
            patch.object(
                cache, "inputs", side_effect=lambda: ({}, "tools", self.shared)
            ),
            patch.object(finish, "PLANS", self.plans),
            patch.object(build, "preview_key", side_effect=lambda: self.preview),
            patch.object(cache, "generate", return_value=self.root / "raw"),
            patch.object(build.assemble, "artifacts", side_effect=self.assemble),
        ):
            self.enterContext(context)
        self.finish = self.enterContext(
            patch.object(build, "finish_fonts", side_effect=self.write_fonts)
        )
        self.output = self.root / "result"

    def write_fonts(self, dist, stage, selected, jobs):
        for key in selected:
            for name in build.paths(key):
                path = stage / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(cache.digest([self.shared, self.plans[key]]).encode())

    def assemble(self, stage, *, existing):
        return {stage / name: self.preview.encode() for name in build.PREVIEW}

    def request(self, family=None, clean=False):
        self.finish.reset_mock()
        build.build(self.output, family, 1, clean)
        if not self.finish.called:
            return []
        return self.finish.call_args.args[2]

    def test_release_edit_preview_and_repair(self):
        self.assertEqual(self.request(), list(self.plans))
        self.assertEqual(self.request(), [])
        sibling = self.output / build.paths(SLIM)[0]
        before = sibling.stat().st_ino
        self.plans[NANO]["variants"] = {"design": {"zero": "slashed"}}
        self.assertEqual(self.request(NANO), [NANO])
        self.assertEqual(sibling.stat().st_ino, before)
        self.preview = "template-v2"
        self.assertEqual(self.request(), [])
        self.assertEqual((self.output / "Compare.html").read_text(), self.preview)
        (self.output / "Compare.html").unlink()
        self.assertEqual(self.request(), [])
        self.assertTrue((self.output / "Compare.html").exists())
        self.shared = "new shared glyph"
        self.assertEqual(self.request(NANO), list(self.plans))
        self.assertEqual(self.request(NANO), [])
        incremental = cache.tree(self.output / "build")
        self.request(clean=True)
        self.assertEqual(incremental, cache.tree(self.output / "build"))

    def test_output_directories_are_independent(self):
        self.request()
        self.output = self.root / "trial"
        self.assertCountEqual(self.request(NANO), NANO_PLANS)
        self.assertFalse((self.output / "Compare.html").exists())
        self.assertEqual(self.request(NANO), [])
        self.assertEqual(
            self.request(), [key for key in self.plans if key not in NANO_PLANS]
        )

    def test_source_edit_during_build_does_not_publish(self):
        self.request()
        original = cache.tree(self.output / "build")

        def changed_during_finish(*args):
            self.write_fonts(*args)
            self.shared = "changed"

        self.finish.side_effect = changed_during_finish
        with self.assertRaisesRegex(ValueError, "Source changed"):
            self.request(clean=True)
        self.assertEqual(original, cache.tree(self.output / "build"))
