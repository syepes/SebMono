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

In an app with a style picker, choose **SebMono Micro** and **Regular Code** to enable the Code edition.
Family-only settings can select Standard even when ligatures are enabled.
OpenType switches affect the selected face and cannot select a different style.
If you see duplicate entries, check which files are active in Font Book.

## Zellij

Zellij can render the same session in different clients.
Configure the client that draws the text on your screen, including when you attach to a remote session.
Use `zellij setup --check` to locate and validate your [active configuration](https://zellij.dev/documentation/configuration.html), usually `~/.config/zellij/config.kdl`.
Merge the relevant lines into existing blocks.

### Built-in terminal

For [Zellij 0.46 or later](https://zellij.dev/news/terminal-inbox-session-previews/), start the desktop window with `zellij terminal`.
Zellij’s [terminal settings](https://zellij.dev/documentation/terminal-options.html) cover pane content, prompts, pane titles, tabs, status text and text-based plugin interfaces.

```kdl
terminal {
    font "SebMono Micro"
    font_size 13
    font_weight "regular"
    cell_width 1.0
    line_height 1.0
    ligatures false
    system_fonts true
}
```

Remove any `font_bold`, `font_italic` or `font_bold_italic` overrides pointing to another family to use SebMono's own styles.
This example keeps operators literal.
An unresolved family falls back to Zellij's built-in font.

### Inside another terminal

When you start `zellij` inside [Zed](#zed-editor) or [WezTerm](#wezterm), that host selects the font for the entire grid.
Set the host terminal font locally and open a new terminal tab.
If separators appear as boxes, keep a symbol fallback or try `zellij options --simplified-ui true`.
To keep that [simplified interface](https://zellij.dev/documentation/faq.html), add `simplified_ui true` at the top level of `config.kdl`.

### Web client

Install the family on the computer running the browser.
For an existing [Zellij web client](https://zellij.dev/documentation/web-client.html), add this separate block to `config.kdl` and restart the web server for the change to take effect.

```kdl
web_client {
    font "SebMono Micro"
    font_size 16
}
```

## Zed editor

Open your user `settings.json` with `Cmd+Option+,` on macOS or `Ctrl+Alt+,` on Linux and Windows.
Merge these keys into your existing [Zed settings](https://zed.dev/docs/reference/all-settings), preserving other entries in `terminal` and `markdown_preview`.
The same family applies to interface text, editor buffers, the integrated terminal, both sides of the Agent panel, Markdown prose and code, and Mermaid labels.

```json
{
  "ui_font_family": "SebMono Micro",
  "ui_font_size": 16,
  "ui_font_features": { "calt": false, "liga": false, "clig": false },
  "buffer_font_family": "SebMono Micro",
  "buffer_font_size": 16,
  "buffer_font_features": { "calt": false, "liga": false, "clig": false },
  "terminal": {
    "font_family": "SebMono Micro",
    "font_size": 16,
    "font_features": { "calt": false, "liga": false, "clig": false }
  },
  "agent_ui_font_family": "SebMono Micro",
  "agent_ui_font_size": 16,
  "agent_buffer_font_family": "SebMono Micro",
  "agent_buffer_font_size": 16,
  "markdown_preview": {
    "font_family": "SebMono Micro",
    "code_font_family": "SebMono Micro",
    "font_size": 16
  },
  "mermaid_font_family": "SebMono Micro"
}
```

Check the project tree, tabs, command palette, a source file, a new terminal, an Agent response and a Markdown preview with inline code.
Zed documents the OpenType feature switches for macOS and Windows.
These settings use the grouped family with literal operators.
Icons, emoji, unavailable characters and native system dialogs can use other fonts.
See [Zed's font controls](https://zed.dev/docs/visual-customization) and [font fallbacks](https://zed.dev/docs/appearance).

### Check text and alignment

Run this in a Zellij pane or the Zed terminal and compare the two rows with the same text in an editor buffer.
Both closing bars should line up, including when the Code edition joins operators.

```sh
printf '%s\n' '|0OQ 1Il rn m []{}|' '|->  &&  !=  ===  |'
```

## WezTerm

The following measurements come from the [WezTerm check](source/sebmono/qa/terminal.py) using the release TTFs at four point sizes.
The numbers are horizontal cell advances in pixels on the test machine.
Display scaling and rounding can change the results.

| Family | 11 pt | 12 pt | 13 pt | 14 pt |
| --- | ---: | ---: | ---: | ---: |
| Nano | 5 | 5 | 5 | 6 |
| Micro | 5 | 5 | 6 | 6 |
| Slim | 5 | 6 | 6 | 7 |
| Compact | 5 | 6 | 6 | 7 |
| Comfortable | 6 | 6 | 7 | 7 |

For installed fonts, use the family name for both terminal text and the [tab bar](https://wezterm.org/config/lua/config/window_frame.html).
Merge these entries into the existing configuration table.

```lua
font = wezterm.font("SebMono Micro"),
font_size = 13,
line_height = 1.0,
window_frame = {
  font = wezterm.font("SebMono Micro"),
  font_size = 13,
},
```

To select Code by exact PostScript name, point [font_dirs](https://wezterm.org/config/lua/config/font_dirs.html) at the directory containing the TTF files.
Use these entries in place of the family-based font settings, adjusting the absolute path.
The [font rules](https://wezterm.org/config/lua/config/font_rules.html) select each matching style.

```lua
font_dirs = { "/absolute/path/to/SebMono/build/TTF/SebMono Micro" },
font = wezterm.font("SebMonoMicroCode-Regular"),
font_rules = {
  { intensity = "Bold", italic = true, font = wezterm.font("SebMonoMicroCode-BoldItalic") },
  { intensity = "Bold", font = wezterm.font("SebMonoMicroCode-Bold") },
  { italic = true, font = wezterm.font("SebMonoMicroCode-Italic") },
},
harfbuzz_features = { "calt=1", "liga=1", "clig=1" },
```

Run `wezterm ls-fonts --text "a->b && c"` and check that the resolved filename includes `MicroCode`.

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

Set both the editor and [integrated terminal](https://code.visualstudio.com/docs/terminal/appearance) in user settings.

```json
{
  "editor.fontFamily": "'SebMono Micro', monospace",
  "editor.fontLigatures": false,
  "terminal.integrated.fontFamily": "'SebMono Micro', monospace",
  "terminal.integrated.fontLigatures.enabled": false
}
```

## Build from source

SebMono uses Python and Rust for the font engine and a prebuilt Fontra interface for visual editing.
Install [uv](https://docs.astral.sh/uv/) and [stable Rust](https://rustup.rs/).
The first build downloads the locked dependencies and compiles the local geometry module.
Run the following command from the SebMono directory.

```sh
uv run --locked --directory source sebmono build
```

From inside `source/`, run `uv run --locked sebmono build` for the same release.
See the [CLI guide](source/README.md) for all eight commands.

The [build pipeline](source/sebmono/build/pipeline.py) compiles and checks 80 styles in two formats.
It uses the [comparison templates and reference fonts](source/comparison/) to generate the offline comparison page.
It publishes the fonts, stylesheet, comparison page and checksums together.
Repeat the command after editing the design.
An unchanged run verifies the saved hashes and skips compilation.

| Output | Contents |
| --- | --- |
| [build/TTF/](build/TTF) | 80 desktop fonts grouped by width |
| [build/WOFF2/](build/WOFF2) | 80 web fonts and [CSS](build/WOFF2/seb-mono.css) |
| [Compare.html](Compare.html) | Offline comparison with six embedded reference fonts |
| [build/SHA256SUMS.txt](build/SHA256SUMS.txt) | SHA-256 checksums for all 160 fonts |
| [build/OFL.txt](build/OFL.txt) | Font license and attribution |

### Build one family

Use a separate output directory to try a design without changing the release.
Paths passed to the CLI are relative to `source/`.

```sh
uv run --locked --directory source sebmono build --family Nano --out .cache/nano
uv run --locked --directory source sebmono build --family Micro --style Regular --edition Code --out .cache/one
uv run --locked --directory source sebmono verify .cache/one --face SebMonoMicroCode-Regular
uv run --locked --directory source sebmono inspect SebMonoMicroCode-Regular colon --root .cache/one --text '&&'
```

Each build produces TTF and WOFF2 files under its own `build/` directory.
A partial build also refreshes any previously built faces in that output directory affected by a shared change.
Use `--clean` to recompile the selected faces and `--jobs 2` to reduce concurrency.
See [build performance and recovery](source/docs/performance.md) for cache details.

## Develop SebMono

### Design Studio

```sh
uv run --locked --directory source sebmono studio
```

Open [Design Studio](http://127.0.0.1:8790/studio) while the local server is running.
Select a face, enter a character, and choose **Show**.
Adjust a point in Fontra or use the sliders.
Choose a scope and **Preview draft** to see how the change adapts across widths.
The working UFO stays local in `source/studio-work/`.
**Save to design** stores the edit in `source/design/edits.json`.
Rebuild and reload Studio to view the compiled text samples.

### Source guide

The [source map](source/README.md#source-map) separates the [glyph engine](source/sebmono/engine/), [Design Studio](source/sebmono/studio/), [build pipeline](source/sebmono/build/) and [quality checks](source/sebmono/qa/).
The [architecture guide](source/docs/architecture.md) follows an edit from a Studio draft through the Rust geometry code to the published fonts.
The [root ignore rules](.gitignore) exclude `build/`, `source/.cache/`, local Studio drafts and Rust compiler output.
Keep [design sources](source/design/), saved edits and the Python and Rust lockfiles in version control.

The [development guide](source/docs/development.md) explains the quadratic masters, visual editing, component dependencies, layout tables, UFO export and compiler checks.
Use [parameters.json](source/design/parameters.json) for design adjustments and [naming.toml](source/design/naming.toml) for credits and descriptions.
The release version comes from [pyproject.toml](source/pyproject.toml).

The project includes skills for [inspection](.agents/skills/sebmono-inspect/SKILL.md), [building](.agents/skills/sebmono-build/SKILL.md), [design changes](.agents/skills/sebmono-enhance/SKILL.md) and [comparison](.agents/skills/sebmono-compare/SKILL.md).

## Validation

From the SebMono directory, run the following checks after a complete build.

```sh
uv run --locked --directory source python -m unittest discover -s tests
cargo test --locked --manifest-path source/crates/geometry/Cargo.toml
uv run --locked --directory source sebmono verify
uv run --locked --directory source sebmono compare --check
```

The verifier checks names, weights, spacing, Unicode coverage, ligature behavior and release files.
The comparison checks the saved [baseline](.agents/skills/sebmono-compare/references/baseline.md).
With WezTerm installed, run `uv run --locked --directory source sebmono verify --terminal` to check font selection and cell advances at 11 through 14 points.
For Core Text and small-size proofs, see [platform checks](source/docs/development.md#verify-the-build).

## License

SebMono uses the [SIL Open Font License 1.1](source/design/OFL.txt).
The bundled editor includes its [GPLv3 license](source/vendor/fontra/FONTRA-LICENSE.txt) and corresponding source in [vendor](source/vendor/fontra/).
