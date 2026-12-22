---
name: sebmono-enhance
description: Refine SebMono glyphs, shared parameters, component placement and Code shaping through Design Studio, Fontra or the Python and Rust sources. Use for design changes and visual editing workflows.
---

# Enhance SebMono

Identify the glyph, family, weight, slope and edition.
For a defect, reproduce it at the reported rendering size and preserve a short before sample.
Inspect the base and any dependent composites before choosing an edit scope.

Use [feature definitions](../../../source/design/features.json) and [procedural outlines](../../../source/sebmono/engine/extensions.py) for opt-in forms.
Check live text, side bearings, ink area and conflicts in Studio before saving.
Use the [quality checks](../../../docs/quality.md) to verify alignment and terminal symbols.

## Visual refinements

Run `uv run --locked --directory source sebmono studio` from the SebMono root and open [Design Studio](http://127.0.0.1:8790/studio).
The bundled editor serves local UFO drafts from `source/studio-work/`.
Select **Open face**, enter a character or production name, and choose **Show**.
Adjust existing quadratic points or component offsets in Fontra, or use the transform sliders.

Choose one face, its Standard and Code pair, the family, or all families.
These scopes target up to 1, 2, 16 or 80 faces.
After Fontra saves its draft, choose **Preview draft** and inspect the target count, conflicts and five width previews.
Live text draws current and proposed outlines using shaping from the last build.
Check the active glyph field before selecting **Save to design**.
Review the resulting `source/design/edits.json` change.
**Undo last saved change** removes the most recent saved entry across its full scope.

The [edit adapter](../../../source/sebmono/engine/edits.py) adjusts horizontal movements for the target width and estimates motion near matching points.
It rejects stale changes and incompatible geometry.
Inspect conflicts individually before narrowing the scope or changing a branch.
Keep advances fixed and check dependent marks, accents and punctuation.

## Programmatic refinements

- Use [parameters.json](../../../source/design/parameters.json) for systematic transforms.
  Shared values apply first, then family and glyph overrides.
  Nano and Micro use `dotGain` for the period and upper colon dot.
- For topology changes, follow the [master format](../../../docs/design.md#master-format) and update all affected weight branches.
  Review [layout](../../../source/design/layout/) for anchors, mark placement and substitutions.
- For a new operator, check both editions, the internal glyph inventory and [code.fea](../../../source/design/code.fea).
  Add a shaping case to [`shaping.OPERATORS`](../../../source/sebmono/qa/shaping.py) when the same cluster and cell invariants apply.
- For geometric behavior, inspect [model.py](../../../source/sebmono/engine/model.py) and [the Rust extension](../../../source/crates/geometry/src/lib.rs).
  Run the locked build after Rust changes so uv recompiles the extension.
- For Studio behavior, trace [the browser interface](../../../source/sebmono/studio/web/studio.js), [the local server](../../../source/sebmono/studio/server.py) and the isolated [save and undo test](../../../source/tests/studio/test_studio.py).

## Validate

Use [the build skill](../sebmono-build/SKILL.md) for a focused experiment.
For a full design comparison, build with `--out .cache/review` and run `uv run --locked --directory source sebmono proof .. --out .cache/review --code`.
Review 12, 14, 16 and 18 pixel samples, both themes, upright and italic shapes, and affected weights.
Check `0OQ 1Il rn m .,:; && -> é │└─` and the original sample in the target application.
Rebuild the release when requested, reload Studio, and [compare the result](../sebmono-compare/SKILL.md).
