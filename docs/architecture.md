# SebMono architecture

[Developer quick start](README.md) · [Design and visual editing](design.md) · [Development](development.md)

The [CLI](../source/sebmono/cli.py) loads a command's implementation when it runs.
The Python project lives in `source/` and uv installs it in editable mode.
[Shared paths](../source/sebmono/paths.py) resolve design data, Studio drafts, the Rust crate and the release relative to the checkout.
The CLI expects the complete source checkout, including its design data.

## Source map

Paths in the table are relative to `source/`.

| Location | Responsibility |
| --- | --- |
| [pyproject.toml](../source/pyproject.toml) and [uv.lock](../source/uv.lock) | Source version, CLI entry point and Python dependencies |
| [sebmono/engine/version.py](../source/sebmono/engine/version.py) and [sebmono/release.py](../source/sebmono/release.py) | Git tag validation, font version selection and release archives |
| [sebmono/cli.py](../source/sebmono/cli.py), [paths.py](../source/sebmono/paths.py) and [locking.py](../source/sebmono/locking.py) | Command dispatch, checkout paths and locking |
| [sebmono/engine/](../source/sebmono/engine/) and [crates/geometry/](../source/crates/geometry/) | Glyph model, transforms, scoped edits, naming and UFO export |
| [design/](../source/design/) | Masters, parameters, saved edits, coverage, OpenType layout and naming |
| [sebmono/studio/](../source/sebmono/studio/) and [web/](../source/sebmono/studio/web/) | Studio server, project handling and browser interface |
| [vendor/fontra/](../source/vendor/fontra/) | Bundled editor wheel, matching source and license |
| [sebmono/build/](../source/sebmono/build/) | Compilers, cache, release assembly and publication |
| [sebmono/install.py](../source/sebmono/install.py) | Desktop font installation, duplicate checks, updates and rollback |
| [comparison/](../source/comparison/) | Offline comparison templates and reference fonts |
| [sebmono/qa/](../source/sebmono/qa/) | Shaping, verification, inspection, comparisons and proofs |
| [tests/](../source/tests/) | Engine, Studio, build and integration tests |

## From design to outline

1. [Metadata](../source/sebmono/engine/metadata.py) defines family widths, line heights, weights and name records.
   [The model](../source/sebmono/engine/model.py) combines these with the Unicode map, glyph inventory and the masters for the selected width and slope.
2. [Geometry](../source/sebmono/engine/geometry.py) selects the matching contour or component structure and interpolates compatible weights.
   The [Rust extension](../source/crates/geometry/src/lib.rs) handles numeric operations.
3. [Optical adjustments](../source/sebmono/engine/optical.py) refine the selected text outlines, preserve the cell grid and reposition common accents on the taller lowercase letters.
   The same model feeds Studio, direct compilation and UFO export.
4. The engine applies shared, family and glyph transforms in that order.
   It verifies the base coordinates before adding saved point adjustments.
   A stale adjustment stops the operation so the author can review it against the new geometry.

## From a Studio draft to a saved edit

The [local server](../source/sebmono/studio/server.py) serves [the Studio interface](../source/sebmono/studio/web/) and the prebuilt Fontra editor.
[Project handling](../source/sebmono/studio/projects.py) opens an existing draft for the current design revision or uses the [UFO exporter](../source/sebmono/engine/ufo.py) to create one.
The `export` command and fontc use the same exporter.

For example, moving a point on Nano Regular's zero first changes the working UFO.
A preview with the pair scope asks the [edit adapter](../source/sebmono/engine/edits.py) to calculate changes for Nano Regular and Nano Regular Code.
The preview shows the selected style across all five widths and reports conflicts.
Saving checks the preview token and revision, locks the design and replaces `source/design/edits.json` atomically.
A later build reads the saved adjustments directly.
Unsaved Studio drafts stay local.

## From outlines to a release

The [pipeline](../source/sebmono/build/pipeline.py) checks cached inputs and both output hashes for each face.
It includes stale faces already present in the selected output, even during a scoped build.
Use a fresh `--out` directory for an isolated test.

The [direct compiler](../source/sebmono/build/direct.py) builds outlines in memory.
The alternate compiler passes a static designspace and UFO to fontc.
[Shared finishing code](../source/sebmono/build/compiler.py) restores layout, applies edition features and naming, and writes TTF and WOFF2.
[Shaping checks](../source/sebmono/qa/shaping.py) run on both formats before publication.

For all 80 faces, [assembly](../source/sebmono/build/assemble.py) creates CSS, the offline specimen and font checksums.
[Publication](../source/sebmono/build/publication.py) stages files under a per-output lock and records enough information to roll back an interrupted replacement.
The [release verifier](../source/sebmono/qa/verify.py) reconstructs the expected artifacts in memory without publishing them.
See [build performance and recovery](performance.md) for the cache rules.
