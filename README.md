# SebMono 1.1.0

SebMono is a monospaced font for code, terminals and text-heavy interfaces.
Start with **SebMono Micro** at 13 pt in a terminal or 16 px in an editor.
For long logs and narrow panes, **Nano** fits the most columns.
For more space between letters, try **Comfortable**.

Try the [published release](https://syepes.github.io/SebMono/) without installing anything.
Open [Compare.html](Compare.html) locally to try the latest changes against **11 reference fonts**.
Use **Fonts** to choose any combination, **Typography** to test variants and **Characters** to check coverage.
Samples stay stacked vertically at the same left edge.
**Copy settings link** leaves your custom text out of the URL.

## Choose a width and style

| Family | Cell in em | Line height | Columns at 16 px in 960 px |
| --- | ---: | ---: | ---: |
| SebMono Nano | 0.416 | 1.20 em | 144 |
| SebMono Micro | 0.430 | 1.20 em | 139 |
| SebMono Slim | 0.475 | 1.20 em | 126 |
| SebMono Compact | 0.495 | 1.22 em | 121 |
| SebMono Comfortable | 0.515 | 1.25 em | 116 |

Column counts are estimates before pixel rounding.
All widths share an x-height of 0.546 em and a capital height of 0.695 em.
Open curves in `c` and `e` and a short top stroke on `l` help distinguish letters at small sizes.
Try the **Prose** and **Readability** samples in the [live comparison](https://syepes.github.io/SebMono/) at 12 to 18 px.
Combining marks take no extra space.

Each family has **16 styles** across Regular, Medium, SemiBold and Bold, with matching italics and two editions.

- **Standard** is the default and shows operators such as `->` and `&&` literally.
- **Code** can join operators visually while preserving one cell per character.

## Personalize the font

The local build includes 7,746 characters per face and ten optional letter, number and symbol variants.
Try `ss01` for clearer identifiers, `ss03` for stronger punctuation or `ss05` for small terminal text.
In Code, disable `calt` and enable `ss11` for arrows alone.
See the [feature guide](docs/features.md) for all presets, groups, terminal symbols and app settings.

## Install

On macOS, Linux or Windows, install [uv and stable Rust](docs/README.md) and run this command from the SebMono repository root.
Linux also needs Fontconfig (`fc-cache`).

```sh
uv run --locked --directory source sebmono install
```

The command builds the fonts as needed and installs all 80 desktop styles for your account.
It preserves existing fonts by default.
Append `--update` to replace changed SebMono fonts, `--system` to install for everyone, or both to update the system installation.
For one edition, append `--family Micro --edition Code`.
Use `--from-release` to install the latest published TTF files, which may predate local changes.

```sh
uv run --locked --directory source sebmono list
uv run --locked --directory source sebmono doctor --terminal wezterm
uv run --locked --directory source sebmono uninstall --family Micro --dry-run
```

Omit `--dry-run` to remove unchanged files managed by the installer.
See [installation locations and troubleshooting](docs/development.md#install-desktop-fonts).

To install just one width manually, open its folder under `build/TTF/` and install the 16 TTF files with your system font manager.
On macOS, open the files in Font Book and click **Install**.

Restart your apps after installation.

## Configure your app

Choose **Regular** for literal operators or **Regular Code** for joined operators with the same character spacing.
If your font picker groups both styles, select **SebMono Micro** first, then choose the style.
For apps that accept a family name, use the names below.

| Width | Regular | Regular Code |
| --- | --- | --- |
| Nano | `SebMono Nano` | `SebMono Nano Code` |
| Micro | `SebMono Micro` | `SebMono Micro Code` |
| Slim | `SebMono Slim` | `SebMono Slim Code` |
| Compact | `SebMono Compact` | `SebMono Compact Code` |
| Comfortable | `SebMono Comfortable` | `SebMono Comfortable Code` |

Some apps only see the grouped family and may fall back to another font when you request the Code name.
Turning on ligatures alone cannot switch editions.
[Check the result](#check-your-font) after applying the settings.

Choose one example for your app and merge it into your existing configuration.
Replace `Micro` throughout with your preferred width.

[WezTerm](#wezterm) · [Zellij](#zellij) · [Zed](#zed-editor) · [VS Code](#vs-code)

### WezTerm

Use `~/.wezterm.lua` for terminal text and the fancy tab bar.

**Regular**

```lua
local wezterm = require 'wezterm'
local font = wezterm.font("SebMono Micro")
return {
  font = font,
  font_size = 13,
  harfbuzz_features = { "calt=0" },
  window_frame = { font = font, font_size = 13 },
}
```

**Regular Code**

```lua
local wezterm = require 'wezterm'
local font = wezterm.font("SebMono Micro Code")
return {
  font = font,
  font_size = 13,
  harfbuzz_features = { "calt=1" },
  window_frame = { font = font, font_size = 13 },
}
```

Run `wezterm ls-fonts --text "a->b && c"` and check the file path.
For Micro, expect `SebMonoMicro-Regular.ttf` or `SebMonoMicroCode-Regular.ttf`.
If the wrong file loads, see [WezTerm font directories and style rules](docs/configuration.md#wezterm).

### Zellij

When you run `zellij` inside [WezTerm](#wezterm), [Zed](#zed-editor) or [VS Code](#vs-code), configure the host terminal.
The host draws the panes, tabs and status bar.

For the [built-in terminal](https://zellij.dev/documentation/terminal-options.html) in Zellij 0.46 or later, use `~/.config/zellij/config.kdl` and launch `zellij terminal`.

**Regular**

```kdl
terminal {
    font "SebMono Micro"
    font_size 13
    font_weight "regular"
    ligatures false
}
```

**Regular Code**

```kdl
terminal {
    font "SebMono Micro Code"
    font_size 13
    font_weight "regular"
    ligatures true
}
```

If the built-in terminal cannot find the Code family, start `zellij` inside WezTerm configured for Regular Code.
See [Zellij desktop, host terminal and web client settings](docs/configuration.md#zellij).

### Zed editor

Run `zed: open settings file` from the command palette and merge these keys into your user `settings.json`.
Keep any other keys in the existing `terminal` object.
The examples cover the interface, editor buffers and integrated terminal.

**Regular**

```json
{
  "ui_font_family": "SebMono Micro",
  "ui_font_size": 16,
  "ui_font_weight": 400,
  "ui_font_features": { "calt": false },
  "buffer_font_family": "SebMono Micro",
  "buffer_font_size": 16,
  "buffer_font_weight": 400,
  "buffer_font_features": { "calt": false },
  "terminal": {
    "font_family": "SebMono Micro",
    "font_size": 16,
    "font_features": { "calt": false }
  }
}
```

**Regular Code**

```json
{
  "ui_font_family": "SebMono Micro Code",
  "ui_font_size": 16,
  "ui_font_weight": 400,
  "ui_font_features": { "calt": true },
  "buffer_font_family": "SebMono Micro Code",
  "buffer_font_size": 16,
  "buffer_font_weight": 400,
  "buffer_font_features": { "calt": true },
  "terminal": {
    "font_family": "SebMono Micro Code",
    "font_size": 16,
    "font_features": { "calt": true }
  }
}
```

Zed documents [terminal font features](https://zed.dev/docs/reference/all-settings#terminal-font-features) for macOS and Windows.
If other panels use a different font, check [Agent, Markdown and Mermaid overrides](docs/configuration.md#zed-editor).

### VS Code

Run **Preferences: Open User Settings (JSON)** from the Command Palette.
Set the editor and [integrated terminal](https://code.visualstudio.com/docs/terminal/appearance#_ligatures) separately in `settings.json`.
These settings leave menus and the sidebar unchanged.

**Regular**

```json
{
  "editor.fontFamily": "'SebMono Micro', monospace",
  "editor.fontWeight": "400",
  "editor.fontLigatures": false,
  "terminal.integrated.fontFamily": "'SebMono Micro', monospace",
  "terminal.integrated.fontWeight": "400",
  "terminal.integrated.fontLigatures.enabled": false
}
```

**Regular Code**

```json
{
  "editor.fontFamily": "'SebMono Micro Code', monospace",
  "editor.fontWeight": "400",
  "editor.fontLigatures": true,
  "terminal.integrated.fontFamily": "'SebMono Micro Code', monospace",
  "terminal.integrated.fontWeight": "400",
  "terminal.integrated.fontLigatures.enabled": true
}
```

### Check your font

Paste these lines into a plain text buffer.

```text
|-> => != === &&|
|123456789012345|
```

For the same check in a new terminal, run the following command.

```sh
printf '%s\n' '|-> => != === &&|' '|123456789012345|'
```

With Regular, each operator shows its individual characters.
With Regular Code and contextual alternates (`calt`) enabled, the operators join visually.
The closing bars should line up in both styles.
If the Code family is missing from the app’s font list, check whether it offers **Regular Code** as a style under **SebMono Micro**.
If the bars drift or Code still looks like Regular, [check font selection and fallback](docs/configuration.md#troubleshooting).

### Browsers and websites

In Chrome, choose **SebMono Micro** under **Fixed-width font** at `chrome://settings/fonts`.
For a website, copy the contents of `build/WOFF2/` to `/fonts/` and include the stylesheet before your own rules.

```html
<link rel="stylesheet" href="/fonts/seb-mono.css">
<style>
  code, pre, kbd, samp { font-family: "SebMono Micro Code", monospace; }
</style>
```

[Web font names and OpenType settings](docs/configuration.md#browsers-and-websites)

## Guides

- [Configuration and troubleshooting](docs/configuration.md)
- [Developer quick start](docs/README.md) and [design and visual editing](docs/design.md)
- [Development](docs/development.md), [architecture](docs/architecture.md) and [build performance](docs/performance.md)

## Licenses

The fonts and their design data use the [SIL Open Font License 1.1](source/design/OFL.txt).
Each font includes both copyright notices and the complete license.
The [software license guide](source/LICENSE.md) covers the Apache 2.0 engine and bundled GPLv3 Design Studio.
