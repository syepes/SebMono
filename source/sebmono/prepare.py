"""Prepare a SebMono release from the Git index in an isolated checkout."""

import os
import re
import subprocess
import sys
import tempfile
import tomllib
from datetime import date
from hashlib import sha256
from pathlib import Path

from sebmono.build import publication
from sebmono.build.publication import PREPARED, RELEASE_FILES, STATE
from sebmono.changelog import promote, release_notes
from sebmono.release_git import Snapshot, git, preflight

PROJECT, LOCK, README, CHANGELOG, BASELINE, COMPARE = RELEASE_FILES


def version_key(version: str) -> tuple[int, ...]:
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        raise ValueError(
            "Expected MAJOR.MINOR.PATCH without a tag prefix or leading zeros"
        )
    parts = tuple(map(int, version.split(".")))
    if parts[0] > 32767:
        raise ValueError("OpenType revision requires major <= 32767")
    return parts


def revisions(root: Path, version: str, today: date) -> dict[str, str]:
    project = git(root, "show", f":{PROJECT}")
    current = tomllib.loads(project)["project"]["version"]
    if version_key(version) < version_key(current):
        raise ValueError(f"Cannot downgrade SebMono {current} to {version}")
    readme = git(root, "show", f":{README}")
    heading = f"# SebMono {current}"
    if not readme.startswith(heading + "\n"):
        raise ValueError(f"Expected {heading} in {README}")
    project = project.replace(f'version = "{current}"', f'version = "{version}"', 1)
    if tomllib.loads(project)["project"]["version"] != version:
        raise ValueError(f"Could not update project.version in {PROJECT}")
    changelog = promote(git(root, "show", f":{CHANGELOG}"), current, version, today)
    release_notes(changelog, version)
    return {
        PROJECT: project,
        README: readme.replace(heading, f"# SebMono {version}", 1),
        CHANGELOG: changelog,
    }


def hashes(root: Path) -> dict[str, str]:
    return {
        name: sha256((root / name).read_bytes()).hexdigest() for name in RELEASE_FILES
    }


def check_edits(root: Path, version: str) -> date:
    receipt = publication.read_state(root / PREPARED)
    if receipt.get("version") != version:
        receipt = {}
    changed = git(root, "diff", "--name-only", "-z", "--", *RELEASE_FILES).split("\0")
    for name in RELEASE_FILES:
        path = publication.destination(root, name)
        if not path.is_file() or (
            name in changed
            and sha256(path.read_bytes()).hexdigest()
            != receipt.get("hashes", {}).get(name)
        ):
            raise ValueError(
                f"Unstaged release file: {name}. Stage or set aside your edits."
            )
    return date.fromisoformat(receipt["date"]) if receipt else date.today()


def comparable(report: str) -> str:
    """Ignore only SebMono's own version column and desktop file digests."""
    report = re.sub(
        r"^(\| SebMono [^|]+ \| )\d+\.\d+\.\d+(?= \| )",
        r"\1VERSION",
        report,
        flags=re.M,
    )
    return re.sub(
        r"^[0-9a-f]{64}(?=  SebMono\w+-Regular\.ttf$)", "HASH", report, flags=re.M
    )


def build(work: Path, version: str) -> None:
    env = dict(os.environ, SEBMONO_RELEASE_TAG=f"v{version}", UV_PYTHON=sys.executable)
    for key in ("VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT", "PYTHONPATH"):
        env.pop(key, None)

    def uv(*args: str, capture: bool = False) -> str:
        result = subprocess.run(
            [env.get("UV", "uv"), *args],
            cwd=work / "source",
            env=env,
            stdout=subprocess.PIPE if capture else None,
            encoding="utf-8",
        )
        if result.returncode:
            raise ValueError(f"Release check failed: uv {' '.join(args)}")
        return result.stdout or ""

    lock = work / LOCK
    expected = tomllib.loads(lock.read_text())
    for package in expected["package"]:
        if package["name"] == "sebmono":
            package["version"] = version
    uv("lock")
    if tomllib.loads(lock.read_text()) != expected:
        raise ValueError(
            "uv changed dependencies. Review and stage the lockfile separately."
        )
    run = ("run", "--locked")
    if uv(*run, "sebmono", "--version", capture=True).strip() != f"SebMono {version}":
        raise ValueError("CLI version does not match the release")
    uv(*run, "sebmono", "build", "--clean")
    uv(*run, "sebmono", "verify")
    uv(*run, "python", "-m", "sebmono.qa.visual")
    baseline = work / BASELINE
    report = uv(*run, "sebmono", "compare", capture=True)
    if comparable(report) != comparable(baseline.read_text()):
        raise ValueError(
            "Comparison metrics or references changed. Review and stage the baseline first."
        )
    baseline.write_text(report)
    uv(*run, "sebmono", "compare", "--check")


def prepare(root: Path, version: str, *, dry_run: bool, publish: bool) -> None:
    version_key(version)
    preflight(root, version, publish)
    snapshot = Snapshot.capture(root)
    print(f"SebMono {version} from staged files")
    print(git(root, "diff", "--cached", "--name-status"), end="")
    print(
        "Release updates:",
        *RELEASE_FILES,
        "build/ (local only)",
        sep="\n  ",
        flush=True,
    )
    today = check_edits(root, version)
    updates = revisions(root, version, today)
    snapshot.check()
    if dry_run:
        print("Dry run. No files, commits or tags changed.")
        return

    with (
        publication.staging(root) as stage,
        tempfile.TemporaryDirectory(dir=stage.parent) as tmp,
    ):
        work = Path(tmp) / "checkout"
        index = Path(tmp) / "index"
        snapshot.checkout(work, index)
        for name, text in updates.items():
            (work / name).write_text(text, encoding="utf-8")
        build(work, version)
        if publish:
            expected = snapshot.verified_tree(work, index)
        for name in RELEASE_FILES:
            publication.backup(work / name, stage / name)
        (work / "build").replace(stage / "build")
        publication.backup(work / STATE, stage / STATE)
        publication.write_state(
            stage / PREPARED,
            {"version": version, "date": today.isoformat(), "hashes": hashes(work)},
        )
        preflight(root, version, publish)
        check_edits(root, version)
        snapshot.check()
        publication.commit(root, stage, set())
        if publish:
            snapshot.publish(version, expected)
        else:
            print(f"Prepared SebMono {version} locally. Git index and tags unchanged.")
