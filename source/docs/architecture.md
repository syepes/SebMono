# SebMono architecture

The [CLI](../sebmono/cli.py) loads a command's implementation when it runs.
The Python project lives in `source/` and uv installs it in editable mode.
[Shared paths](../sebmono/paths.py) resolve design data, Studio drafts, the Rust crate and the release relative to the checkout.
The CLI expects the complete source checkout, including its design data.

## From design to outline

1. [Metadata](../sebmono/engine/metadata.py) defines family widths, line heights, weights and name records.
   [The model](../sebmono/engine/model.py) combines these with the Unicode map, glyph inventory and the masters for the selected width and slope.
2. [Geometry](../sebmono/engine/geometry.py) selects the matching contour or component structure and interpolates compatible weights.
   The [Rust extension](../crates/geometry/src/lib.rs) handles numeric operations.
3. The engine applies shared, family and glyph parameters in that order.
   It verifies the base coordinates before adding saved point adjustments.
   A stale adjustment stops the operation so the author can review it against the new geometry.

## From a Studio draft to a saved edit

The [local server](../sebmono/studio/server.py) serves [the Studio interface](../sebmono/studio/web/) and the prebuilt Fontra editor.
[Project handling](../sebmono/studio/projects.py) opens an existing draft for the current design revision or uses the [UFO exporter](../sebmono/engine/ufo.py) to create one.
The `export` command and fontc use the same exporter.

For example, moving a point on Nano Regular's zero first changes the working UFO.
A preview with the pair scope asks the [edit adapter](../sebmono/engine/edits.py) to calculate changes for Nano Regular and Nano Regular Code.
The preview shows the selected style across all five widths and reports conflicts.
Saving checks the preview token and revision, locks the design and replaces `design/edits.json` atomically.
A later build reads the saved adjustments directly.
Unsaved Studio drafts stay local.

## From outlines to a release

The [pipeline](../sebmono/build/pipeline.py) checks cached inputs and both output hashes for each face.
It includes stale faces already present in the selected output, even during a scoped build.
Use a fresh `--out` directory for an isolated test.

The [direct compiler](../sebmono/build/direct.py) builds outlines in memory.
The alternate compiler passes a static designspace and UFO to fontc.
[Shared finishing code](../sebmono/build/compiler.py) restores layout, applies edition features and naming, and writes TTF and WOFF2.
[Shaping checks](../sebmono/qa/shaping.py) run on both formats before publication.

For all 80 faces, [assembly](../sebmono/build/assemble.py) creates CSS, the offline specimen and font checksums.
[Publication](../sebmono/build/publication.py) stages files under a per-output lock and records enough information to roll back an interrupted replacement.
The [release verifier](../sebmono/qa/verify.py) reconstructs the expected artifacts in memory without publishing them.
See [build performance and recovery](performance.md) for the cache rules.
