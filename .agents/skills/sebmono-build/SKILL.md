---
name: sebmono-build
description: Build SebMono from its local glyph sources, produce a single family or the complete release, and verify existing TTF, WOFF2, CSS, specimen and checksum outputs.
---

# Build and verify SebMono

Run from the SebMono root.
Use the local [build script](../../../source/build.py) with uv, Python 3.14+, Node.js and npm.
The [uv lockfile](../../../source/uv.lock) and [npm lockfile](../../../source/engine/package-lock.json) select the dependencies.
The tested versions are in [the project guide](../../../README.md#build-from-source).

## Pick the scope

- To verify existing files, skip compilation and use the read-only commands below.
- For a design iteration, choose the Standard plan key for the desired width and run `uv run --locked --directory source build.py --family SebMonoNano`.
  Expect 16 styles in both formats and a license in a fresh output directory.
  An existing release also rebuilds any affected siblings.
- For a complete release, run `uv run --locked --directory source build.py`.
  Add `--jobs 2` to reduce parallelism on memory-constrained machines.

By default the build updates `build/TTF/` and `build/WOFF2/` under the project root.
For an experiment, use `--out /absolute/path/to/experiment` to keep its `build/` and preview separate.
The engine uses unhinted targets and caches dependencies and compiled drawings under `source/.sebmono-cache/`.
Edit the recipe and original engine in `source/`.
Use `uv run --locked --directory source build.py --clean` for an independent rebuild.
Check the hashes of a clean and an incremental build with the same inputs.
An interrupted publish is recovered on the next run using the output directory's `.sebmono/` records.
Leave those records in place.
`finish.py` normalizes the results, emits both formats and shapes each output.
When the output has all five families, `assemble.py` refreshes `build/WOFF2/seb-mono.css`, `Compare.html` and `build/SHA256SUMS.txt`.

## Verify the result

Use uv from the project root for both a new build and an existing release.

```sh
uv run --locked --project source python -B .agents/skills/sebmono-build/scripts/verify.py .
```

For a complete candidate, replace `.` with the output root containing `build/` and `Compare.html`.
[The verifier](scripts/verify.py) checks the expected file set, plan metrics, names, versions, weights, slopes, fixed pitch, glyph advances, combining marks, operator clusters, matching coverage and packaging.
It compares the copyright, manufacturer, designer and description in both formats with the [shared naming fields](../../../source/engine/params/parameters.toml).
The full check expects all five families, with eight Standard and eight Code faces per family.
When publishing a release, run `uv run --locked --directory source compatibility.py` after verification to regenerate the separate ten-family TTF archive.
For a staged build, append `--root /absolute/path/to/experiment`.
Test the two desktop packages separately because they share PostScript names.
For a single family, check the 16 `PASS` results on a fresh build or the verified hashes on an unchanged repeat.

Compare an unchanged rebuild's `build/SHA256SUMS.txt` with the shipped manifest.
For intentional changes, inspect the affected families and use [the comparison workflow](../sebmono-compare/SKILL.md).
Report the candidate path and what passed.
Keep the shipped release intact unless the task includes updating it.
When updating it, promote the verified fonts, stylesheet, specimen, license and manifest together.
