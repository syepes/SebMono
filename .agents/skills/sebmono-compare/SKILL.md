---
name: sebmono-compare
description: Measure SebMono density, Unicode coverage, legibility and operator behavior against a saved baseline, other monospace fonts or a second build. Use for visual reviews, compiler parity and regression reports.
---

# Compare SebMono

Run commands from the SebMono root.
Use the [measured baseline](references/baseline.md) for all ten Regular faces and the six compiled [reference fonts](../../../source/comparison/references/).
The [assembler](../../../source/sebmono/build/assemble.py) orders families and references from narrower to wider cells.

## Choose a comparison

- To check the release, run `uv run --locked --directory source sebmono compare --check`.
  [The report](../../../source/sebmono/qa/compare.py) includes geometry, mapping counts, operator results and SHA-256 hashes.
  Review a hash change separately from a metric or shaping change.
- To inspect an isolated build, use `--root .cache/review` without `--check`.
  The argument points to the directory containing `build/`.
  The report selects upright Regular faces and accepts additional static weight-400 font files as positional arguments.
- To check compiler parity for one face, build the release, then run the following commands.

```sh
uv run --locked --directory source sebmono build --compiler fontc --family Nano --edition Code --style Regular
uv run --locked --directory source sebmono audit .cache/fontc --face SebMonoNanoCode-Regular
```

The audit checks glyph order, coverage, advances and contour geometry.
A nonzero exit indicates differences or missing inputs.
Remove the selectors and `--face` to check the entire matrix.

## Assess readability

Open [Compare.html](../../../Compare.html) or the full experiment's own specimen.
Reset, choose Regular upright at 16 px, enable references and turn off wrapping.
Use Readability, Fixed-width grid, Operators, Terminal and Logs in both themes.
Toggle Code features and compare Standard.
The references stay upright at 400 and share the feature toggle.

For a redesign, run `uv run --locked --directory source sebmono verify .cache/review --against ..` to check layout against the original release.
For two complete builds, run `uv run --locked --directory source sebmono proof .. --out .cache/review --code`.
Inspect `source/.cache/proof.png` at its original size for 12, 14, 16 and 18 pixel text.
Run `uv run --locked --directory source sebmono verify --terminal` for WezTerm file selection and actual cell advances at 11 through 14 points.
Report client, font, point size, DPI and rounding separately from the browser estimates.

Compare advances in em using each file's units per em.
The fixed-size estimate is `floor(960 × UPM / (px × advance))`.
The equal-height estimate is `floor(960 × sxHeight / (8.736 × advance))`.
Check fallback and missing characters before attributing a visual difference to the design.

## Refresh an intentional baseline

Verify the complete release with the [build skill](../sebmono-build/SKILL.md).
Generate the report without `--check`, extra fonts or alternate outputs into a temporary file.
Review differences, including the version and hashes of each reference.
Replace the saved report only for an intentional baseline change, then rerun `--check`.
