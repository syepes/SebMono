# Release quality checks

Run these commands from the SebMono root with the [build prerequisites](README.md).
Use a full build for release verification.

```sh
uv run --locked --directory source sebmono build
uv run --locked --directory source python -m unittest discover -s tests
cargo test --locked --manifest-path source/crates/geometry/Cargo.toml
uv run --locked --directory source sebmono verify
uv run --locked --directory source sebmono compare --check
uv run --locked --directory source python -m sebmono.qa.visual
python3 source/tests/fontbakery_check.py
```

For a separate compilation path, run `uv run --locked --directory source sebmono build --compiler fontc`, then `uv run --locked --directory source sebmono audit .cache/fontc`.
Use `verify --against /absolute/path/to/earlier-checkout` for compatibility with the earlier TTF and WOFF2 release.
Use `verify --terminal` on a host with WezTerm to check file selection and actual advances across 320 rendering runs.

## What the tests cover

The builder and verifier shape both encodings of all 80 faces with HarfBuzz.
They check individual character variants, readability sets, contextual pairs, Code groups alone, combined and alongside automatic ligatures.
The [density check](../source/sebmono/qa/density.py) preserves the earlier glyph mappings, advances and sample shaping while permitting the documented new symbols.
Use the [baseline](../.agents/skills/sebmono-compare/references/baseline.md) to review reference metrics, upstream versions and SHA-256 values.
The [credits](../source/comparison/credits.txt) and [licenses](../source/comparison/licenses/) travel with the comparison.

[Visual checks](../source/sebmono/qa/visual.py) compare 60 rows from the pre-expansion Regular, Italic, Bold and Bold Italic Code builds at 10, 12 and 14 px.
The [reference image](../source/tests/visual.png) uses Pillow's basic FreeType layout for stable, unshaped raster samples.
Each row allows up to three pixels with a grayscale change of 64 or more.
Separate checks inspect punctuation at small sizes, representative accents, terminal joins, contextual collisions and the bounds of all additional glyphs across the 80 TTFs.
These samples do not establish that every Unicode sequence renders correctly in every application.
For an intentional design change, use `python -m sebmono.qa.visual --root /path/to/approved/checkout --record /tmp/new-reference.png` in the uv environment.
Compare the images at native resolution before replacing the reference.

## Browser verification

With Node.js, npm and Chrome installed, run the following in a POSIX shell.

```sh
tools=$(mktemp -d)
npm install --prefix "$tools" --no-audit --no-fund --ignore-scripts playwright-core@1.66.1
NODE_PATH="$tools/node_modules" node source/tests/browser.cjs
```

The test opens the site directory and offline file, loads all 91 faces, checks all 16 rows, verifies the initial font payload is below 5 MiB and exercises the controls and a narrow viewport.
To test over HTTP, serve `build/site/` on loopback and set `SEBMONO_SITE` to its root URL.
The vertical comparison uses a common left edge for all visible rows.
The offline file needs no font server.
Only a successfully published release can deploy the Pages artifact.

## Independent FontBakery checks

[The check script](../source/tests/fontbakery_check.py) runs the pinned universal profile separately on each Standard Regular TTF.
It prints the original results, including warnings and skips.
It fails on errors and unrecognized failures.
These existing findings are allowed by check name and diagnostic code for continuity with the original release.

| Check | Reason for retaining the exception |
| --- | --- |
| `family/win_ascent_and_descent` | Some rare or stacked outlines exceed the Windows metrics and may clip in legacy renderers. Raising these metrics changes the grid in some clients. |
| `os2_metrics_match_hhea` | The existing typographic and horizontal header descenders differ. Matching them changes the original layout. |
| `name/trailing_spaces` | Name ID 13 embeds the full OFL text with its trailing newline. |
| `no_mac_entries` | Retain the existing Macintosh name records for compatibility. |
| `nested_components` | The masters and editable exports share compound outlines. Flattening changes their structure. |
| `smart_dropout` | These fonts use the existing unhinted outline pipeline. |
| `valid_glyphnames` | Internal production names with leading dots are referenced by layout data and saved edits. |

Review changes to the affected glyphs or records even if the diagnostic code stays the same.
The [release workflow](../.github/workflows/release.yml) runs the expensive browser, visual and universal checks on release tags.
Main keeps its lockfile, syntax and packaging checks.
