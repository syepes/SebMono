"""Build SebMono incrementally, or bypass the cache with --clean."""

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import assemble
import engine_cache as cache
import finish
import publication

SOURCE = finish.SOURCE
LICENSE = SOURCE / "engine/LICENSE.md"
PREVIEW = ("Compare.html", "build/SHA256SUMS.txt", "build/WOFF2/seb-mono.css")


def paths(key: str) -> list[str]:
    return [
        (Path("build") / path).as_posix()
        for form in ("TTF", "WOFF2")
        for path in assemble.family_files(key, form)
    ]


def current(root: Path, names, hashes: dict) -> bool:
    return all(
        (root / name).is_file() and cache.checksum(root / name) == hashes.get(name)
        for name in names
    )


def select(
    root: Path,
    previous: dict,
    shared: str,
    plans: dict,
    family: str | None,
    clean: bool,
):
    """Expand a narrow request if it would otherwise publish stale siblings."""
    old = previous.get("plans", {})
    expected = {name for key in plans for name in paths(key)}
    for form in ("TTF", "WOFF2"):
        folder = root / "build" / form
        for path in folder.rglob(f"*.{form.lower()}"):
            name = path.relative_to(root).as_posix()
            if name not in expected and name not in previous.get("outputs", {}):
                raise ValueError(f"Untracked font in the release: {path}")
    present = {
        key
        for key in plans
        if key in old or any((root / p).is_file() for p in paths(key))
    }
    # An empty --out is a single-family experiment. Unknown existing builds
    # and shared changes require a full rebuild before replacing a release.
    if present and previous.get("shared") != shared:
        return list(plans)
    scope = set(plans)
    requested = {
        key
        for key in plans
        if not family or finish.family_name(key).replace(" ", "") == family
    }
    if not requested:
        raise ValueError(f"Unknown family: {family}")
    if family and not previous.get("complete") and not (old.keys() - plans.keys()):
        scope = present | requested
    return [
        key
        for key in plans
        if key in scope
        and (
            (clean and key in requested)
            or plans[key] != old.get(key)
            or not current(root, paths(key), previous.get("outputs", {}))
        )
    ]


def preview_key() -> str:
    return cache.digest(
        [
            cache.tree(assemble.SPECIMEN),
            cache.checksum(SOURCE / "assemble.py"),
            cache.checksum(LICENSE),
        ]
    )


def finish_fonts(dist: Path, stage: Path, selected: list[str], jobs: int) -> None:
    command = [
        sys.executable,
        "-B",
        SOURCE / "finish.py",
        dist,
        stage / "build",
        "--jobs",
        str(jobs),
    ]
    for key in selected:
        command.extend(["--family", key])
    with cache.timed("Finish and verify fonts"):
        subprocess.run(command, check=True)


def publish(
    root: Path,
    stage: Path,
    previous: dict,
    shared: str,
    plans: dict,
    selected: list[str],
    preview: str,
) -> None:
    built = {
        key: value
        for key, value in plans.items()
        if key in selected or key in previous.get("plans", {})
    }
    complete = built.keys() == plans.keys()
    outputs = previous.get("outputs", {}).copy()
    expected = {p for key in built for p in paths(key)}
    obsolete = set(outputs) - expected - set(PREVIEW) - {"build/OFL.txt"}
    for name in obsolete:
        outputs.pop(name)
    license_path = stage / "build/OFL.txt"
    license_path.parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(LICENSE, license_path)
    for key in selected:
        for name in paths(key):
            outputs[name] = cache.checksum(stage / name)
    outputs["build/OFL.txt"] = cache.checksum(license_path)
    if complete:
        with cache.timed("Assemble preview and manifest"):
            for path, data in assemble.artifacts(stage, existing=root).items():
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_bytes(data)
                outputs[path.relative_to(stage).as_posix()] = cache.checksum(path)
    state = stage / publication.STATE
    state.parent.mkdir(parents=True)
    cache.write_state(
        state,
        dict(
            shared=shared,
            plans=built,
            complete=complete,
            preview=preview,
            outputs=outputs,
        ),
    )
    with cache.timed("Publish verified files"):
        if (
            finish.PLAN_PATH.read_text() != finish.PLAN_TEXT
            or cache.inputs()[2] != shared
            or preview_key() != preview
        ):
            raise ValueError(
                "Source changed during the build. Rerun to use the new inputs."
            )
        publication.commit(root, stage, obsolete)


def build(root: Path, family: str | None, jobs: int, clean: bool = False) -> Path:
    finish.family_pairs()
    root = root.resolve()
    if root.is_relative_to(cache.CACHE):
        raise ValueError("Choose an output outside the generator cache")
    with (
        publication.locked(cache.CACHE) as lock_fds,
        publication.staging(root) as stage,
    ):
        previous = cache.read_state(root / publication.STATE)
        files, dependencies, shared = cache.inputs()
        plans = {key: cache.digest(plan) for key, plan in finish.PLANS.items()}
        preview = preview_key()
        selected = select(root, previous, shared, plans, family, clean)
        if selected:
            print("Building: " + ", ".join(selected), flush=True)
            dist = cache.generate(selected, jobs, clean, files, dependencies, lock_fds)
            finish_fonts(dist, stage, selected, jobs)
        else:
            names = ["build/OFL.txt"]
            if previous.get("complete"):
                names.extend(PREVIEW)
            if previous.get("preview") == preview and current(
                root, names, previous["outputs"]
            ):
                print("Verified cached output hashes. No work needed.")
                return root / "build"
            print("Reusing verified font files.")
        publish(root, stage, previous, shared, plans, selected, preview)
    return root / "build"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--family",
        choices=[key for key, plan in finish.PLANS.items() if plan["noLigation"]],
        help="build both editions of a family and any other affected faces",
    )
    parser.add_argument(
        "--jobs",
        type=int,
        default=os.environ.get("SEB_JOBS", "4"),
        help="parallel jobs (default 4)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=finish.SOURCE.parent,
        help="output root for build/ and Compare.html (default: SebMono)",
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="discard the generator cache and rebuild requested fonts",
    )
    start = time.monotonic()
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    try:
        output = build(args.out, args.family, args.jobs, args.clean)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Build failed: {error}") from error
    print(f"Verified font files: {output} ({time.monotonic() - start:.2f}s)")


if __name__ == "__main__":
    main()
