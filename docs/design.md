# Designing SebMono

[Developer quick start](README.md) · [Build and test commands](development.md) · [Architecture](architecture.md)

## Letterforms and spacing

SebMono uses a 1,000-unit em.
Each [width](../README.md#choose-a-width-and-style) has its own cell advance, from 416 units in Nano to 515 in Comfortable.
The x-height is 546 units and the capital height is 695 units across all five widths.
A change to the outline can adjust the space on either side of a letter while keeping the advance fixed.

Check a change at reading size in [Compare.html](../Compare.html).
Start at 16 px with Regular upright, then check italics, heavier weights and both themes.

| Sample | What to look for |
| --- | --- |
| `0OQ 1Il rn m` | Distinct silhouettes and open spaces between adjacent strokes |
| `.,:; é é` | Visible dots, accent placement and equal spacing for composed and decomposed text |
| `│└─┐█` | Continuous box edges and aligned columns |
| `-> && != ===` | Literal operators in Standard and optional joins in Code with the same cursor positions |

Each face maps 7,746 Unicode characters.
The engine also stores internal glyphs, components, accent positioning and substitution rules.
Review the [shaping checks](../source/sebmono/qa/shaping.py) when editing operators or marks.

## Readability at 12 to 18 px

The [optical adjustments](../source/sebmono/engine/optical.py) reshape SebMono’s own outlines before the normal transforms and Studio edits.
Victor Mono Regular serves as a visual reference for lighter text, taller lowercase letters and more open curves.
The original cell width and line spacing stay fixed for every family.

| Family | Original Regular `o` stroke | Revised stroke | Cell width |
| --- | ---: | ---: | ---: |
| Nano | 74 | 68 | 416 |
| Micro | 75 | 68 | 430 |
| Slim | 77 | 67 | 475 |
| Compact | 77 | 65 | 495 |
| Comfortable | 78 | 64 | 515 |

Measure the left stroke halfway up the upright `o` in font units.
The [readability proof](readability.png) stacks the reference above the candidate at a shared left edge.
View the image at its native resolution to judge the smallest sizes.

- Set `strokeReduction` in [parameters.json](../source/design/parameters.json) for one family at a time.
  The value specifies the nominal reduction of a straight Regular stem in font units.
  The adjustment tapers to 70% at Bold and is smaller for punctuation.
- The stroke adjustment follows the contour direction and moves nearby points together to protect short segments.
  The engine opens the ends of `a`, `c`, `e` and `s` and adds a short flag to `l` along the stem’s slope.
- The lowercase body rises from 520 to 546 units, tapering back to the original ascender height.
  Check the space above `é`, `å` and `i` whenever you adjust the [letter heights](../source/sebmono/engine/metadata.py).
  The UFO exporter and both font compilers use the same height values.
- The correction applies to the Latin letters, figures and punctuation listed in `optical.py`.
  Composites inherit the adjusted base outlines.
  Test any new text outlines in both slopes and both editions before adding them to the list.

Use the [layout comparison](development.md#compare-layout-with-an-earlier-build) before refreshing the baseline.

## Draw and save

[Build the release](README.md#build-from-source) for the text samples, then start Design Studio from the repository root.

```sh
uv run --locked --directory source sebmono studio
```

Open [Design Studio](http://127.0.0.1:8790/studio) while the local server is running.
For a first edit, try **Nano**, **Regular**, **Code** and the character `0`.

1. Select the family, style and edition, then choose **Open face**.
2. Search by character, Unicode name, value such as `U+0061` or glyph name such as `alt.cv04`, then choose **Show**.
3. Move existing quadratic points in Fontra or adjust the width, height, slant, position and stroke sliders.
   Stroke works on simple contours and accepts changes from -16 to +16 units.
   Fontra saves its working UFO under `source/studio-work/`.
   Keep the Studio glyph field on the glyph being edited.
4. Choose one face, the matching Standard and Code pair, the entire family or all families (1, 2, 16 or 80 faces).
   Choose **Preview draft** after the editor finishes saving.
   The five outlines show the selected style across widths.
   The vertical previews report left and right bearings in font units and ink area as a percentage of one cell by one em.
   Live text uses the last build for shaping and the current design for outlines.
   Choose a feature to inspect alternate glyphs or operator groups on a Code face.
   When testing `cv04`, edit `alt.cv04` to see changes to the substituted letter.
   **Save experiment** keeps the slider values, scope, glyph, sample and feature in local browser storage for this face and revision.
   Fontra point edits remain in the working UFO.
5. Check the target count and conflicts before **Save to design**.
   A change to a component also affects glyphs that reference it.
   The first save creates `source/design/edits.json`.
   Each save records one edit and opens a new working revision.
   Save one glyph at a time.
   Earlier draft UFOs remain local.
6. [Verify the edited face](README.md#develop-one-face), then rebuild the full release and reload Studio to see the new text samples.
   **Undo last saved change** removes the most recent saved entry across its entire scope.

The editor protects advances and component identities.
It rescales horizontal displacements to the target cell and estimates motion from nearby source points when corresponding contours have different sampling.
It rejects changes to the originating topology, incompatible component structures, missing targets and stale edits.
A successful preview still needs visual inspection, especially around close strokes, accents and different weights.
The outline editor currently transfers quadratic coordinates and component positions.
Change contour topology, anchors, features and metadata in the design source.

If a preview reports conflicts, check the affected masters and component structures before changing scope.
After external design changes, reopen the face and preview again before saving.

## Design sources

| File | Role |
| --- | --- |
| [features.json](../source/design/features.json) | Character variants, presets and operator groups |
| [operators.json](../source/design/operators.json) | Per-cell replacements for selected Code tokens |
| [extensions.py](../source/sebmono/engine/extensions.py) | Procedural one-cell arrows, symbols and alternate outlines |
| [parameters.json](../source/design/parameters.json) | Shared transforms, family overrides and glyph overrides |
| [model.py](../source/sebmono/engine/model.py) and [Rust geometry](../source/crates/geometry/src/lib.rs) | Weight selection, compatible interpolation, deformation and saved adjustments |
| [masters](../source/design/masters/) | Gzipped JSON for five widths and two slopes, with base coordinates and weight deltas |
| [inventory](../source/design/inventory/) and [Unicode map](../source/design/unicode.json) | Production order, source checksums, slope and character coverage |
| [layout](../source/design/layout/) and [code.fea](../source/design/code.fea) | Gzipped TTX for each face and the editable contextual ampersand rule |
| [edits.py](../source/sebmono/engine/edits.py) | Scope, adaptation, revision checks and atomic persistence |
| [OFL.txt](../source/design/OFL.txt) | Copyright notices and complete license for the fonts and editable exports |
| [naming.toml](../source/design/naming.toml) and [metadata.py](../source/sebmono/engine/metadata.py) | Designer, manufacturer, description, grouped family names, style links and metrics |

The local masters contain all source coordinates required for a clean build.
Every outline and component can be parameterized, including internal forms.
They preserve sampled quadratic geometry and separate branches for different topologies.
Only matching adjacent weight branches support intermediate interpolation.
The shipped weights use their original master coordinates.
Independent static layout tables still need review after substantial changes to marks or letter proportions.

In `parameters.json`, shared values apply first, then family and glyph overrides.
For example, set `"glyphs": {"zero": {"scaleX": 0.98}}` to narrow the zero while retaining its advance.
The Nano and Micro `dotGain` adjustments enlarge the period and upper colon dot around their centers.
Save a sample before changing these values so you can compare the results.
Saved point adjustments carry a digest of their base geometry so a conflicting parameter change stops the build.

## Master format

To inspect a master without changing the source, run `gzip -dc source/design/masters/NanoUpright.json.gz | less`.
Each glyph has one or more branches containing an advance flag, topology, coordinates and deltas keyed by weight.
Lowercase `q` marks an on-curve point and `o` marks a quadratic control point.
Uppercase ends the current contour.
A list of component names uses six transform values per component.
Use deterministic gzip with zero timestamps when repacking edited JSON or XML.
Restart Studio after changing master files outside the editor.
