---
name: sebmono-build
description: Compile, package or verify SebMono TTF and WOFF2 files with uv and the Python and Rust engine. Use for full releases, scoped rebuilds, fontc checks and cache recovery.
---

# Build and verify SebMono

Run commands from the SebMono root with uv and stable Rust installed.
The [builder](../../../source/sebmono/build/pipeline.py) resolves relative arguments from `source/` when run with `--directory source`.
Keep the [Python lock](../../../source/uv.lock), [Rust lock](../../../source/crates/geometry/Cargo.lock) and bundled Fontra wheel available.

A complete build also stages `build/site/` for Pages.
Run the [quality checks](../../../docs/quality.md) before release.
Use `install --dry-run` with face filters to inspect changes before installing.

## Select the output

- To verify existing files, go directly to the checks below.
- For a complete release, run `uv run --locked --directory source sebmono build`.
  It writes 80 TTFs and 80 WOFF2s under `build/`, plus the stylesheet, license, checksums and root `Compare.html`.
- For an isolated release, append `--out .cache/review`.
  A preview with a shared output directory also rebuilds previously published faces affected by source changes.
- For a single face, select width, slope and edition explicitly.
  For example, the following commands build and verify Nano Regular Code.

```sh
uv run --locked --directory source sebmono build --out .cache/one --family Nano --style Regular --edition Code
uv run --locked --directory source sebmono verify .cache/one --face SebMonoNanoCode-Regular
```

The five family arguments are Nano, Micro, Slim, Compact and Comfortable.
Use style names such as `Italic` or `SemiBoldItalic` and editions `Standard` or `Code`.
Omit the style and edition to build 16 faces for one family.
Only a complete set produces the comparison pages and manifest.

## Check the full release

```sh
uv run --locked --directory source sebmono verify
uv run --locked --directory source python -m unittest discover -s tests
cargo test --locked --manifest-path source/crates/geometry/Cargo.toml
```

For a separate release, pass its output root to [`sebmono verify`](../../../source/sebmono/qa/verify.py).
Verify copyright and license against [OFL.txt](../../../source/design/OFL.txt) and the designer and manufacturer against [naming.toml](../../../source/design/naming.toml).
Check weights and line heights against [metadata.py](../../../source/sebmono/engine/metadata.py) and the complete Unicode map against [unicode.json](../../../source/design/unicode.json).
The verifier checks both encodings and HarfBuzz cluster alignment.
Full verification also checks CSS, both comparison pages and all font checksums.

## Diagnose a discrepancy

Rust edits trigger a rebuild through uv automatically.
To force a fresh extension build, run `uv sync --locked --directory source --reinstall-package sebmono-geometry`.
Use `--clean` to rebuild selected faces even if their input hashes match.
See [cache recovery](../../../docs/performance.md#invalidation-and-recovery) before touching a publication journal.
For an independent check, run `uv run --locked --directory source sebmono build --compiler fontc`, then `uv run --locked --directory source sebmono audit .cache/fontc`.
Report the output directory, compiler, rebuilt and reused counts, and which checks passed.
