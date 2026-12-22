# SebMono 1.0.0

SebMono is a monospaced font for code, terminals and text-heavy interfaces.
Start with **SebMono Micro** at 13 pt in a terminal or 16 px in an editor.
For long logs and narrow panes, **Nano** fits the most columns.
For more space between letters, try **Comfortable**.

Open [Compare.html](Compare.html) locally to try your own text offline and compare the five widths with six reference fonts.
The page includes all the fonts it needs.

## Choose a width and style

| Family | Cell in em | Line height | Columns at 16 px in 960 px |
| --- | ---: | ---: | ---: |
| SebMono Nano | 0.416 | 1.20 em | 144 |
| SebMono Micro | 0.430 | 1.20 em | 139 |
| SebMono Slim | 0.475 | 1.20 em | 126 |
| SebMono Compact | 0.495 | 1.22 em | 121 |
| SebMono Comfortable | 0.515 | 1.25 em | 116 |

Column counts are estimates before pixel rounding.
All widths share an x-height of 0.52 em and a capital height of 0.695 em.
Combining marks take no extra space.

Each family has **16 styles** across Regular, Medium, SemiBold and Bold, with matching italics and two editions.

- **Standard** is the default and shows operators such as `->` and `&&` literally.
- **Code** can join operators visually while preserving one cell per character.

## Install

On macOS or Linux, install [uv and stable Rust](docs/README.md) and run this command from the SebMono repository root.
Linux also needs Fontconfig (`fc-cache`).

```sh
uv run --locked --directory source sebmono install
```

The command builds the fonts as needed and installs all 80 desktop styles for your account.
It preserves existing fonts by default.
Append `--update` to replace changed SebMono fonts, `--system` to install for everyone, or both to update the system installation.
See [installation locations and troubleshooting](docs/development.md#install-desktop-fonts).

To install just one width manually, open its folder under `build/TTF/` and install the 16 TTF files with your system font manager.
On macOS, open the files in Font Book and click **Install**.

Restart open apps and choose **SebMono Micro** and **Regular** or **Regular Code**.

Apps with only a family picker may select Standard.
Turning on ligatures cannot switch editions.

## Configure your app

Merge these settings into your existing configuration.
Replace `SebMono Micro` with the width you installed.

### Zellij

For `zellij terminal`, add this block to `~/.config/zellij/config.kdl`.
If you run `zellij` inside another terminal, set that terminal's font instead.

```kdl
terminal {
    font "SebMono Micro"
    font_size 13
}
```

[Zellij desktop, host terminal and web client settings](docs/configuration.md#zellij)

### Zed editor

Set the UI, editor and integrated terminal in your user `settings.json`.
The Agent panel, Markdown preview and Mermaid labels inherit these families unless you override them.

```json
{
  "ui_font_family": "SebMono Micro",
  "ui_font_size": 16,
  "buffer_font_family": "SebMono Micro",
  "buffer_font_size": 16,
  "terminal": { "font_family": "SebMono Micro", "font_size": 16 }
}
```

[Zed settings for the Agent panel, Markdown and Mermaid](docs/configuration.md#zed-editor)

### WezTerm

Use this in `~/.wezterm.lua` for terminal text and the fancy tab bar.

```lua
local wezterm = require 'wezterm'
local font = wezterm.font("SebMono Micro")
return {
  font = font,
  font_size = 13,
  window_frame = { font = font, font_size = 13 },
}
```

[WezTerm Code styles and measured cell widths](docs/configuration.md#wezterm)

### VS Code

Add these keys to your user `settings.json`.

```json
{
  "editor.fontFamily": "'SebMono Micro', monospace",
  "terminal.integrated.fontFamily": "'SebMono Micro', monospace"
}
```

[VS Code ligature settings](docs/configuration.md#vs-code)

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
