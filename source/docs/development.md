# Developing SebMono

The Python and Rust engine builds 80 static faces from the local SebMono 1.0 masters.
Each of Nano, Micro, Slim, Compact and Comfortable has four weights, upright and italic shapes, and Standard and Code editions.
Every face maps 7,730 Unicode characters.
The engine also stores internal glyphs, components, accent positioning and substitution rules.

## Build and launch

Install [uv](https://docs.astral.sh/uv/) and a [stable Rust toolchain](https://rustup.rs/).
The first sync needs access to the Python and Rust registries.
Python 3.14 was used for verification.
Studio uses a prebuilt Fontra frontend.
Run all commands below from the SebMono root.

```sh
uv run --locked --directory source sebmono build
uv run --locked --directory source sebmono studio
```

Open [Studio](http://127.0.0.1:8790/studio) while the server is running.
The server accepts local requests on 127.0.0.1 and supports a custom `--port`.
The default build creates the [offline specimen](../../Compare.html) and places desktop fonts, web fonts, CSS, the license and checksums under [build](../../build/).
The single [root ignore file](../../.gitignore) excludes local build outputs, Studio drafts, locks and tool caches.
Keep saved edits, masters, the dependency lockfiles and the prebuilt editor under version control.

For a quick iteration, use a separate output directory.
Paths passed to the CLI are relative to `source/`.

```sh
uv run --locked --directory source sebmono build --family Nano --style Regular --edition Code --out .cache/one
uv run --locked --directory source sebmono build --family Micro --out .cache/micro
uv run --locked --directory source sebmono build --compiler fontc
uv run --locked --directory source sebmono export --family Slim --style Italic --edition Standard --out .cache/exchange
```

The default compiler builds quadratic outlines in memory with the Rust geometry module and fontTools.
The second compiler writes UFO 3 and a single-source designspace per static face, then runs fontc into `.cache/fontc/`.
The export command requires fresh UFO paths and preserves existing projects.
Both compilers use the same OpenType layout sources and run the cell, coverage, naming and HarfBuzz checks on TTF and WOFF2.
Only complete sets receive a specimen and checksums.
Builds stage changes under the output lock and recover interrupted publications through the shared release journal.
A scoped build also refreshes affected faces already present in its native manifest.
Use `--clean` to recompile the selected faces or `--jobs 2` to reduce concurrency.

## Inspect before editing

```sh
uv run --locked --directory source sebmono inspect SebMonoMicroCode-Regular colon --text '&&'
uv run --locked --directory source sebmono compare --check
```

The first command reports the source branch, glyph metrics and shaping with features on and off.
The comparison checks the ten Regular faces and the six references against the [measured baseline](../../.agents/skills/sebmono-compare/references/baseline.md).
Use a separate output directory for experiments so the release remains available for comparison.

## Draw and save

1. Select the family, style and edition, then choose **Open face**.
2. Enter a character such as `0` or a production name such as `ampersand.join-r`, then choose **Show**.
3. Move existing quadratic points in Fontra or adjust the width, height, slant and position sliders.
   Fontra saves its working UFO under `studio-work/`.
   Keep the Studio glyph field on the glyph being edited.
4. Choose one face, the matching Standard and Code pair, the entire family, or all families.
   Choose **Preview draft** after the editor finishes saving.
   The five outlines show the selected style across widths.
   The text strip displays the last compiled fonts at the chosen pixel size.
5. Check the target count and conflicts before **Save to design**.
   A change to a component also affects glyphs that reference it.
   The save writes one entry in `design/edits.json` and opens a new working revision.
   Save one glyph at a time.
   Earlier draft UFOs remain local.
6. Rebuild and reload Studio to see the new text samples.
   **Undo last saved change** removes the most recent saved entry across its entire scope.

The editor protects advances and component identities.
It rescales horizontal displacements to the target cell and estimates motion from nearby source points when corresponding contours have different sampling.
It rejects changes to the originating topology, incompatible component structures, missing targets and stale edits.
A successful preview still needs visual inspection, especially around close strokes, accents and different weights.
The outline editor currently transfers quadratic coordinates and component positions.
Change contour topology, anchors, features and metadata in the design source.

## Develop the design

| File | Role |
| --- | --- |
| [parameters.json](../design/parameters.json) | Shared transforms, family overrides and glyph overrides |
| [model.py](../sebmono/engine/model.py) and [Rust geometry](../crates/geometry/src/lib.rs) | Weight selection, compatible interpolation, deformation and saved adjustments |
| [masters](../design/masters/) | Gzipped JSON for five widths and two slopes, with base coordinates and weight deltas |
| [inventory](../design/inventory/) and [Unicode map](../design/unicode.json) | Production order, source checksums, slope and character coverage |
| [layout](../design/layout/) and [code.fea](../design/code.fea) | Gzipped TTX for each face and the editable contextual ampersand rule |
| [edits.py](../sebmono/engine/edits.py) | Scope, adaptation, revision checks and atomic persistence |
| [naming.toml](../design/naming.toml) and [metadata.py](../sebmono/engine/metadata.py) | Font credits, grouped family names, style links and metrics |

The local masters contain all source coordinates required for a clean build.
Every outline and component can be parameterized, including internal forms.
They preserve sampled quadratic geometry and separate branches for different topologies.
Only matching adjacent weight branches support intermediate interpolation.
The shipped weights use their original master coordinates.
Independent static layout tables still need review after substantial changes to marks or letter proportions.

In `parameters.json`, shared values apply first, then family and glyph overrides.
For example, set `"glyphs": {"zero": {"scaleX": 0.98}}` to narrow the zero while retaining its advance.
The Nano and Micro `dotGain` adjustments enlarge the period and upper colon dot around their centers.
Keep a before sample when changing these values.
Saved point adjustments carry a digest of their base geometry so a conflicting parameter change stops the build.

To inspect a master, decompress a copy with `gzip -dc source/design/masters/NanoUpright.json.gz`.
Each glyph has one or more branches containing an advance flag, topology, coordinates and deltas keyed by weight.
Lowercase `q` marks an on-curve point and `o` marks a quadratic control point.
Uppercase ends the current contour.
A list of component names uses six transform values per component.
Use deterministic gzip with zero timestamps when repacking edited JSON or XML.
Restart Studio after changing master files outside the editor.

## Verify the build

```sh
uv run --locked --directory source python -m unittest discover -s tests
cargo test --locked --manifest-path source/crates/geometry/Cargo.toml
uv run --locked --directory source sebmono verify
```

On macOS, use the following checks with Swift and WezTerm installed.

```sh
swift source/tests/integration/check_coretext.swift build/TTF
uv run --locked --directory source sebmono verify --terminal
```

Core Text reads each release file directly without installing it.
The WezTerm check uses a temporary configuration, selects each PostScript name and verifies the resolved file and cell widths at 11, 12, 13 and 14 points.
It disables WezTerm's custom block rendering for the test so the box characters come from the font.

For an independent compiler comparison, build the full fontc matrix and compare it with the default build.

```sh
uv run --locked --directory source sebmono build --compiler fontc
uv run --locked --directory source sebmono audit .cache/fontc
uv run --locked --directory source sebmono proof .cache/fontc --code
```

The audit checks glyph order, coverage, advances and outlines across both builds.
Use `--face SebMonoNanoCode-Regular` on the audit for a single face.
The small-size proof at `source/.cache/proof.png` samples 13 through 17 pixels.
To compare a design experiment with the release, use `uv run --locked --directory source sebmono proof .. --out .cache/experiment` after a full build in that directory.
Review style selection, ligatures, combining marks, box drawing and cursor alignment in the target application.

## Dependencies and provenance

The [Python lock](../uv.lock) and [Rust lock](../crates/geometry/Cargo.lock) pin reproducible dependency sets.
Run `uv lock --upgrade --directory source` and `cargo update --manifest-path source/crates/geometry/Cargo.toml` when refreshing compatible versions.
Review explicit pins separately and rerun both compilers.
The [geometry project](../crates/geometry/pyproject.toml) tells uv to rebuild the extension when Rust sources, Cargo files or build settings change.
Run the normal locked build after editing Rust.
To force a reinstall for troubleshooting, use `uv sync --locked --directory source --reinstall-package sebmono-geometry`.

The bundled [Fontra revision](https://github.com/fontra/fontra/tree/c17f2a18473521dc6a20e59eba54595fdc06c537) includes its unmodified source archive, built wheel and [GPLv3 license](../vendor/fontra/FONTRA-LICENSE.txt) in [vendor](../vendor/fontra/).
To rebuild the interface, unpack that archive and run `SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0+c17f2a1 uv build --wheel` from its extracted root with Node.js and npm available.
Keep the source and wheel together when updating it.
The font retains the [SIL Open Font License and attribution](../design/OFL.txt).
