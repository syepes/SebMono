---
name: sebmono-inspect
description: Trace a SebMono character, component, name, metric or shaping result to its Python and Rust design sources. Use for read-only inspection and diagnosing differences between the model, compiled files and application rendering.
---

# Inspect SebMono

Identify the width, edition, style, text and rendering application.
For display bugs, first reproduce the user's sample with the same zoom, DPI and feature settings.
Keep observations about the source, compiled font and selected application face separate.

Run `uv run --locked --directory source sebmono doctor --family Micro --edition Code --terminal wezterm --json` to separate installed identities, offline shaping and measured fallback.
Search by Unicode value in Studio or the Characters panel and trace optional forms using the [feature guide](../../../docs/features.md).

## Trace a glyph

Run the [read-only probe](../../../source/sebmono/qa/inspect.py) from the SebMono root.
Use the exact PostScript name followed by a character or production glyph name.

```sh
uv run --locked --directory source sebmono inspect SebMonoMicroCode-Regular colon --text '&&'
uv run --locked --directory source sebmono inspect SebMonoNano-Italic 0
```

The probe reports master frame, weight branches, components, effective parameters and saved edit count.
If the TTF exists, it also reads its family, style, version, advance and left side bearing.
Use `--root .cache/review` for another build.
The optional `--text` requires a TTF and returns HarfBuzz triples of glyph ID, cluster and horizontal advance with features off and on.

## Source map

| Question | Inspect |
| --- | --- |
| Which desktop style was selected? | Check name IDs 16, 17 and 6 against the family, style and PostScript name from [metadata.py](../../../source/sebmono/engine/metadata.py). |
| Why does a glyph have this shape? | Follow [model.py](../../../source/sebmono/engine/model.py) through the frame's [master branches](../../../source/design/masters/), shared parameters, family and glyph overrides, Rust transforms and saved edits. |
| Is the glyph a component? | Trace its component names and six-value transforms, then inspect each base glyph with the probe. |
| Is the character mapped? | Compare [unicode.json](../../../source/design/unicode.json) and the face's [inventory](../../../source/design/inventory/) with the compiled cmap. Internal forms can be unencoded. |
| Why do operators join? | Check the edition's [layout tables](../../../source/design/layout/), [code.fea](../../../source/design/code.fea) and the feature state in the client. |
| Why does spacing differ? | Check the width and leading in `metadata.SIZES`, hmtx advances, combining marks, font fallback and cell rounding. |

Standard should keep operators literal.
Code can substitute glyphs while preserving one cell and one cluster per input character for the tested operators.
For terminal checks, run `uv run --locked --directory source sebmono verify --terminal` with WezTerm available.
Compare families visually in [Compare.html](../../../Compare.html).
