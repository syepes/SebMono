"""One disposable, integrity-checked generator workspace per SebMono checkout."""

import json
import os
import platform
import shutil
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import date
from hashlib import file_digest, sha256
from pathlib import Path

import finish

SOURCE = finish.SOURCE
ENGINE = SOURCE / "engine"
CACHE = SOURCE / ".sebmono-cache"


@contextmanager
def timed(label: str):
    start = time.monotonic()
    yield
    print(f"{label}: {time.monotonic() - start:.2f}s", flush=True)


def digest(value: object) -> str:
    return sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def checksum(path: Path) -> str:
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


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


def tree(root: Path, *, source: bool = False) -> dict[str, str]:
    """Hash contents, including symlink targets, without following npm workspace links."""

    def scan_error(error: OSError) -> None:
        # A partial scan must never be treated as a deliberate source deletion.
        raise error

    files = {}
    for folder, dirs, names in os.walk(root, onerror=scan_error):
        base = Path(folder)
        if source:
            # Only the generator packages are used by ttf-unhinted. Tool workspaces
            # (samples, language data, release utilities) stay in the source tree.
            dirs[:] = [
                d
                for d in dirs
                if d not in {"node_modules", ".build", "dist", ".git", "lib"}
                and not (base == root and d == "tools")
            ]
        for name in names + [d for d in dirs if (base / d).is_symlink()]:
            path = base / name
            if name == ".DS_Store" or (
                source
                and base == root
                and name
                in {"build-plans.toml", "private-build-plans.toml", "LICENSE.md"}
            ):
                continue
            relative = path.relative_to(root).as_posix()
            if source and path.is_symlink():
                raise ValueError(f"Generator source cannot be a symbolic link: {path}")
            files[relative] = (
                "link:" + os.readlink(path) if path.is_symlink() else checksum(path)
            )
    return files


def shared_settings(config: dict) -> dict:
    """Unresolved plan inheritance can make a change affect other families."""
    plans = config["buildPlans"]
    if "buildPlans." in json.dumps(plans) or any(
        name.endswith("-inherits") for plan in plans.values() for name in plan
    ):
        return config
    return {key: value for key, value in config.items() if key != "buildPlans"}


def inputs() -> tuple[dict[str, str], str, str]:
    files = tree(ENGINE, source=True)
    # The generator expands this template at runtime. A new year changes
    # the generated name table even if the TOML file has not been edited.
    parameters = "params/parameters.toml"
    if b"{{currentYear}}" in (ENGINE / parameters).read_bytes():
        files[parameters] = digest([files[parameters], date.today().year])
    manifests = {
        k: v
        for k, v in files.items()
        if Path(k).name in {"package.json", "package-lock.json"}
    }
    tools = [
        subprocess.check_output([tool, "--version"], text=True).strip()
        for tool in ("node", "npm")
    ]
    dependencies = digest([manifests, tools, sys.platform, platform.machine()])
    shared = digest(
        [
            dependencies,
            files,
            shared_settings(finish.CONFIG),
            sys.version,
            *(
                checksum(SOURCE / name)
                for name in ("finish.py", "pyproject.toml", "uv.lock")
            ),
        ]
    )
    return files, dependencies, shared


def generate(
    plans: list[str],
    jobs: int,
    clean: bool,
    files: dict[str, str],
    dependencies: str,
    lock_fds: tuple[int, ...] = (),
) -> Path:
    """Run only the required targets. The caller holds the project cache lock."""
    engine = CACHE / "engine"
    stamp = CACHE / "ready.json"
    previous = {} if clean else read_state(stamp)
    # A failed or interrupted run must not leave a cache marked usable.
    stamp.unlink(missing_ok=True)
    valid = (
        previous.get("dependencies") == dependencies
        and engine.is_dir()
        and previous.get("tree") == digest(tree(engine))
    )
    if not valid:
        if engine.exists():
            shutil.rmtree(engine)
        (engine / "tools").mkdir(parents=True)
    old = previous["files"] if valid else {}
    removed = old.keys() - files.keys()
    for name in removed:
        (engine / name).unlink(missing_ok=True)
    for name, value in files.items():
        if old.get(name) != value:
            target = engine / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ENGINE / name, target)

    if valid and old != files:
        # Geometry keys do not describe the drawing source. Verda tracks script
        # dependencies, but cannot remove orphaned modules after a deletion.
        for directory in (engine / "dist", engine / ".build/cache"):
            if directory.exists():
                shutil.rmtree(directory)
        if removed:
            for directory in engine.glob("packages/*/lib"):
                shutil.rmtree(directory)
            (engine / ".build/.verda-build-journal").unlink(missing_ok=True)
    if not valid:
        with timed("Install generator dependencies"):
            subprocess.run(
                [
                    "npm",
                    "ci",
                    "--prefer-offline",
                    "--no-fund",
                    "--no-audit",
                    "--workspace=./packages",
                    "--include-workspace-root",
                    "--omit=optional",
                    "--include=dev",
                ],
                cwd=engine,
                pass_fds=lock_fds,
                check=True,
            )
    (engine / "build-plans.toml").write_text(finish.PLAN_TEXT)
    command = [
        "npm",
        "run",
        "build",
        "--",
        *(f"ttf-unhinted::{p}" for p in plans),
        f"--jCmd={jobs}",
    ]
    with timed("Generate TrueType sources"):
        subprocess.run(command, cwd=engine, pass_fds=lock_fds, check=True)
    write_state(
        stamp,
        {"tree": digest(tree(engine)), "files": files, "dependencies": dependencies},
    )
    return engine / "dist"
