# SebMono 1.0.0

[Install on macOS](#install-on-macos) · [Build from source](#build-from-source) · [Validate the build](#validation) · [Develop SebMono](#develop-sebmono)

Start with **SebMono Micro** at 13 pt in [Zellij](#zellij) or [WezTerm](#wezterm), or 16 px in [Zed](#zed-editor) or a [browser](#browsers-and-websites).
Choose **SebMono Nano** for long logs, wide tables and narrow panes.
Open [Compare.html](Compare.html) to try the five widths offline, switch between Standard and Code, or enter your own text.
The [comparison baseline](.agents/skills/sebmono-compare/references/baseline.md) measures both editions against six reference faces at fixed sizes and equal lowercase height.
The [OpenMono](https://github.com/anomalyco/openmono) samples include Regular and ExtraCondensed alongside [Intel One Mono](https://github.com/intel/intel-one-mono) Regular.

## Choose a width

Every family has 16 named styles.
Standard is the default and keeps operators literal.
Code includes switchable programming ligatures that preserve one cell per character.
Each edition has Regular, Medium, SemiBold and Bold with matching italics.

| Family | Cell in em | Line height | Columns at 16 px in 960 px |
| --- | ---: | ---: | ---: |
| [SebMono Nano](build/TTF/SebMono%20Nano) | 0.416 | 1.20 em | 144 |
| [SebMono Micro](build/TTF/SebMono%20Micro) | 0.430 | 1.20 em | 139 |
| [SebMono Slim](build/TTF/SebMono%20Slim) | 0.475 | 1.20 em | 126 |
| [SebMono Compact](build/TTF/SebMono%20Compact) | 0.495 | 1.22 em | 121 |
| [SebMono Comfortable](build/TTF/SebMono%20Comfortable) | 0.515 | 1.25 em | 116 |

Each printable character occupies one cell, including the space.
Combining marks and zero-width controls use no additional cells.
The fonts share an x-height of 0.52 em and a capital height of 0.695 em.
Applications can round cell sizes and override line heights.
Fallback fonts handle characters outside the built-in set, including emoji and most East Asian text.

## Install on macOS

1. Open [build/TTF](build/TTF) and choose a width.
2. Select all 16 files in that folder and open them in Font Book.
3. Click **Install** and restart any app that was already open.
4. Choose the family and a style such as **Regular**, **Regular Code** or **Bold Italic Code**.

Font Book groups the primary release into five families.
The Code suffix keeps Standard first when macOS matches styles of the same weight and slope.
Some applications only accept a family name and can pick the wrong edition.

### Migrate from the previous names

Replace the previous settings and restart the app.
Both releases use version 1.0.0, so check the active files in Font Book if you see duplicates.

| Previous Standard / Code family | New family | Example Code style |
| --- | --- | --- |
| SebMono Ultra Dense Max / SebMono Ultra Dense Code Max | SebMono Nano | Regular Code |
| SebMono Ultra Dense / SebMono Ultra Dense Code | SebMono Micro | Regular Code |
| SebMono Dense / SebMono Dense Code | SebMono Slim | Regular Code |
| SebMono Compact / SebMono Compact Code | SebMono Compact | Regular Code |
| SebMono Comfortable / SebMono Comfortable Code | SebMono Comfortable | Regular Code |

Keep the weight and italic setting when you move to the new width.
For example, the former Ultra Dense Code Max Bold Italic becomes **SebMono Nano** with **Bold Italic Code**.
The compatibility package and bundled CSS use `SebMono Nano Code` with weight 700 and italic for this example.

## Zellij

Zellij can render the same session in different clients.
Configure the client that draws the text on your screen, including when you attach to a remote session.
Use `zellij setup --check` to locate and validate your [active configuration](https://zellij.dev/documentation/configuration.html), usually `~/.config/zellij/config.kdl`.
Merge the relevant lines into existing blocks.

### Built-in terminal

For [Zellij 0.46 or later](https://zellij.dev/news/terminal-inbox-session-previews/), start the desktop window with `zellij terminal`.
For the following Code example install the [compatibility package](#compatibility-package).
Zellij’s [terminal settings](https://zellij.dev/documentation/terminal-options.html) cover pane content, prompts, pane titles, tabs, status text and text-based plugin interfaces.

```kdl
terminal {
    font "SebMono Micro Code"
    font_size 13
    font_weight "regular"
    cell_width 1.0
    line_height 1.0
    ligatures true
    font_features "calt" "liga" "clig"
    system_fonts true
}
```

Remove any `font_bold`, `font_italic` or `font_bold_italic` overrides pointing to another family to use SebMono's own styles.
For the default Standard edition, use `font "SebMono Micro"`, set `ligatures false` and remove the `font_features` line.
An unresolved family falls back to Zellij's built-in font.

### Inside another terminal

When you start `zellij` inside [Zed](#zed-editor) or [WezTerm](#wezterm), that host selects the font for the entire grid.
Set the host terminal font locally and open a new terminal tab.
If separators appear as boxes, keep a symbol fallback or try `zellij options --simplified-ui true`.
To keep that [simplified interface](https://zellij.dev/documentation/faq.html), add `simplified_ui true` at the top level of `config.kdl`.

### Web client

Install the family on the computer running the browser.
Use the compatibility package for this Code family name.
For an existing [Zellij web client](https://zellij.dev/documentation/web-client.html), add this separate block to `config.kdl` and restart the web server for the change to take effect.

```kdl
web_client {
    font "SebMono Micro Code"
    font_size 16
}
```

## Zed editor

Open your user `settings.json` with `Cmd+Option+,` on macOS or `Ctrl+Alt+,` on Linux and Windows.
Merge these keys into your existing [Zed settings](https://zed.dev/docs/reference/all-settings), preserving other entries in `terminal` and `markdown_preview`.
The example uses the compatibility package for Code.
The same family applies to interface text, editor buffers, the integrated terminal, both sides of the Agent panel, Markdown prose and code, and Mermaid labels.

```json
{
  "ui_font_family": "SebMono Micro Code",
  "ui_font_size": 16,
  "ui_font_features": { "calt": true, "liga": true, "clig": true },
  "buffer_font_family": "SebMono Micro Code",
  "buffer_font_size": 16,
  "buffer_font_features": { "calt": true, "liga": true, "clig": true },
  "terminal": {
    "font_family": "SebMono Micro Code",
    "font_size": 16,
    "font_features": { "calt": true, "liga": true, "clig": true }
  },
  "agent_ui_font_family": "SebMono Micro Code",
  "agent_ui_font_size": 16,
  "agent_buffer_font_family": "SebMono Micro Code",
  "agent_buffer_font_size": 16,
  "markdown_preview": {
    "font_family": "SebMono Micro Code",
    "code_font_family": "SebMono Micro Code",
    "font_size": 16
  },
  "mermaid_font_family": "SebMono Micro Code"
}
```

Check the project tree, tabs, command palette, a source file, a new terminal, an Agent response and a Markdown preview with inline code.
Zed documents the OpenType feature switches for macOS and Windows.
For Standard with the primary package, replace every `SebMono Micro Code` value with `SebMono Micro` and disable the three feature flags.
In the macOS test, the split package let Zed load just the requested edition for each family.
Icons, emoji, unavailable characters and native system dialogs can use other fonts.
See [Zed's font controls](https://zed.dev/docs/visual-customization) and [font fallbacks](https://zed.dev/docs/appearance).

### Check text and alignment

Run this in a Zellij pane or the Zed terminal and compare the two rows with the same text in an editor buffer.
Both closing bars should line up, including when the Code edition joins operators.

```sh
printf '%s\n' '|0OQ 1Il rn m []{}|' '|->  &&  !=  ===  |'
```

## WezTerm

These measurements come from a 990 × 522 device-pixel window at 144 DPI with the Code editions and default spacing, before the family names changed.

| Family | 12 pt | 13 pt | 13.5 pt | 14 pt | 15 pt |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nano Code | 99 × 18 | 90 × 16 | 90 × 15 | 82 × 15 | 82 × 14 |
| Micro Code | 99 × 18 | 90 × 16 | 82 × 15 | 82 × 15 | 76 × 14 |
| Slim Code | 90 × 18 | 82 × 16 | 76 × 15 | 76 × 15 | 70 × 14 |

WezTerm rounds cell dimensions to whole pixels, so different widths can fit the same number of columns.
At 13 pt, Micro Code gives the letters a little more width while fitting the same grid as Nano Code.
At 13.5 pt, Nano Code keeps those 90 columns with taller letters and one fewer row.

Results can vary with display scaling.

With system fonts, use `SebMono Micro` for Standard and `SebMono Micro Code` for Code.
Run `wezterm ls-fonts --text "a->b"` to check the resolved file.
If you use `font_dirs` instead, select the exact PostScript name such as `SebMonoMicroCode-Regular` and set matching rules for bold and italic.
Use these entries inside the existing configuration table, keeping your preferred fallbacks after SebMono.
Merge the [tab bar settings](https://wezterm.org/config/lua/config/window_frame.html) into `window_frame` if you have one already.
WezTerm derives [bold and italic rules](https://wezterm.org/config/lua/config/font_rules.html) from the main font unless you override them.
Set all three feature values to zero to switch ligatures off in a Code family.

```lua
font = wezterm.font_with_fallback {
  "SebMono Micro Code", "Fira Code", "JetBrains Mono", "DengXian",
},
font_size = 13,
line_height = 1.0,
harfbuzz_features = { "calt=1", "liga=1", "clig=1" },
window_frame = {
  font = wezterm.font("SebMono Micro Code"),
  font_size = 13,
},
```

## Browsers and websites

In Chrome, open `chrome://settings/fonts` and choose the family under **Fixed-width font**.
Sites can specify their own font and line height.
For a web project, include the supplied [build/WOFF2/seb-mono.css](build/WOFF2/seb-mono.css) stylesheet and retain its relative folder structure.
The stylesheet provides separate CSS names for each edition so both can use the same weight and slope.
Use `SebMono Micro` for Standard or set the three feature values to zero to disable ligatures in Code.

```css
code, pre, kbd, samp {
  font-family: "SebMono Micro Code", monospace;
  font-feature-settings: "calt" 1, "liga" 1, "clig" 1;
  line-height: 1.20;
}
```

## VS Code

Use the compatibility package for this Code example.
Set both the editor and [integrated terminal](https://code.visualstudio.com/docs/terminal/appearance) in user settings.

```json
{
  "editor.fontFamily": "'SebMono Micro Code', monospace",
  "editor.fontLigatures": true,
  "terminal.integrated.fontFamily": "'SebMono Micro Code', monospace",
  "terminal.integrated.fontLigatures.enabled": true
}
```

## Build from source

Install [uv](https://docs.astral.sh/uv/), Python and Node.js with npm.
The release build used Python 3.14 and Node.js 26 on macOS.
The first build needs internet access to download the locked Python and npm dependencies.

From the `SebMono/` directory, run the following command to build all five families in all 16 styles.

```sh
uv run --locked --directory source build.py
```

If you are already in `SebMono/source/`, run `uv run --locked build.py` instead.

The [build script](source/build.py) reuses the installed generator and compiled drawing rules automatically.
On an unchanged build it checks the saved file hashes and skips generation.
It stages changed fonts and verifies both formats before updating the release.

| Output | Contents |
| --- | --- |
| [build/TTF/](build/TTF) | 80 desktop fonts for installation |
| [build/WOFF2/](build/WOFF2) | 80 web fonts and the [CSS stylesheet](build/WOFF2/seb-mono.css) |
| [Compare.html](Compare.html) | Offline preview of all five families and six compiled reference fonts |
| [build/SHA256SUMS.txt](build/SHA256SUMS.txt) | Checksums for all 160 font files |
| [build/OFL.txt](build/OFL.txt) | Font license |

Open [Compare.html](Compare.html) to inspect the result or run the [validation commands](#validation) to check the release against the saved baseline.

### Build the compatibility package

After building the complete release, run the following command to generate the separate desktop ZIP from its verified TTF files.

```sh
uv run --locked --directory source compatibility.py
```

The command checks the input hashes and writes the archive under `compatibility/`.
It leaves the grouped fonts and web preview intact.
When migrating an older checkout without a build record, use a fresh `--out` directory if the build reports untracked fonts.
Pass the same output directory to `compatibility.py --root`.

### Build one family

Pass the family name without spaces, such as `SebMonoNano`, `SebMonoMicro`, `SebMonoSlim`, `SebMonoCompact` or `SebMonoComfortable`.
This example requests all 16 styles of **SebMono Nano** in both formats.

```sh
uv run --locked --directory source build.py --family SebMonoNano
```

The build also updates any other family affected by your edits.
For example, changing the zero variant in one plan rebuilds that edition, while editing the shared zero drawing rebuilds all five families in an existing release.
The first build over an existing set without a build record also rebuilds all five families to establish which source produced the files.
The stylesheet, checksums and offline preview refresh when all five families are present in the output directory.
To keep an experiment separate from the release, add `--out /absolute/path/to/experiment` to either build command.
That directory receives its own `build/` folder and, for a complete set, `Compare.html`.
Use `--jobs 2` to reduce the default of four parallel jobs.

### Cache and recovery

The [generator cache](source/engine_cache.py) lives in `source/.sebmono-cache/`.
It holds dependencies, compiled scripts, the engine journal and intermediate fonts.
You can remove that directory between builds to reclaim space.
The next build that needs the generator recreates it.
To bypass previous work and rebuild the entire release, run this from `SebMono/`.

```sh
uv run --locked --directory source build.py --clean
```

| What changed | What the next build does |
| --- | --- |
| An edition plan | Rebuilds the affected edition and keeps verified siblings. |
| A shared drawing, macro or toolchain | Rebuilds all potentially affected families. |
| A new calendar year with `{{currentYear}}` in the copyright | Refreshes the credits in all families while keeping the installed dependencies. |
| An npm manifest or lockfile | Reinstalls the generator dependencies before rebuilding. |
| A missing or damaged font | Regenerates that edition in both formats. |
| Comparison text or a reference font | Refreshes the comparison for a complete set without rebuilding SebMono fonts. |

Each output root has a separate `.sebmono/` directory for file hashes, the publication lock and recovery data.
Leave that directory in place if a build stops unexpectedly.
Rerun the same command to recover the previous release and resume building.
The build reports elapsed time for each stage and the sum of worker times for export and verification.
Worker times overlap when jobs run in parallel.
See the [build benchmarks](source/PERFORMANCE.md) for timings, memory use and instructions for measuring a local build.

## Validation

The desktop and web builds each contain 80 faces with 7,730 mapped code points per face.
The build checks pitch metadata, advances, combining marks, character coverage of the test strings, and individual cursor positions in shaped operator sequences.
Each operator below changes glyphs in the Code editions and retains its width.

```text
->    <-    =>    <=    >=
==    !=    ===   !==   /=
|>    <|    <=>   <->   <>
&&    ||    ++    --    ::
```

To check the complete release on disk and compare its regular faces with the saved baseline, run both commands from the SebMono directory.

```sh
uv run --locked --project source python -B .agents/skills/sebmono-build/scripts/verify.py .
uv run --locked --project source python -B .agents/skills/sebmono-compare/scripts/compare.py --check
```

The verifier checks both formats, the stylesheet, the embedded page and the font checksums.
The comparison reports metric, shaping and file differences without replacing the baseline.

To test incremental builds, cache invalidation and recovery without changing the release, run the following command.

```sh
uv run --locked --directory source python -B -m unittest discover -s tests
```

## Develop SebMono

SebMono draws each glyph from code in [source/](source/).
Five widths share the same drawing rules, with a Standard and a Code edition at each width.
The two editions share a cell size so switching programming ligatures on or off keeps columns aligned.
Make changes in `source/` and regenerate the files in `build/`.

### How the fonts are built

1. The ten [edition plans](source/private-build-plans.toml) select the base letterforms, override individual characters and set the cell width, line height and ligatures.
   Each plan combines four weights with upright and italic shapes to produce eight styles.
2. The [build script](source/build.py) runs `npm ci` for the [local engine](source/engine) packages when the cache needs a fresh install.
   The Node.js generator evaluates the PatEL drawing rules for each style, builds the OpenType layout tables and writes unhinted TrueType fonts.
3. [finish.py](source/finish.py) groups both editions under one typographic family and uses fontTools to adjust spacing, add the contextual `&&` pair to Code editions and export TTF and WOFF2.
   It uses HarfBuzz to check that operators preserve one cell per character and combining accents add no width.
4. For a complete set, [assemble.py](source/assemble.py) generates the stylesheet, embeds the web fonts in the offline preview and records the font checksums.

### Where to make changes

| What to change | Editable source |
| --- | --- |
| Credits and description | Set the shared `naming` fields in [parameters.toml](source/engine/params/parameters.toml) for all five families. |
| Letterforms in one family | Choose an existing [variant](source/engine/params/variants.toml) in the plan's `variants.design` section and check `variants.italic` for overrides. |
| Curves, counters and marks | [PatEL glyph sources](source/engine/packages/font-glyphs/src), including [zero](source/engine/packages/font-glyphs/src/number/0.ptl) and [lowercase i and l](source/engine/packages/font-glyphs/src/letter/latin/lower-il.ptl) |
| Cell width and line height | Update `widths.Normal.shape` and `metricOverride.leading` in both editions and the matching `SIZES` entry in [finish.py](source/finish.py). |
| Programming ligatures | Start with the Code plan's `ligations` section, then check the [ligature sets](source/engine/params/ligation-set.toml), [shaping rules](source/engine/packages/font-otl/src) and `OPERATORS` tests in `finish.py`. |
| Comparison text and controls | [HTML template](source/specimen/template.html), [measured grid](source/specimen/grid.html) and [assembler](source/assemble.py) |

### Try a slashed zero in one family

In [private-build-plans.toml](source/private-build-plans.toml), find `[buildPlans.SebMonoNanoCode.variants.design]`.
Change only `zero = "dotted"` to `zero = "slashed"` in that section.
Leave the other settings in place so the zero is the only design change.

From `SebMono/`, build the edited family in a temporary directory and print its measurements.

```sh
trial=$(mktemp -d)
uv run --locked --directory source build.py --family SebMonoNano --out "$trial"
uv run --locked --project source python -B .agents/skills/sebmono-compare/scripts/compare.py --root "$trial"
echo "$trial/build/TTF/SebMono Nano"
```

Preview the `SebMonoNanoCode-Regular.ttf` and `SebMonoNanoCode-BoldItalic.ttf` files in the printed folder alongside the [current release](build/TTF/SebMono%20Nano).
Compare `0OQ 00 OO 10:00` at 12, 14 and 16 px.
Look for a clear distinction between zero and capital O, especially where the slash meets the heavier italic strokes.
In the report, confirm that the cell width is still 416 units (0.416 em).
The trial keeps the existing release files intact, but the edit remains in the source until you restore `zero = "dotted"`.

### Prepare the next release

1. Apply the design to the intended families and check both editions at the narrowest width if you changed a shared drawing.
2. For a version change, update `version` in [pyproject.toml](source/pyproject.toml) and every plan's `namingOverride.version`, then run `uv lock --directory source`.
3. [Build all families](#build-from-source), refresh the [compatibility package](#build-the-compatibility-package), open [Compare.html](Compare.html) and run the [validation commands](#validation).
   Review the differences before [refreshing the baseline](.agents/skills/sebmono-compare/SKILL.md#measure).
   A version or outline change can alter file hashes even when spacing stays the same.

The build uses [uv.lock](source/uv.lock) and [package-lock.json](source/engine/package-lock.json).
To update Python dependencies, run [`uv lock --upgrade`](https://docs.astral.sh/uv/concepts/projects/sync/) in `source/`, then rebuild and check the comparison.

Project skills cover [inspection](.agents/skills/sebmono-inspect/SKILL.md), [building](.agents/skills/sebmono-build/SKILL.md), [design changes](.agents/skills/sebmono-enhance/SKILL.md) and [comparison](.agents/skills/sebmono-compare/SKILL.md).

## License

SebMono uses the SIL Open Font License 1.1.
See [build/OFL.txt](build/OFL.txt) for the copyright and license terms.
