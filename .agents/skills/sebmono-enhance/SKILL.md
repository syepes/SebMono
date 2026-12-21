---
name: sebmono-enhance
description: Change SebMono glyph shapes, spacing, coverage or programming ligatures in the editable font source. Use for design iterations and fixes to the font itself.
---

# Enhance SebMono

Identify the affected characters, width, edition, weight and slope.
For a bug, reproduce the symptom in its original application before editing.
Save a small before sample, including neighboring letters or operators, and record the font file, settings and expected result.
Check [the baseline](../sebmono-compare/references/baseline.md) for existing behavior.

## Choose the source of the change

- **Existing variants.** Start in [the ten edition plans](../../../source/private-build-plans.toml).
  Look up the selector in `source/engine/params/variants.toml`.
  Check `variants.italic` as well as `variants.design`.
  For example, the default dotted zero, based one, serifed capital I and tailed lowercase l distinguish `0O` and `1Il`.
- **New outlines.** Edit the PatEL `.ptl` drawing in `source/engine/packages/font-glyphs/src/`.
  Start with `number/0.ptl`, `letter/latin/lower-il.ptl` or `symbol/punctuation/ampersand.ptl` for those characters.
  Follow shared geometry, attachments and variant selection before adjusting them.
  Test the narrowest bold italic as well as the target style for closed counters, collisions and clipping.
- **Density.** Change `widths.Normal.shape` or `metricOverride.leading` in the intended plans together with the corresponding entry in `source/finish.py` under `SIZES`.
  Keep matching Standard and Code grids aligned unless the request changes that design.
  For vertical changes check accents, descenders, box junctions and the metadata checks.
- **Operators.** Trace the Code plan's `ligations` through `source/engine/params/ligation-set.toml` and `source/engine/packages/font-otl/src/gsub-ligation.ptl`.
  The custom `&&` pair is appended by `add_ampersand_pair` in [finish.py](../../../source/finish.py).
  Retain the existing script and language lookups and one advancing glyph per operator character.
  Extend `OPERATORS` and the specimen together for a new promised sequence.
- **Coverage.** Check both the source drawing and `normalize_spacing`.
  Distinguish standalone symbols from zero-advance marks and internal overlay glyphs.
  Verify new mappings in both encodings and check decomposed accents beside precomposed ones.

## Prove the change

1. Build the affected family with `uv run --locked --directory source build.py --family SebMonoMicro --out /absolute/path/to/experiment`, substituting the family name without spaces and a fresh output directory.
   Compare the new files against the same original style.
   The specimen is generated only when all five families are present in the output.
2. Check the target next to similar forms, for example `0OQ 1Il|! rn m cl d vv w 5S 8B`, at 12, 14 and 16 px.
   For operators, compare features off and on, individual clusters, total advance and caret movement.
   Compare an unchanged style or edition as a control.
3. For shared or release changes, [build the full matrix](../sebmono-build/SKILL.md) and [compare the candidate](../sebmono-compare/SKILL.md).
   Open the new specimen for visual review.
   A matching advance alone cannot establish readability.
4. Report the edited source, affected faces, evidence and any untested host.
   Preserve the old comparison until a baseline update is intended.
   Generate release files from the recipe and keep the license and reference credits intact.
