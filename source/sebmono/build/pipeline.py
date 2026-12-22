"""Compile and verify SebMono, then publish the release atomically."""

import json
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

from sebmono.build import assemble, publication
from sebmono.build.cache import checksum, fingerprints, package_key
from sebmono.build.compiler import compile_face
from sebmono.engine.model import FACES, Model, read_edits
from sebmono.engine.ufo import export
from sebmono.paths import CACHE, DESIGN, ROOT


def select(args):
    return {
        stem: face
        for stem, face in FACES.items()
        if args.family in (None, face.family)
        and args.style in (None, face.style)
        and args.edition in (None, "Code" if face.code else "Standard")
    }


def export_sources(args):
    directory = args.out.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    license_path = directory / "OFL.txt"
    license_data = (DESIGN / "OFL.txt").read_bytes()
    try:
        with license_path.open("xb") as file:
            file.write(license_data)
    except FileExistsError:
        if license_path.read_bytes() != license_data:
            raise ValueError(f"Different license already exists at {license_path}")
    for face in select(args).values():
        print(export(Model(face), directory))


def run(args):
    start = time.monotonic()
    out = (
        args.out or (ROOT if args.compiler == "direct" else CACHE / "fontc")
    ).resolve()
    if args.jobs is None:
        args.jobs = min(6 if args.compiler == "direct" else 3, os.cpu_count() or 1)
    if args.jobs < 1:
        raise ValueError("Choose a positive job count")
    selected = select(args)
    with publication.staging(out) as stage:
        params = json.loads((DESIGN / "parameters.json").read_text())
        edits = read_edits()
        keys = fingerprints(params, edits, args.compiler)
        state = publication.read_state(out / publication.STATE)
        if state and "native" not in state:
            raise ValueError("Existing output belongs to a different engine")
        valid = {}
        todo = {}
        for stem, face in FACES.items():
            previous = state.get("native", {}).get(stem)
            current = (
                previous
                and previous[0] == keys[stem]
                and previous[1:]
                == [checksum(out / face.path(fmt)) for fmt in ("TTF", "WOFF2")]
            )
            if current and not (args.clean and stem in selected):
                valid[stem] = previous
            elif stem in selected or previous:
                todo[stem] = face
        if todo:
            with ProcessPoolExecutor(max_workers=min(args.jobs, len(todo))) as pool:
                tasks = [
                    pool.submit(compile_face, face, stage, edits, params, args.compiler)
                    for face in todo.values()
                ]
                for i, job in enumerate(as_completed(tasks), 1):
                    try:
                        stem = job.result()
                    except Exception:
                        for task in tasks:
                            task.cancel()
                        raise
                    face = todo[stem]
                    valid[stem] = [
                        keys[stem],
                        *(checksum(stage / face.path(fmt)) for fmt in ("TTF", "WOFF2")),
                    ]
                    print(f"[{i}/{len(tasks)}] {stem}", flush=True)
        record = {"native": valid}
        if len(valid) == len(FACES):
            package = package_key(valid)
            old = state.get("package", {})
            if (
                old.get("key") == package
                and old.get("files")
                and all(checksum(out / path) == h for path, h in old["files"].items())
            ):
                record["package"] = old
            else:
                license_path = stage / "build/OFL.txt"
                license_path.parent.mkdir(exist_ok=True, parents=True)
                license_path.write_bytes((DESIGN / "OFL.txt").read_bytes())
                files = assemble.artifacts(stage, existing=out)
                for path, blob in files.items():
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(blob)
                record["package"] = {
                    "key": package,
                    "files": {
                        str(p.relative_to(stage)): checksum(p)
                        for p in [license_path, *files]
                    },
                }
        if record != state or todo or (stage / "build").exists():
            if keys != fingerprints(
                json.loads((DESIGN / "parameters.json").read_text()),
                read_edits(),
                args.compiler,
            ):
                raise ValueError(
                    "Source changed during build. Rerun to publish a consistent set."
                )
            (stage / publication.STATE).parent.mkdir(exist_ok=True)
            publication.write_state(stage / publication.STATE, record)
            publication.commit(out, stage, set())
    print(
        f"{len(todo)} built, {len(valid) - len(todo)} reused in {time.monotonic() - start:.2f}s at {out}"
    )
