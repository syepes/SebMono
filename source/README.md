# SebMono source

Use the `sebmono` command to build, edit and check the five SebMono families.
Each family has four weights, upright and italic variants, and Standard and Code editions.
The complete release contains 80 faces, each in TTF and WOFF2.

## Start here

Install [uv](https://docs.astral.sh/uv/) and [stable Rust](https://rustup.rs/).
Run these commands from this `source/` directory.
The first run installs the locked Python project and builds the local Rust extension.
The bundled Fontra interface is ready to use without a Node.js installation.

```sh
uv run --locked sebmono --help
uv run --locked sebmono build
uv run --locked sebmono verify
uv run --locked sebmono compare --check
```

From the [repository root](../README.md#build-from-source), use `uv run --locked --directory source sebmono build`.
Both forms publish to [../build/](../build/) and [../Compare.html](../Compare.html).
Both resolve relative arguments such as `.cache/one` inside `source/`.

## Develop one face

Build a small test in its own directory, check both encodings and inspect a sample with shaping off and on.

```sh
uv run --locked sebmono build --family Nano --style Regular --edition Code --out .cache/one
uv run --locked sebmono verify .cache/one --face SebMonoNanoCode-Regular
uv run --locked sebmono inspect SebMonoNanoCode-Regular zero --root .cache/one --text '0O &&'
```

To edit visually, run `uv run --locked sebmono studio` and open [Design Studio](http://127.0.0.1:8790/studio).
Open Nano Regular Code, choose `0`, adjust the outline, select the scope and preview the result across all five widths.
Fontra stores the draft in `studio-work/`.
**Save to design** writes the change to `design/edits.json`.
Repeat the scoped build to check the result, then run a full build to update the release and Studio text samples.
See [drawing and saving](docs/development.md#draw-and-save) for conflict handling and undo.

## Commands

Use `uv run --locked sebmono COMMAND --help` for options.

| Command | Purpose |
| --- | --- |
| `build` | Compile changed faces and package the complete set (use `--clean` to force recompilation). |
| `studio` | Start the local Fontra editor and preview changes. |
| `export` | Write editable UFO and designspace files to a fresh `--out` directory. |
| `inspect` | Show a glyph's source, metrics and optional shaping results. |
| `verify` | Check a release or one `--face`, with optional WezTerm checks via `--terminal`. |
| `compare` | Measure Regular faces and references or use `--check` to test the [baseline](../.agents/skills/sebmono-compare/references/baseline.md). |
| `audit` | Compare outlines, glyph order, coverage and advances with another build. |
| `proof` | Render a small-size comparison with another build at 13 to 17 pixels. |

For a second compiler check, use the same face and separate output directories.

```sh
uv run --locked sebmono build --compiler fontc --family Nano --style Regular --edition Code --out .cache/alternate
uv run --locked sebmono audit .cache/alternate --out .cache/one --face SebMonoNanoCode-Regular
uv run --locked sebmono export --family Nano --style Regular --edition Code --out .cache/exchange
```

## Source map

| Location | Responsibility |
| --- | --- |
| [pyproject.toml](pyproject.toml) and [uv.lock](uv.lock) | Project version, CLI entry point and Python dependencies |
| [sebmono/cli.py](sebmono/cli.py), [paths.py](sebmono/paths.py) and [locking.py](sebmono/locking.py) | Command dispatch, checkout paths and locking |
| [sebmono/engine/](sebmono/engine/) and [crates/geometry/](crates/geometry/) | Glyph model, transforms, scoped edits, naming and UFO export |
| [design/](design/) | Masters, parameters, saved edits, coverage, OpenType layout and naming |
| [sebmono/studio/](sebmono/studio/) and [web/](sebmono/studio/web/) | Studio server, project handling and browser interface |
| [vendor/fontra/](vendor/fontra/) | Bundled editor wheel, matching source and license |
| [sebmono/build/](sebmono/build/) | Compilers, cache, release assembly and publication |
| [comparison/](comparison/) | Offline comparison templates and reference fonts |
| [sebmono/qa/](sebmono/qa/) | Shaping, verification, inspection, comparisons and proofs |
| [tests/](tests/) | Engine, Studio, build and integration tests |

The [root ignore rules](../.gitignore) keep release output, local previews, drafts, locks and compiled dependencies out of new commits.
Keep both lockfiles, design sources, saved edits and the bundled editor under version control.

## Test and maintain

```sh
uv run --locked python -m unittest discover -s tests
cargo test --locked --manifest-path crates/geometry/Cargo.toml
```

Read [architecture](docs/architecture.md) for the path from a draft to a release.
The [development guide](docs/development.md) covers master formats, platform checks, dependency updates and licensing.
See [performance and recovery](docs/performance.md) for cache invalidation, concurrency and interrupted builds.
