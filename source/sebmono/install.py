"""Install the verified desktop release into one macOS, Windows or Linux font directory."""

import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from fontTools.ttLib import TTFont, TTLibError

from sebmono.build import assemble, pipeline
from sebmono.build.cache import checksum
from sebmono.engine.metadata import style_label
from sebmono.engine.model import FACES
from sebmono.locking import locked
from sebmono.paths import ROOT

PLATFORM = sys.platform


def locations():
    home = Path.home()
    if PLATFORM == "darwin":
        return home / "Library/Fonts", Path("/Library/Fonts")
    if PLATFORM == "linux":
        data = Path(os.environ.get("XDG_DATA_HOME", ""))
        if not data.is_absolute():
            data = home / ".local/share"
        return data / "fonts", Path("/usr/local/share/fonts")
    if PLATFORM == "win32":
        if not all(os.getenv(k) for k in ("LOCALAPPDATA", "WINDIR")):
            raise ValueError("Missing Windows font directories")
        return Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts", Path(
            os.environ["WINDIR"]
        ) / "Fonts"
    raise ValueError("Font installation requires macOS, Windows or Linux")


def release(root):
    """Derive paths from the face inventory, never from untrusted manifest paths."""
    build = root / "build"
    hashes = {}
    for line in (build / "SHA256SUMS.txt").read_text().splitlines():
        digest, separator, name = line.partition("  ")
        if not separator or name in hashes:
            raise ValueError(f"Invalid checksum entry: {line}")
        hashes[name] = digest

    sources = {}
    for path in assemble.release_files(build, "TTF"):
        expected = hashes.get(path.relative_to(build).as_posix())
        if not expected or path.resolve() != path or checksum(path) != expected:
            raise ValueError(f"Missing or incorrect checksum for {path}")
        sources[path.stem] = (path, expected)
    return sources


def identity(path):
    """Find SebMono faces even if the user renamed the file."""
    try:
        with TTFont(path, lazy=True) as font:
            names = font["name"]
            stem = names.getDebugName(6)
            face = FACES.get(stem)
            if face is None:
                return None
            label = style_label(face.style) + (" Code" if face.code else "")
            if (
                names.getDebugName(16) != f"SebMono {face.family}"
                or names.getDebugName(17) != label
            ):
                raise ValueError(f"Inconsistent SebMono identity in {path}")
            return stem
    except (TTLibError, KeyError):
        return None


def inventory(directory):
    found = defaultdict(list)
    if directory.exists():
        for path in directory.rglob("*"):
            if path.suffix.lower() not in {".ttf", ".otf"} or not path.is_file():
                continue
            stem = identity(path)
            if stem:
                found[stem].append(path)
    return found


@dataclass(frozen=True)
class Change:
    source: Path | None
    target: Path
    digest: str | None
    previous: str | None


def plan(sources, directory, update):
    found = inventory(directory)
    changes, skipped = [], []
    for stem, (source, digest) in sources.items():
        matches = found[stem]
        if len(matches) > 1:
            raise ValueError(f"Duplicate {stem} fonts: {', '.join(map(str, matches))}")
        default = directory / source.name
        if os.path.lexists(default) and default not in matches:
            raise ValueError(
                f"Unrecognized file at {default}. Resolve the conflict first."
            )
        if not matches:
            changes.append(Change(source, default, digest, None))
            continue
        target = matches[0]
        if target.resolve() != target or target.suffix.lower() != ".ttf":
            raise ValueError(f"Cannot safely replace {target}")
        previous = checksum(target)
        if previous != digest:
            if update:
                changes.append(Change(source, target, digest, previous))
            else:
                skipped.append(stem)
    return changes, skipped


def run(*args):
    result = subprocess.run(args)
    if result.returncode:
        raise OSError(f"{args[0]} failed with status {result.returncode}")


@contextmanager
def directory_lock(directory, elevated):
    # Serialize installers from different checkouts without leaving a lock in Fonts.
    if PLATFORM == "win32":
        with locked(directory / ".sebmono"):
            yield
        return
    import fcntl

    if not directory.exists():
        if elevated:
            run("/usr/bin/sudo", "/bin/mkdir", "-p", directory)
        else:
            directory.mkdir(parents=True, exist_ok=True)
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


@contextmanager
def staged(source, target, digest, elevated):
    """Keep the new file on the destination filesystem for atomic publication."""
    stage = target.with_name(f".sebmono-{uuid4().hex}")
    try:
        if elevated:
            run("/usr/bin/sudo", "/usr/bin/install", "-m", "0644", source, stage)
        else:
            with source.open("rb") as src, stage.open("xb") as dst:
                shutil.copyfileobj(src, dst)
                if os.name != "nt":
                    os.fchmod(dst.fileno(), 0o644)
        if checksum(stage) != digest:
            raise ValueError(f"Staged checksum mismatch: {target}")
        yield stage
    finally:
        if stage.exists():
            remove(stage, elevated)


def publish(stage, target, previous, elevated):
    if target.is_symlink() or checksum(target) != previous:
        raise ValueError(f"Destination changed during installation: {target}")
    # A hard link fails if another writer creates a missing file first.
    if elevated:
        run("/usr/bin/sudo", "/bin/mv" if previous else "/bin/ln", stage, target)
    elif previous:
        stage.replace(target)
    else:
        os.link(stage, target)


def remove(path, elevated):
    if elevated:
        run("/usr/bin/sudo", "/bin/rm", path)
    else:
        path.unlink()


def apply(changes, elevated, system=False):
    """Keep rollback copies outside the font search path until all writes succeed."""
    work = Path(tempfile.mkdtemp(prefix="sebmono-install-"))
    installed = []
    backups = {item.target: work / str(i) for i, item in enumerate(changes)}
    try:
        for item in changes:
            if item.previous:
                shutil.copy2(item.target, backups[item.target])
                if checksum(backups[item.target]) != item.previous:
                    raise ValueError(f"Font changed during backup: {item.target}")
        for item in changes:
            if item.source is None:
                if item.target.is_symlink() or checksum(item.target) != item.previous:
                    raise ValueError(f"Changed file: {item.target}")
                remove(item.target, elevated)
                installed.append(item)
                continue
            with staged(item.source, item.target, item.digest, elevated) as stage:
                publish(stage, item.target, item.previous, elevated)
                installed.append(item)
        if PLATFORM == "win32":
            from sebmono.windows import register

            register(changes, system)
    except BaseException:
        try:
            for item in reversed(installed):
                if item.previous:
                    backup = backups[item.target]
                    with staged(backup, item.target, item.previous, elevated) as stage:
                        if not elevated:
                            shutil.copystat(backup, stage)
                        publish(stage, item.target, item.digest, elevated)
                elif (
                    not item.target.is_symlink()
                    and checksum(item.target) == item.digest
                ):
                    remove(item.target, elevated)
        except BaseException as error:
            raise OSError(f"Rollback incomplete. Recovery files: {work}") from error
        shutil.rmtree(work)
        raise
    shutil.rmtree(work)


RECEIPT = ".sebmono-installed.json"


def managed(directory):
    path = directory / RECEIPT
    if path.is_symlink():
        raise ValueError(f"Unsafe receipt {path}")
    if not path.exists():
        return {}
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or any(
        k not in FACES or not isinstance(v, str) or len(v) != 64
        for k, v in data.items()
    ):
        raise ValueError("Invalid installation receipt")
    return data


def destination(system):
    user, shared = locations()
    if system and shared.resolve() != shared:
        raise ValueError(f"Unsafe system font directory: {shared}")
    user, shared = user.resolve(), shared.resolve()
    if user.is_relative_to(shared) or shared.is_relative_to(user):
        raise ValueError("Unsafe or overlapping font directories")
    directory, other = (shared, user) if system else (user, shared)
    return directory, other, system and os.name != "nt" and os.geteuid() != 0


def transact(directory, changes, records, elevated, system):
    if not changes:
        return
    # Only new files and previously managed paths are owned by this installer.
    # An explicit upgrade of a manually installed face preserves its ownership.
    new = records.copy()
    for change in changes:
        stem = change.target.stem
        if change.source is None:
            del new[stem]
        elif change.previous is None or stem in records:
            new[stem] = change.digest
    with tempfile.TemporaryDirectory() as work:
        if new != records:
            target = directory / RECEIPT
            source = Path(work) / RECEIPT
            source.write_text(json.dumps(new, sort_keys=True))
            changes = [
                *changes,
                Change(source, target, checksum(source), checksum(target)),
            ]
        apply(changes, elevated, system)


def uninstall(args):
    directory, _, elevated = destination(args.system)
    if not directory.exists():
        print("No managed fonts.")
        return
    changes = []
    with nullcontext() if args.dry_run else directory_lock(directory, elevated):
        records = managed(directory)
        for stem in pipeline.select(args):
            if stem not in records:
                continue
            path = directory / (stem + ".ttf")
            if (
                path.is_symlink()
                or checksum(path) != records[stem]
                or identity(path) != stem
            ):
                print(f"Skipped modified or missing file {path}")
                continue
            changes.append(Change(None, path, None, records[stem]))
            if args.dry_run:
                print(f"Would remove {path}")
        if args.dry_run:
            return
        transact(directory, changes, records, elevated, args.system)
    print(f"{len(changes)} removed from {directory}")
    refresh(changes, elevated, directory)


def install(args):
    directory, other, elevated = destination(args.system)
    selected = pipeline.select(args)
    if not args.from_release:
        pipeline.run(args.build_args)
    with (
        tempfile.TemporaryDirectory() as work,
        nullcontext() if args.from_release else locked(ROOT / ".sebmono"),
    ):
        if args.from_release:
            from sebmono.distribution import fetch

            sources = fetch(Path(work), selected)
        else:
            sources = {s: v for s, v in release(ROOT).items() if s in selected}
        overlap = inventory(other).keys() & sources.keys()
        if overlap:
            print(
                f"Warning: {len(overlap)} SebMono styles in {other} may overlap. Leaving that installation untouched.",
                file=sys.stderr,
            )
        with nullcontext() if args.dry_run else directory_lock(directory, elevated):
            records = managed(directory)
            changes, skipped = plan(sources, directory, args.update)
            for change in changes:
                stem = change.source.stem
                if stem in records and (
                    change.target != directory / (stem + ".ttf")
                    or change.previous != records[stem]
                ):
                    raise ValueError(f"Managed font was modified or moved: {stem}")
            if args.dry_run:
                for stem in skipped:
                    print(f"Would skip {stem} (use --update)")
                for change in changes:
                    print(
                        "Would update" if change.previous else "Would install",
                        change.target,
                    )
                print(f"{len(changes)} planned, {len(skipped)} skipped.")
                return
            transact(directory, changes, records, elevated, args.system)

    added = sum(item.previous is None for item in changes)
    updated = len(changes) - added
    unchanged = len(sources) - len(changes) - len(skipped)
    print(
        f"{directory}: {added} installed, {updated} updated, "
        f"{unchanged} unchanged, {len(skipped)} skipped."
    )
    if skipped:
        print(f"Use --update to replace: {', '.join(skipped)}")
    refresh(changes, elevated, directory)


def refresh(changes, elevated, directory):
    if changes and PLATFORM == "linux":
        command = ["/usr/bin/sudo", "/usr/bin/fc-cache"] if elevated else ["fc-cache"]
        try:
            run(*command, "-f", directory)
        except OSError as error:
            raise OSError(
                f"Fonts installed but cache refresh failed. "
                f"Check Fontconfig and run {shlex.join([*command, '-f', str(directory)])}: {error}"
            ) from error
    if changes:
        print("Restart open applications to load the installed fonts.")
