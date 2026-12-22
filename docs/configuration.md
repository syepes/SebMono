# Configure SebMono

[Install the desktop fonts](../README.md#install) before changing an application's settings.
The [short examples](../README.md#configure-your-app) use Micro.
Use the same width for the editor and terminal when you want their columns to match.

See the [feature guide](features.md) for optional character variants, selective ligatures and terminal fallback.

## Choose Standard or Code

| Selection method | Standard | Code |
| --- | --- | --- |
| Family and style | SebMono Micro / Regular | SebMono Micro / Regular Code |
| PostScript name | `SebMonoMicro-Regular` | `SebMonoMicroCode-Regular` |
| Family in the supplied CSS | `SebMono Micro` | `SebMono Micro Code` |

A family-only control can choose Standard even with ligatures enabled.
Use a named style or exact PostScript name where supported.
With a Code face selected, `calt`, `liga` and `clig` control shaping.
These features preserve the number of cells in operators such as `&&`, `->` and `===`.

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

## WezTerm

The following measurements come from the [WezTerm check](../source/sebmono/qa/terminal.py) using the release TTFs at four point sizes.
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
These settings form a complete `~/.wezterm.lua` file.
If you already have one, merge the keys into its configuration table.

```lua
local wezterm = require 'wezterm'
return {
  font = wezterm.font("SebMono Micro"),
  font_size = 13,
  line_height = 1.0,
  window_frame = {
    font = wezterm.font("SebMono Micro"),
    font_size = 13,
  },
}
```

To select Code by exact PostScript name, point [font_dirs](https://wezterm.org/config/lua/config/font_dirs.html) at the directory containing the TTF files.
Replace the sample path below with the absolute path of your Micro TTF folder.
The [font rules](https://wezterm.org/config/lua/config/font_rules.html) select each matching style.

```lua
local wezterm = require 'wezterm'
local regular = wezterm.font("SebMonoMicroCode-Regular")
return {
  font_dirs = { "/absolute/path/to/SebMono/build/TTF/SebMono Micro" },
  font = regular,
  font_size = 13,
  window_frame = { font = regular, font_size = 13 },
  font_rules = {
    { intensity = "Bold", italic = true, font = wezterm.font("SebMonoMicroCode-BoldItalic") },
    { intensity = "Bold", font = wezterm.font("SebMonoMicroCode-Bold") },
    { italic = true, font = wezterm.font("SebMonoMicroCode-Italic") },
  },
  harfbuzz_features = { "calt=1", "liga=1", "clig=1" },
}
```

Run `wezterm ls-fonts --text "a->b && c"` and check that the resolved filename includes `MicroCode`.

## Browsers and websites

In Chrome, open `chrome://settings/fonts` and choose the family under **Fixed-width font**.
Sites can specify their own font and line height.
For a web project, include the generated `build/WOFF2/seb-mono.css` stylesheet and retain its relative folder structure.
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

To keep operators literal, configure the editor and [integrated terminal](https://code.visualstudio.com/docs/terminal/appearance) in user settings.

```json
{
  "editor.fontFamily": "'SebMono Micro', monospace",
  "editor.fontLigatures": false,
  "terminal.integrated.fontFamily": "'SebMono Micro', monospace",
  "terminal.integrated.fontLigatures.enabled": false
}
```

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Duplicate styles or unexpected letterforms | Check for older active copies in your font manager, then restart the app. |
| Operators stay literal | Confirm the selected style is Code, check the feature settings and try `&&` in [Compare.html](../Compare.html). |
| Only some text changes in Zed | Check explicit Agent, preview, Mermaid and terminal overrides, then open a fresh terminal. |
| Zellij ignores the font | Identify the client rendering the session and configure that client locally. |
| Missing symbols or emoji | Keep a fallback font for unsupported characters, including most East Asian text and emoji. |
| Website falls back to monospace | Check that the stylesheet loads and its relative WOFF2 URLs still point to the family folders. |

### Check text and alignment

Run this in a Zellij pane or the Zed terminal and compare the two rows with the same text in an editor buffer.
Both closing bars should line up, including when the Code edition joins operators.

```sh
printf '%s\n' '|0OQ 1Il rn m []{}|' '|->  &&  !=  ===  |'
```

Applications can round cell sizes and override line heights.
If the rows drift, check letter spacing, fallback fonts and terminal cell width before changing the font size.
