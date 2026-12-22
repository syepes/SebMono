"""Install real name tables under temporary homes without touching OS fonts."""

import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from fontTools.ttLib import TTFont, newTable

from sebmono import cli, install
from sebmono.build.cache import checksum
from sebmono.engine.metadata import style_label
from sebmono.engine.model import FACES


class LocationTests(unittest.TestCase):
    def test_platform_defaults(self):
        with patch.object(Path, "home", return_value=Path("/home/test")):
            with patch.object(install, "PLATFORM", "darwin"):
                self.assertEqual(
                    install.locations(),
                    (Path("/home/test/Library/Fonts"), Path("/Library/Fonts")),
                )
            with patch.object(install, "PLATFORM", "linux"):
                for value in ("", "relative"):
                    with patch.dict(os.environ, XDG_DATA_HOME=value):
                        self.assertEqual(
                            install.locations(),
                            (
                                Path("/home/test/.local/share/fonts"),
                                Path("/usr/local/share/fonts"),
                            ),
                        )
                with patch.dict(os.environ, XDG_DATA_HOME="/data with spaces"):
                    self.assertEqual(
                        install.locations()[0], Path("/data with spaces/fonts")
                    )

    def test_unsupported_platform(self):
        with patch.object(install, "PLATFORM", "other"), self.assertRaises(ValueError):
            install.locations()


def make_font(path, face, version="1.0.0"):
    font = TTFont()
    names = font["name"] = newTable("name")
    label = style_label(face.style) + (" Code" if face.code else "")
    for number, name in {
        5: f"Version {version}",
        6: face.stem,
        16: "SebMono " + face.family,
        17: label,
    }.items():
        names.setName(name, number, 3, 1, 1033)
    font.save(path)


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.user = self.root / "user fonts"
        self.system = self.root / "shared fonts"
        self.user.mkdir()
        self.sources = []
        manifest = []
        for face in FACES.values():
            source = self.root / face.path("TTF")
            source.parent.mkdir(parents=True, exist_ok=True)
            make_font(source, face)
            self.sources.append(source)
            manifest.append(
                f"{checksum(source)}  {source.relative_to(self.root / 'build')}\n"
            )
        self.sources.sort()
        (self.root / "build/SHA256SUMS.txt").write_text("".join(manifest))
        self.enterContext(patch.object(install, "ROOT", self.root))
        self.enterContext(
            patch.object(install, "locations", return_value=(self.user, self.system))
        )
        self.build = self.enterContext(patch.object(install.pipeline, "run"))
        self.enterContext(patch.object(install, "PLATFORM", "darwin"))
        self.commands = self.enterContext(patch.object(install, "run"))

    def invoke(self, *args):
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            cli.dispatch(cli.parser().parse_args(["install", *args]))
        return output.getvalue()

    def test_local_install_does_not_import_release_downloader(self):
        with patch.dict(sys.modules, {"sebmono.distribution": None}):
            self.assertIn("80 planned", self.invoke("--dry-run"))
        self.build.assert_called_once()

    def test_partial_install_repeat_and_explicit_update(self):
        for source in self.sources[:48]:
            (self.user / source.name).write_bytes(source.read_bytes() + b"old")
        unrelated = self.user / "another.ttf"
        unrelated.write_bytes(b"other")
        self.assertIn("32 installed, 0 updated, 0 unchanged, 48 skipped", self.invoke())
        self.assertEqual(self.build.call_args.args[0].compiler, "direct")
        for source in self.sources[:48]:
            self.assertEqual(
                (self.user / source.name).read_bytes(), source.read_bytes() + b"old"
            )
        self.assertIn("0 installed, 48 updated, 32 unchanged", self.invoke("--update"))
        times = {path: path.stat().st_mtime_ns for path in self.user.iterdir()}
        self.assertIn("80 unchanged", self.invoke("--update"))
        self.assertEqual(
            times, {path: path.stat().st_mtime_ns for path in self.user.iterdir()}
        )
        self.assertEqual(unrelated.read_bytes(), b"other")
        self.commands.assert_not_called()

    def test_renamed_copy_updated_in_place_and_duplicate_rejected(self):
        nested = self.user / "custom"
        nested.mkdir()
        renamed = nested / "renamed.ttf"
        source = self.sources[0]
        make_font(renamed, FACES[source.stem], "0.9")
        self.assertIn("79 installed, 1 updated", self.invoke("--update"))
        self.assertFalse((self.user / source.name).exists())
        self.assertEqual(checksum(renamed), checksum(source))
        (self.user / source.name).write_bytes(source.read_bytes())
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.invoke("--update")

    def test_bad_release_stops_before_writing(self):
        self.sources[-1].write_bytes(b"corrupted")
        with self.assertRaisesRegex(ValueError, "checksum"):
            self.invoke()
        self.assertFalse(list(self.user.iterdir()))

    def test_conflict_and_symlink_are_never_overwritten(self):
        target = self.user / self.sources[-1].name
        target.write_bytes(b"unrelated")
        with self.assertRaisesRegex(ValueError, "Unrecognized"):
            self.invoke("--update")
        self.assertEqual(list(self.user.iterdir()), [target])
        self.assertEqual(target.read_bytes(), b"unrelated")
        target.unlink()
        target.symlink_to(self.sources[-1])
        with self.assertRaisesRegex(ValueError, "safely replace"):
            self.invoke("--update")
        self.assertTrue(target.is_symlink())

    def test_system_scope_and_privilege_boundaries(self):
        self.system.mkdir()
        for source in self.sources:
            (self.system / source.name).write_bytes(source.read_bytes())
        target = self.system / self.sources[0].name
        target.write_bytes(target.read_bytes() + b"old")
        personal = self.user / target.name
        personal.write_bytes(target.read_bytes())
        with patch.object(os, "geteuid", return_value=501):
            self.assertIn("1 skipped", self.invoke("--system"))
            self.commands.assert_not_called()

            def simulate_sudo(program, *args):
                self.assertEqual(program, "/usr/bin/sudo")
                self.assertIn(args[0], ("/usr/bin/install", "/bin/mv"))
                subprocess.run(args, check=True)

            self.commands.side_effect = simulate_sudo
            self.assertIn("may overlap", self.invoke("--system", "--update"))
        self.assertEqual(checksum(target), checksum(self.sources[0]))
        self.assertNotEqual(checksum(personal), checksum(target))

    def test_permission_denied(self):
        with patch.object(os, "geteuid", return_value=501):
            self.commands.side_effect = PermissionError("denied")
            with self.assertRaises(PermissionError):
                self.invoke("--system")
        self.assertFalse(self.system.exists())

    def test_interrupt_rolls_back_replacements_and_new_files(self):
        target = self.user / self.sources[0].name
        old = self.sources[0].read_bytes() + b"old"
        target.write_bytes(old)
        publish = install.publish

        def interrupt(stage, dest, *args):
            if dest.name == self.sources[2].name:
                raise KeyboardInterrupt
            publish(stage, dest, *args)

        with (
            patch.object(install, "publish", interrupt),
            self.assertRaises(KeyboardInterrupt),
        ):
            self.invoke("--update")
        self.assertEqual(list(self.user.iterdir()), [target])
        self.assertEqual(target.read_bytes(), old)

    def test_failed_stage_cleanup_rolls_back_new_font(self):
        remove = install.remove

        def fail_cleanup(path, elevated):
            remove(path, elevated)
            if path.name.startswith(".sebmono-"):
                raise OSError("cleanup interrupted")

        with (
            patch.object(install, "remove", fail_cleanup),
            self.assertRaisesRegex(OSError, "cleanup interrupted"),
        ):
            self.invoke()
        self.assertFalse(list(self.user.iterdir()))

    def test_linux_refresh_only_after_changes(self):
        with patch.object(install, "PLATFORM", "linux"):
            self.invoke()
            self.invoke()
            self.commands.assert_called_once_with("fc-cache", "-f", self.user)

    def test_refresh_failure_reports_installed_files(self):
        with patch.object(install, "PLATFORM", "linux"):
            self.commands.side_effect = FileNotFoundError("fc-cache")
            with self.assertRaisesRegex(
                OSError, "Fonts installed but cache refresh failed"
            ):
                self.invoke()
        self.assertEqual(len(list(self.user.glob("*.ttf"))), 80)

    def test_scoped_removal_and_modified_files(self):
        opts = ["--family", "Nano", "--edition", "Code", "--style", "Regular"]
        self.assertIn("1 planned", self.invoke(*opts, "--dry-run"))
        self.assertEqual(list(self.user.iterdir()), [])
        self.assertIn("1 installed", self.invoke(*opts))
        target = self.user / "SebMonoNanoCode-Regular.ttf"
        original = target.read_bytes()

        def uninstall(*extra):
            with redirect_stdout(StringIO()):
                cli.dispatch(cli.parser().parse_args(["uninstall", *opts, *extra]))

        uninstall("--dry-run")
        self.assertEqual(target.read_bytes(), original)
        target.write_bytes(original + b"modification")
        with self.assertRaisesRegex(ValueError, "modified"):
            self.invoke(*opts, "--update")
        uninstall()
        self.assertTrue(target.exists())
        target.write_bytes(original)
        uninstall()
        self.assertFalse(target.exists())
        target.write_bytes(original)
        uninstall()
        self.assertTrue(target.exists())

    def test_release_install_and_rejection(self):
        from sebmono import distribution, release

        out = self.root / "assets"
        build = self.root / "build"
        (build / "OFL.txt").write_text("OFL")
        (build / "WOFF2").mkdir()
        (build / "WOFF2/seb-mono.css").touch()
        release.package(build, out, "v1.0.0", dict(TTF=self.sources, WOFF2=[]))

        def get(url, limit):
            if url.endswith("/latest"):
                return b'{"tag_name":"v1.0.0"}'
            return (out / url.split("/")[-1]).read_bytes()

        with patch.object(distribution, "download", side_effect=get):
            self.assertIn(
                "8 installed",
                self.invoke(
                    "--from-release", "--family", "Slim", "--edition", "Standard"
                ),
            )
            self.build.assert_not_called()
            (out / "SHA256SUMS.txt").write_text("bad")
            with self.assertRaisesRegex(ValueError, "checksum"):
                self.invoke("--from-release")
        self.assertEqual(len(list(self.user.glob("*.ttf"))), 8)

    def test_windows_scopes_and_registry_rollback(self):
        with (
            patch.object(install, "PLATFORM", "win32"),
            patch("sebmono.windows.register", side_effect=PermissionError()),
        ):
            with self.assertRaises(PermissionError):
                self.invoke("--family", "Nano", "--style", "Regular")
            self.assertFalse(list(self.user.glob("*.ttf")))
            self.assertFalse((self.user / install.RECEIPT).exists())

    def test_windows_registry_values_and_notifications(self):
        import ctypes
        from contextlib import nullcontext
        from unittest.mock import MagicMock
        from sebmono.windows import register

        registry = MagicMock()
        registry.CreateKeyEx.return_value = nullcontext("fonts")
        registry.QueryValueEx.side_effect = FileNotFoundError
        user32 = MagicMock()
        with (
            patch.dict(sys.modules, winreg=registry),
            patch.object(ctypes, "windll", create=True) as libs,
        ):
            libs.user32 = user32
            for system, directory in ((True, self.system), (False, self.user)):
                source = self.sources[0]
                target = directory / source.name
                value = target.name if system else str(target)
                name = target.stem + " (TrueType)"
                registry.QueryValueEx.side_effect = FileNotFoundError
                register([install.Change(source, target, "digest", None)], system)
                registry.SetValueEx.assert_called_with(
                    "fonts", name, 0, registry.REG_SZ, value
                )
                hive = (
                    registry.HKEY_LOCAL_MACHINE
                    if system
                    else registry.HKEY_CURRENT_USER
                )
                self.assertIs(registry.CreateKeyEx.call_args.args[0], hive)
                registry.QueryValueEx.side_effect = None
                registry.QueryValueEx.return_value = (value, registry.REG_SZ)
                register([install.Change(None, target, None, "digest")], system)
                registry.DeleteValue.assert_called_with("fonts", name)
                registry.QueryValueEx.return_value = ("another.ttf", registry.REG_SZ)
                with self.assertRaisesRegex(ValueError, "registration"):
                    register([install.Change(source, target, "digest", None)], system)
            self.assertEqual(user32.SendMessageTimeoutW.call_count, 4)
