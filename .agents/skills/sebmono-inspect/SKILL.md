---
name: sebmono-inspect
description: Explain or diagnose SebMono's design, glyph sources, coverage, metrics, and shaping. Use for questions about what a font contains, why it renders a certain way, or where a change belongs.
---

# Inspect SebMono

Work from the directory containing `source/`, `build/TTF/` and `Compare.html`.
Use the actual face and version the user names.
Separate the intended recipe, the built file and what the app renders.

## Trace the source

| Question | Where to look |
| --- | --- |
| Which face? | `source/private-build-plans.toml` maps a plan such as `SebMonoMicroCode` to the Code edition of the menu family `SebMono Micro`. |
| Which letterform? | Read `variants.design` and the matching slope overrides after the inherited `ss15` defaults. Resolve selectors in `source/engine/params/variants.toml` and drawing code in `source/engine/packages/font-glyphs/src/`. |
| Which spacing? | `widths.Normal.shape` sets the cell. `metricOverride.leading` sets the built-in line height. `source/finish.py` checks both against `SIZES`. |
| Which substitutions? | Standard uses `fixed` and `noLigation`. Code uses `fontconfig-mono` with `default-calt` and explicit overrides. Trace them through `params/ligation-set.toml` and `packages/font-otl/src/gsub-ligation.ptl` inside the engine. |
| What changes after generation? | `normalize_spacing` removes internal overlays from Unicode mappings and creates spacing copies for U+055F and U+1CEB3. `add_ampersand_pair` adds the two optical variants for `&&` only to Code. |

Both editions of `SebMono Nano` use a 416-unit cell.
Use `noLigation` to identify each edition.
Check name IDs 16 and 17 for the grouped menu family and style, and name ID 6 for the exact PostScript name.

## Inspect a real face

Use uv with [the locked dependencies](../../../source/uv.lock).
Adapt this probe to the reported character or sequence.

```sh
uv run --locked --project source python -B - <<'PY'
from pathlib import Path
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from source.finish import shape

path = Path("build/TTF/SebMono Micro/SebMonoMicroCode-Regular.ttf")
with TTFont(path) as font:
    names, h = font["name"], font["hhea"]
    print(names.getBestFullName(), names.getDebugName(5), font["head"].unitsPerEm)
    print("line", h.ascent - h.descent + h.lineGap)
    for ch in " 0O1Il&\u0301":
        glyph = font.getBestCmap().get(ord(ch))
        print(f"U+{ord(ch):04X}", glyph, font["hmtx"][glyph] if glyph else "unmapped")
face = hb.Font(hb.Face(path.read_bytes()))
for enabled in (False, True):
    print(enabled, shape(face, "&&", enabled))
PY
```

The horizontal metrics pair is advance and left side bearing.
The shaping triples are glyph ID, cluster and horizontal advance.
If a glyph is absent, identify fallback before attributing its appearance to SebMono.
For a rendering report, reproduce it first in the named app at the same size, DPI, zoom, style and feature settings.
Use [the specimen](../../../Compare.html) to isolate family and feature changes.
Report measurements separately from visual observations.
