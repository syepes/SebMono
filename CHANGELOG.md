# Changelog

This changelog follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.1.0] - 2026-12-22

Download the [desktop TTF archive](https://github.com/syepes/SebMono/releases/download/v1.1.0/SebMono-v1.1.0-TTF.zip) or [web WOFF2 archive](https://github.com/syepes/SebMono/releases/download/v1.1.0/SebMono-v1.1.0-WOFF2.zip) and verify it against the [SHA-256 checksums](https://github.com/syepes/SebMono/releases/download/v1.1.0/SHA256SUMS.txt).

To try these changes from the repository root, run `uv run --locked --directory source sebmono install --update` and restart your applications.

### Added

- 💡 feat: Customize individual characters with `cv01` through `cv10` or choose one of six [readability presets](docs/features.md#opentype-controls) without changing column widths.
- 💡 feat: Choose among eight Code ligature groups (`ss11` through `ss18`) with `calt` disabled, or leave `calt` on for the default joins.
- 💡 feat: Added 16 mathematical arrows and equality symbols, bringing each face to 7,746 Unicode characters.
- 💡 feat: Compare selected fonts in vertically aligned rows, match x-heights, simulate a terminal grid and check for missing characters.
- 💡 feat: Expanded the comparison from six to eleven reference fonts with Atkinson Hyperlegible Mono, Cascadia Code, Fira Code, JetBrains Mono and Monaspace Neon.
- 💡 feat: Share comparison settings without including custom text and copy configurations for WezTerm, Zellij, Zed, VS Code, Ghostty, Kitty and Alacritty.
- 💡 feat: Install selected families, styles or editions on macOS, Linux and Windows, download verified releases, preview changes with `--dry-run` and remove unchanged CLI-managed fonts.
- 💡 feat: Use `sebmono list` to see installed files and `sebmono doctor --terminal wezterm` to check duplicates, shaping, fallback fonts and cell advances.
- 💡 feat: Preview edits across all five widths in [Design Studio](docs/design.md), search by Unicode value, adjust stroke thickness and save named experiments.
- 💡 feat: Try the [live comparison](https://syepes.github.io/SebMono/) without installing fonts.

### Fixed

- 🐛 fix: Longer operators such as `<=>` and `<!--` take priority when several Code ligature groups are active.

### Changed

- 🚀 perf: The website loads reference fonts as their rows approach the viewport, while [Compare.html](Compare.html) remains self-contained for offline use.
- 🧪 tests: Release checks now cover small-size rendering, terminal joins, OpenType substitutions, browser layouts and the [FontBakery universal profile](docs/quality.md).
- 🪄 refactor: The live comparison updates only after a release is published.

### Documentation

- 📃 docs: Added [feature and fallback examples](docs/features.md) and [installation instructions](docs/development.md#select-list-and-remove-fonts) for the expanded CLI.

## [1.0.0] - 2026-12-22

### Added

- 🎉 init: Released SebMono in five widths from Nano to Comfortable, with 80 styles across four weights, upright and italic forms, and Standard and Code editions.
- 💡 feat: Standard displays literal operators, while Code can join them visually and retain one terminal cell per character.
- 💡 feat: Included an offline comparison with six reference fonts, editable font sources, Design Studio and incremental builds.
- 💡 feat: Added the macOS and Linux installer with per-user installation by default, optional `--system` installation and explicit `--update` for replacements.
- 📦 package: Download the [desktop TTF archive](https://github.com/syepes/SebMono/releases/download/v1.0.0/SebMono-v1.0.0-TTF.zip) or [web WOFF2 archive](https://github.com/syepes/SebMono/releases/download/v1.0.0/SebMono-v1.0.0-WOFF2.zip) and verify it against the [SHA-256 checksums](https://github.com/syepes/SebMono/releases/download/v1.0.0/SHA256SUMS.txt).

### Documentation

- 📃 docs: Published [application configuration examples](README.md#configure-your-app) and a [developer quick start](docs/README.md).

[Unreleased]: https://github.com/syepes/SebMono/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/syepes/SebMono/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/syepes/SebMono/releases/tag/v1.0.0
