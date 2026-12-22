# SebMono developer quick start

To [install all desktop styles](../README.md#install) or choose a width, see the [font overview](../README.md).
For application settings, see [configuration and troubleshooting](configuration.md).

Install [uv](https://docs.astral.sh/uv/) and [stable Rust](https://rustup.rs/).
Run the examples from the **SebMono repository root**, the directory containing `Compare.html` and `source/`.
The project uses Python 3.11 or later.
On the first run, uv sets up the locked Python environment and builds the local Rust geometry extension.
Allow network access to the package registries.
The bundled Fontra editor is ready to use without Node.js.

## Build from source

Build the complete release, verify it and compare it with the saved measurements.

```sh
uv run --locked --directory source sebmono build
uv run --locked --directory source sebmono verify
uv run --locked --directory source sebmono compare --check
```

The build produces 80 faces across five widths, four weights, two slopes and two editions.
A repeat build reuses unchanged faces.

| Output | What to check |
| --- | --- |
| `build/TTF/` | 80 desktop fonts in five family folders |
| `build/WOFF2/` | 80 web fonts and `seb-mono.css` |
| [Compare.html](../Compare.html) | Offline preview with all styles and eleven reference fonts |
| `build/site/` | Pages comparison with versioned font URLs |
| `build/SHA256SUMS.txt` | Checksums for all 160 fonts |
| `build/OFL.txt` | License and attribution |

`verify` checks both formats, names, spacing, coverage, shaping and the packaged files.
`compare --check` compares the ten Regular faces and eleven reference fonts against the [saved baseline](../.agents/skills/sebmono-compare/references/baseline.md).
If you changed the design, [review any differences](development.md#review-a-comparison) before updating the baseline.

See [features and app settings](features.md) and [release quality checks](quality.md) for the visual, browser and terminal tests.

## Develop one face

Use a fresh output directory to try a change without replacing the release.
With `--directory source`, relative command arguments resolve inside `source/`.
The commands below build **SebMono Nano / Regular Code**, verify both formats and inspect the zero alongside a shaping sample.

```sh
uv run --locked --directory source sebmono build --family Nano --style Regular --edition Code --out .cache/one
uv run --locked --directory source sebmono verify .cache/one --face SebMonoNanoCode-Regular
uv run --locked --directory source sebmono inspect SebMonoNanoCode-Regular zero --root .cache/one --text '0O &&'
```

Find the fonts under `source/.cache/one/build/`.
Use the directory **containing** `build/` for verification and inspection.
A single face needs `--face` for verification and does not produce a comparison page.

In the inspection output, check that `zero` has the same `advance` as `cell` (416 units).
Compare the `off` and `on` shaping results.
Each entry lists the glyph ID, character cluster and advance.
The two ampersands should change glyph IDs while keeping their positions and advances.
[Edit the glyph in Design Studio](design.md#draw-and-save), save it to the design and repeat these commands.
Run the complete build again when you want to update the release and Studio text samples.

## Guides

| Goal | Guide |
| --- | --- |
| Install or update desktop fonts on macOS and Linux | [Installation options](development.md#install-desktop-fonts) |
| Refine a letterform, spacing or operator | [Design and visual editing](design.md) |
| Use the CLI, export sources, run tests or check a release | [Development](development.md) |
| Publish desktop and web fonts on GitHub | [Release workflow](development.md#publish-a-github-release) |
| Follow an edit from source through Python and Rust to published fonts | [Architecture and source map](architecture.md) |
| Measure build times, understand cache reuse or recover a build | [Performance and recovery](performance.md) |
| Distribute fonts, engine code or Design Studio | [Licenses by component](../source/LICENSE.md) |

The project also includes skills for [inspection](../.agents/skills/sebmono-inspect/SKILL.md), [building](../.agents/skills/sebmono-build/SKILL.md), [design changes](../.agents/skills/sebmono-enhance/SKILL.md) and [comparison](../.agents/skills/sebmono-compare/SKILL.md).
