"""Serialize publishers and recover a release if publication is interrupted."""

import os
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

from engine_cache import read_state, write_state

STATE = Path(".sebmono/state.json")


@contextmanager
def locked(directory: Path):
    """Use a kernel lock so a terminated process never leaves a stale lock."""
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX)
        # A live npm child must retain the engine lock if its parent is killed.
        yield () if os.name == "nt" else (lock.fileno(),)


def destination(root: Path, name: str) -> Path:
    relative = Path(name)
    if (
        relative != STATE
        and name != "Compare.html"
        and not relative.is_relative_to("build")
    ):
        raise ValueError(f"Unexpected build path: {name}")
    path = root / relative
    if ".." in relative.parts or path.resolve() != path:
        raise ValueError(f"Unsafe build path: {name}")
    if path.exists() and not path.is_file():
        raise ValueError(f"Expected a file at {path}")
    for parent in path.parents:
        if parent == root:
            break
        if parent.exists() and not parent.is_dir():
            raise ValueError(f"Expected a directory at {parent}")
    return path


def backup(source: Path, target: Path) -> None:
    target.parent.mkdir(exist_ok=True, parents=True)
    try:
        os.link(source, target)
    except OSError:
        shutil.copy2(source, target)


def recover(root: Path) -> None:
    """Rollback is repeatable, including if recovery itself was interrupted."""
    pending = root / ".sebmono/pending"
    journal = pending / "changes.json"
    if journal.exists():
        changes = read_state(journal)
        if not changes:
            raise ValueError(f"Cannot read rollback journal {journal}")
        for name, existed in changes.items():
            path = destination(root, name)
            if existed:
                temporary = pending / "restore"
                temporary.unlink(missing_ok=True)
                backup(pending / "previous" / name, temporary)
                temporary.replace(path)
            else:
                path.unlink(missing_ok=True)
        journal.unlink()
    if pending.exists():
        shutil.rmtree(pending)


@contextmanager
def staging(root: Path):
    """Hold the output lock until every replacement or rollback is complete."""
    with locked(root / ".sebmono"):
        recover(root)
        pending = root / ".sebmono/pending"
        pending.mkdir()
        stage = Path(tempfile.mkdtemp(dir=pending, prefix="new-"))
        try:
            yield stage
        finally:
            recover(root)


def commit(root: Path, stage: Path, obsolete: set[str]) -> None:
    pending = stage.parent
    journal = pending / "changes.json"
    names = {p.relative_to(stage).as_posix() for p in stage.rglob("*") if p.is_file()}
    changes = {}
    for name in sorted(names | obsolete):
        path = destination(root, name)
        changes[name] = path.is_file()
        if path.is_file():
            backup(path, pending / "previous" / name)
    # Backups and journal precede the first replacement. Removing the journal
    # commits the entire set, including the matching input and output hashes.
    write_state(journal, changes)
    for name in changes:
        path = root / name
        if name in names:
            path.parent.mkdir(exist_ok=True, parents=True)
            (stage / name).replace(path)
        else:
            path.unlink(missing_ok=True)
    journal.unlink()
