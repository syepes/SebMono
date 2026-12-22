# Personalize SebMono

Open [Compare.html](../Compare.html) to try the local build offline.
The [published comparison](https://syepes.github.io/SebMono/) follows the latest successful release.
The features below require a build that includes them.

## Choose a sample

1. Open **Fonts**, choose **Clear** and select the fonts you want.
   The comparison stacks all selections vertically from narrow to wide within each section.
2. Choose **Character variants**, **European languages**, **Science and arrows**, a programming language or **Your text**.
   Custom text stays in the page and is excluded from settings links.
3. Enable **Equal x-height** to compare lowercase letters at the same apparent height.
   The column counts reflect the resulting font sizes.
4. Choose **Terminal** to set a viewport width, grid and column guide.
   At 16 px and 960 px with equal-height scaling off, expect 144, 139, 126, 121 and 116 columns in family order.
   DPI affects the device-pixel estimate.
   The WezTerm table records a separate measured window.
5. Open **Characters** to inspect a character or a Unicode value like `U+27F5`.
   Missing characters can come from a fallback font even when the sample looks complete.
   The browser checks the font's character map, while the terminal diagnostic reports actual file selection.
6. Choose **Copy settings link** to share a view.
   A link to a local file requires the same file path on the receiving device.

## OpenType controls

Every addition is optional.
The five fixed cell widths apply across editions, weights and slopes.
Choose **Typography** for a preset or combine the individual switches.

| Tag | Change | Sample |
| --- | --- | --- |
| `ss01` | Distinct identifiers | `0I1li` |
| `ss02` | Simpler letterforms | `ag@&` |
| `ss03` | Heavier punctuation and raised asterisk | `.,:;!*` |
| `ss04` | Mathematical forms | `0-*+=` |
| `ss05` | Small terminal text | `Ili1.,:;!` |
| `ss06` | Adjust neighboring outlines inside fixed cells | `rn mm mw ii il .. ,,` |
| `cv01` to `cv03` | Flat foot, shorter bars and a flagged digit | `l I 1` |
| `cv04` and `cv05` | Single-storey forms | `a g` |
| `cv06` | Square dot | `i` |
| `cv07` to `cv10` | Compact at sign, narrow ampersand, raised asterisk and shorter dollar stem | `@ & * $` |
| `zero` | Alternate zero | `0OQ` |
| `onum` or `lnum` | Old-style or lining numerals | `0123456789` |
| `frac` | Fraction forms in supported sequences | `1/2 3/4` |

For Code, leave `calt` on for the default programming ligatures.
For a selective configuration, turn it off and enable individual groups.
The **Ligatures** panel does this automatically.
Reference fonts use their own default shapes and the general ligature switch.
SebMono-specific tags apply only to SebMono.

| Code tag | Group | Examples |
| --- | --- | --- |
| `ss11` | Arrows | `-> => <->` |
| `ss12` | Comparisons | `<= != ===` |
| `ss13` | Pipelines | `<~ ~>` |
| `ss14` | Logic | `&&` |
| `ss15` | Comments | `// /* */` |
| `ss16` | Type annotations | `:: := ::=` |
| `ss17` | Math | `++ -- <=>` |
| `ss18` | HTML and XML | `<!-- </ />` |

See the complete [feature definitions](../source/design/features.json) and [per-cell operator substitutions](../source/design/operators.json).
The [design guide](design.md) explains how to adjust outlines in Studio.

## App settings and fallback

Use **App settings** in the comparison to generate a Regular configuration for WezTerm, Zellij, Zed, VS Code, Ghostty, Kitty or Alacritty.
Use the edition switch to choose Regular or Regular Code.
The [configuration guide](configuration.md) covers host-specific font selection.
Zellij running as a multiplexer inherits the host's rendering.
The built-in terminal snippet uses its ligature switch.
VS Code's editor accepts individual feature tags.
The terminal snippet uses its ligature switch.
Alacritty receives family and style settings.

For example, use the following WezTerm configuration to combine small text and arrows with an external icon fallback.

```lua
local wezterm = require 'wezterm'
return {
  font = wezterm.font_with_fallback({ 'SebMono Micro Code', 'Symbols Nerd Font Mono' }),
  harfbuzz_features = { 'calt=0', 'ss05=1', 'ss11=1' },
}
```

The standard Powerline separators, block elements, Braille spinners and box drawing are already in the fonts.
The new technical characters cover U+27F5 through U+27FF, U+2934, U+2935, U+2937, U+2A75 and U+2A76.
The Characters panel probes 19 European letters, 13 combining marks, 21 math symbols, 25 terminal characters and 22 Powerline symbols.
All of those samples are mapped in the local build.
These probes cover representative characters, so test actual words and combining sequences before claiming support for a language.
Use [Symbols Nerd Font Mono](https://www.nerdfonts.com/font-downloads) separately for other icons.
Try the **Prompt and progress** sample, then check the application itself.

```sh
uv run --locked --directory source sebmono doctor --family Micro --edition Code --terminal wezterm --text '0O1Il -> => && │█   ' --json
```

The diagnostic searches the installer's user and system directories for identities and duplicate files.
It shapes one installed face or falls back to the local build if selection is ambiguous or missing.
The optional WezTerm probe uses a clean configuration at 13 pt and 144 DPI.
It reports the files, glyphs and advances returned by WezTerm, including built-in fallback.
Check your own configuration separately with `wezterm ls-fonts --text '  '`.

## Distribution

Use the [SebMono CLI](development.md#select-list-and-remove-fonts) to install, list, update and remove fonts on macOS, Linux and Windows.
Run `uv run --locked --directory source sebmono install --from-release` to install the latest published fonts.
Append `--update` to upgrade an existing installation or `--dry-run` to preview changes.

For Linux packages, verify the release checksums and unpack the TTF ZIP into an empty staging directory.
Install only the TTF files into the package's font tree and ship the bundled OFL.
For example, from the extracted archive with an absolute staging root already assigned to `DESTDIR`, run the following commands.

```sh
install -d "${DESTDIR:?}/usr/share/fonts/truetype/sebmono"
install -m 0644 "SebMono "*/*.ttf "$DESTDIR/usr/share/fonts/truetype/sebmono/"
install -Dm0644 OFL.txt "$DESTDIR/usr/share/doc/sebmono/OFL.txt"
```

Use the distribution's Fontconfig trigger after installation and removal.
Keep comparison references and website assets outside font packages.
