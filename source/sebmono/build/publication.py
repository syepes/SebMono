"""Serialize publishers and recover a release if publication is interrupted."""

import json
import os
import shutil
import tempfile
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path

from sebmono.locking import locked
from sebmono.paths import BASELINE, ROOT


def digest(value: object) -> str:
    return sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def read_state(path: Path) -> dict:
    try:
        record = json.loads(path.read_bytes())
        if isinstance(record, dict) and record.get("checksum") == digest(
            record.get("data")
        ):
            return record["data"] if isinstance(record.get("data"), dict) else {}
    except (FileNotFoundError, ValueError):
        pass
    return {}


def write_state(path: Path, data: dict) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(
        json.dumps({"data": data, "checksum": digest(data)}, sort_keys=True)
    )
    temporary.replace(path)


STATE = Path(".sebmono/state.json")
PREPARED = Path(".sebmono/prepared.json")
# Only these tracked files may be replaced by the release transaction.
RELEASE_FILES = (
    "source/pyproject.toml",
    "source/uv.lock",
    "README.md",
    "CHANGELOG.md",
    BASELINE.relative_to(ROOT).as_posix(),
    "Compare.html",
)


def destination(root: Path, name: str) -> Path:
    relative = Path(name)
    if (
        relative not in (STATE, PREPARED)
        and name not in RELEASE_FILES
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
