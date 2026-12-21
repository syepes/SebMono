---
name: sebmono-compare
description: Compare SebMono with a candidate build or other monospace fonts using measured density, equal x-height, glyph coverage, shaping and the offline specimen. Use for readability reviews, regression checks and baseline refreshes.
---

# Compare SebMono

Read the [measured reference](references/baseline.md) for the starting values and exact input hashes.
The comparison uses both Regular and Regular Code across five families in `build/TTF/` and six compiled samples from `source/specimen/references/`.
The `REFERENCES` list in `source/assemble.py` supplies both the report and the offline page.
Keep each reference's exact width and version attached to the result.

## Measure

Run from the SebMono root with [the locked dependencies](../../../source/uv.lock).

```sh
compare=.agents/skills/sebmono-compare/scripts/compare.py
uv run --locked --project source python -B "$compare" --check
uv run --locked --project source python -B "$compare" --root /absolute/path/to/experiment
uv run --locked --project source python -B "$compare" /path/to/AnotherMono-Regular.ttf
```

[The script](scripts/compare.py) prints Markdown by default.
`--check` compares the generated report with the saved baseline, prints a diff and returns 1 for changes.
Pass the parent of `build/` to `--root` with `--check` for a complete candidate.
A single-family report contains both editions of that width and the references.
Use static upright 400 instances for extra fonts and label any missing metrics.
To refresh intentionally, generate into a temporary file, review the differences and move it to `references/baseline.md` only after validating the full release.

## Interpret and inspect

- Compare advances in em, using each file's own units per em.
  The bundled Victor Mono uses 1,100 units per em.
  At fixed size the column estimate is `floor(960 × UPM / (px × advance))`.
  At matched lowercase height use `floor(960 × sxHeight / (8.32 × advance))`.
- Compare density, x-height, vertical space, character distinction and missing glyphs separately.
  A changed file hash can reflect a naming change, so inspect metric and glyph differences before calling a regression.
- Open the [offline specimen](../../../Compare.html) or the full candidate's own `Compare.html`.
  Reset, choose Regular upright at 16 px, enable references and turn off wrapping.
  Compare Readability, Fixed-width grid, Operators, Terminal and Logs in both themes.
  Toggle Code ligatures, then Standard.
  The references stay upright at 400 and share the feature toggle.
- Distinguish the page's visible pane measurements from the 960 px estimates.
  For a terminal result, also record client, point size, DPI, available pixels, cell rounding, rows and columns.
  Recheck the target app before making claims about fallback, caret positions or legibility.
