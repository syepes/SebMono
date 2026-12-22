# Developing SebMono

Start with the [complete build and single-face walkthrough](README.md).
For glyph editing, see [Design Studio and the master format](design.md).
The [architecture guide](architecture.md) maps commands to their implementations.

## Command reference

Run examples from the SebMono repository root.
Use `uv run --locked --directory source sebmono --help` to list commands and append `--help` to any command for options.
From inside `source/`, omit `--directory source`.
Both forms resolve relative arguments inside `source/`.

| Command | Purpose |
| --- | --- |
| `build` | Compile changed faces and package the complete set (use `--clean` to force recompilation). |
| `install` | Build and install the desktop fonts for this account or all users. |
| `list` | Show installed files, aliases, versions and ownership in both scopes. |
| `doctor` | Inspect selected files, missing characters, shaping and optional WezTerm measurements. |
| `uninstall` | Remove unchanged managed TTFs in one scope. |
| `studio` | Start the local Fontra editor on 127.0.0.1 and preview changes (default `--port 8790`). |
| `export` | Write editable UFO and designspace files to a fresh `--out` directory. |
| `inspect` | Show a glyph's source, metrics and optional shaping results. |
| `verify` | Check a release or one `--face`, with optional WezTerm checks via `--terminal`. |
| `compare` | Measure Regular faces and references or use `--check` to test the [baseline](../.agents/skills/sebmono-compare/references/baseline.md). |
| `audit` | Compare outlines, glyph order, coverage and advances with another build. |
| `proof` | Render a small-size comparison with another build at 12, 14, 16 and 18 pixels. |

## Install desktop fonts

From the repository root, run the same command on macOS, Linux and Windows.
Use the [build prerequisites](README.md) and install Fontconfig on Linux.

```sh
uv run --locked --directory source sebmono install
```

The first run builds the full release if necessary.
Subsequent runs reuse unchanged faces.
The [installer](../source/sebmono/install.py) checks the expected 80 TTFs against `build/SHA256SUMS.txt` before copying them.
It leaves WOFF2 and comparison fonts in the checkout.

| Append to `install` | Destination | What happens to different copies |
| --- | --- | --- |
| No flags | Current user | Skip and report |
| `--update` | Current user | Replace recognized SebMono styles in place |
| `--system` | All users | Skip and report |
| `--system --update` | All users | Replace recognized system copies in place |

Every mode installs missing styles and leaves identical files untouched.
The installer compares file contents, so `--update` also applies changes within the same font version.
Run uv as your regular user.
On macOS and Linux, the command uses `sudo` for privileged filesystem operations during system installs.
Use an elevated Windows terminal only for a system install.
Windows registers faces under the matching user or machine Fonts key and sends WM_FONTCHANGE.

| Platform | Current user | All users |
| --- | --- | --- |
| [macOS](https://support.apple.com/en-euro/guide/font-book/fntbk1004/mac) | `~/Library/Fonts/` | `/Library/Fonts/` |
| Windows | `%LOCALAPPDATA%\Microsoft\Windows\Fonts` | `%WINDIR%\Fonts` |
| Linux | `$XDG_DATA_HOME/fonts/` or `~/.local/share/fonts/` | `/usr/local/share/fonts/` |

Linux uses the [XDG default](https://specifications.freedesktop.org/basedir/latest/) when `XDG_DATA_HOME` is missing, empty or relative.
After copying fonts, the command refreshes the destination with [fc-cache](https://man.archlinux.org/man/fontconfig/fc-cache.1).
If that step fails, the fonts are installed and the error gives the command to retry.

### Select, list and remove fonts

`install`, `list` and `uninstall` accept the [same face filters](#select-faces-and-outputs).
The local installer builds the full release, then copies the selection.
`--from-release` skips compilation and verifies the latest official TTF ZIP against its published SHA-256 manifest, expected paths, face names and version.
The checksum and ZIP come from the same GitHub release.
Dry runs can build or download files and leave the installation unchanged.

```sh
uv run --locked --directory source sebmono install --family Micro --style Regular --dry-run
uv run --locked --directory source sebmono install --family Nano --edition Code --from-release
uv run --locked --directory source sebmono list --json
uv run --locked --directory source sebmono uninstall --family Nano --edition Code --dry-run
```

The installer tracks newly installed TTFs in `.sebmono-installed.json` in the destination directory.
It protects changed managed files and leaves manual installations outside its removal list, including recognized manual files upgraded with `--update`.
Removal defaults to the current user.
With no filters it targets all unchanged managed faces in that scope.
Use `--system` to select the system receipt.
See [distribution](features.md#distribution) for packaging.

### Troubleshooting

- **Skipped styles.** Review the reported names and rerun with `--update` in the same scope if you want to replace them.
- **Duplicate or conflicting fonts.** Resolve duplicates, symbolic links or unrelated files at the destination before retrying.
  The installer checks PostScript, family and style names and reports overlap with the other installation directory without changing it.
- **Interrupted copy.** The installer attempts to roll back a failed copy and reports the location of recovery files if rollback fails.
- **Fonts missing in an app.** Restart the app, then check Font Book on macOS or run `fc-list | grep SebMono` on Linux.
  Check for a personal copy taking precedence over a system font.

## Select faces and outputs

`build` and `export` accept the same filters.
Omit a filter to include all its values.

| Filter | Values |
| --- | --- |
| `--family` | `Nano`, `Micro`, `Slim`, `Compact`, `Comfortable` |
| `--style` | `Regular`, `Italic`, `Medium`, `MediumItalic`, `SemiBold`, `SemiBoldItalic`, `Bold`, `BoldItalic` |
| `--edition` | `Standard`, `Code` |

For example, build all 16 Micro faces in a separate directory and inspect the Code colon alongside an operator sample.

```sh
uv run --locked --directory source sebmono build --family Micro --out .cache/micro
uv run --locked --directory source sebmono inspect SebMonoMicroCode-Regular colon --root .cache/micro --text '&&'
```

Use the filename without its extension for a PostScript name.
`inspect` accepts a single character or a production glyph name.
It reads the master directly and adds compiled metrics when a matching TTF exists.
The `--text` option requires that TTF to shape the sample.

The direct compiler builds quadratic outlines in memory with Rust and fontTools.
The default output root is the repository root.
Choose a fresh `--out` for a new experiment because a scoped build also repairs previously built faces affected by shared changes.
Use `--clean` to recompile selected faces and `--jobs 2` to reduce concurrency.
See [performance and recovery](performance.md) for cache behavior.

## Export and compare one face

The `export` command writes editable UFO 3 files and static designspaces.
Choose a fresh destination to avoid collisions with existing projects.
Each new UFO includes both copyright notices and the full license in `fontinfo.plist`.
The command also writes `OFL.txt` alongside the designspaces and refuses to replace a different license.
Existing local Studio drafts stay untouched.
To compare compilers, first [build Nano Regular Code](README.md#develop-one-face) with the direct compiler.

```sh
uv run --locked --directory source sebmono export --family Nano --style Regular --edition Code --out .cache/exchange
uv run --locked --directory source sebmono build --compiler fontc --family Nano --style Regular --edition Code --out .cache/alternate
uv run --locked --directory source sebmono audit .cache/alternate --out .cache/one --face SebMonoNanoCode-Regular
```

The fontc compiler uses the same exporter and defaults to `source/.cache/fontc/` when you omit `--out`.
Both compilers use the same OpenType layout sources and run the cell, coverage, naming and HarfBuzz checks on TTF and WOFF2.

## Verify the build

Run these checks after a [complete build](README.md#build-from-source).

```sh
uv run --locked --directory source python -m unittest discover -s tests
cargo test --locked --manifest-path source/crates/geometry/Cargo.toml
uv run --locked --directory source sebmono verify
uv run --locked --directory source sebmono compare --check
```

On macOS, use the following checks with Swift and WezTerm installed.

```sh
swift source/tests/integration/check_coretext.swift build/TTF
uv run --locked --directory source sebmono verify --terminal
```

Core Text reads each release file directly without installing it.
The WezTerm check uses a temporary configuration, selects each PostScript name and verifies the resolved file and cell widths at 11, 12, 13 and 14 points.
It disables WezTerm's custom block rendering for the test so the box characters come from the font.

For an independent compiler comparison, build the full fontc matrix and compare it with the default build.

```sh
uv run --locked --directory source sebmono build --compiler fontc
uv run --locked --directory source sebmono audit .cache/fontc
uv run --locked --directory source sebmono proof .cache/fontc --code
```

The audit checks glyph order, coverage, advances and outlines across both builds.
Use `--face SebMonoNanoCode-Regular` on the audit for a single face.
The small-size proof at `source/.cache/proof.png` samples 12, 14, 16 and 18 px on light and dark backgrounds.
To compare a design experiment with the release, use `uv run --locked --directory source sebmono proof .. --out .cache/experiment` after a full build in that directory.
Review style selection, ligatures, combining marks, box drawing and cursor alignment in the target application.

## Compare layout with an earlier build

Before editing the design, run a complete build and copy its output into a fresh reference directory.
From the repository root, keep the same shell open for the comparison.

```sh
uv run --locked --directory source sebmono build
reference=$(mktemp -d)
cp -R build "$reference/"
```

After editing the design, rebuild and compare against that copy.

```sh
uv run --locked --directory source sebmono build
uv run --locked --directory source sebmono verify --against "$reference"
uv run --locked --directory source sebmono proof "$reference" --save .cache/regular.png
uv run --locked --directory source sebmono proof "$reference" --style Italic --code --save .cache/italic-code.png
```

The [layout check](../source/sebmono/qa/density.py) compares Unicode mappings, glyph advances and line metrics for both file formats.
It also shapes prose, accents and operators in the desktop fonts with features on and off.
Use `audit` for two compilers building the same design, since an intentional outline change will fail that check.

On macOS, the optional second directory adds line break comparisons at four sizes and two text widths to the Core Text check.

```sh
swift source/tests/integration/check_coretext.swift build/TTF "$reference/build/TTF"
```

## Review a comparison

Open [Compare.html](../Compare.html) to review both editions alongside eleven references, including [OpenMono](https://github.com/anomalyco/openmono) Regular and ExtraCondensed and [Intel One Mono](https://github.com/intel/intel-one-mono) Regular.
The [baseline](../.agents/skills/sebmono-compare/references/baseline.md) compares column counts at fixed sizes and equal lowercase height.
The command also checks mapping counts, operator shaping and input hashes.
Review a hash change separately from a change in metrics or shaping.

To inspect a candidate, run `uv run --locked --directory source sebmono compare --root .cache/experiment` after building the full set in that directory.
For an intentional baseline change, follow the [comparison procedure](../.agents/skills/sebmono-compare/SKILL.md#refresh-an-intentional-baseline).

## Dependencies and provenance

Keep the design sources, saved edits, dependency lockfiles and bundled editor under version control.
The [ignore rules](../.gitignore) exclude release fonts, Studio drafts, locks and tool caches.
Local builds use `project.version` from [pyproject.toml](../source/pyproject.toml).
[GitHub releases](#publish-a-github-release) use the version from the matching Git tag.

The [Python lock](../source/uv.lock) and [Rust lock](../source/crates/geometry/Cargo.lock) pin reproducible dependency sets.
Run `uv lock --upgrade --directory source` and `cargo update --manifest-path source/crates/geometry/Cargo.toml` when refreshing compatible versions.
Review explicit pins separately and rerun both compilers.
The [geometry project](../source/crates/geometry/pyproject.toml) tells uv to rebuild the extension when Rust sources, Cargo files or build settings change.
Run the normal locked build after editing Rust.
To force a reinstall for troubleshooting, use `uv sync --locked --directory source --reinstall-package sebmono-geometry`.

The bundled [Fontra revision](https://github.com/fontra/fontra/tree/c17f2a18473521dc6a20e59eba54595fdc06c537) includes its unmodified source archive, built wheel and [GPLv3 license](../source/vendor/fontra/FONTRA-LICENSE.txt) in [vendor](../source/vendor/fontra/).
To rebuild the interface, unpack that archive and run `SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0+c17f2a1 uv build --wheel` from its extracted root with Node.js and npm available.
Keep the source and wheel together when updating it.

## Publish a GitHub release

Stage the changes you want to ship, including the generated [changelog](../CHANGELOG.md) with a nonempty list under `Unreleased`.
From the repository root, set the next version once and preview the staged files and release updates.

```sh
version=1.1.0
uv run --locked --directory source sebmono release "$version" --dry-run
```

Use three decimal components without a leading `v`, leading zeros or a prerelease suffix.
The major component must fit the OpenType signed 16.16 field (maximum 32767).
The preview checks for conflicts without building, writing files or changing Git.
Add `--publish` to the preview to check the branch and remote tag too.

### Prepare locally

```sh
uv run --locked --directory source sebmono release "$version"
git diff --stat
```

The command builds a snapshot of the Git staging area in a temporary directory.
It updates [project.version](../source/pyproject.toml), refreshes the uv lock without changing dependencies and updates the README heading.
It moves the pending entries to a dated changelog section with downloads and comparison links.
It rebuilds all 80 styles in TTF and WOFF2, verifies metadata, checksums and rendering, and refreshes the comparison pages and [measured baseline](../.agents/skills/sebmono-compare/references/baseline.md).
Review and stage intentional metric or reference changes [before preparation](#review-a-comparison).

After validation, the command replaces the release files locally and leaves the Git index unchanged.
You can repeat the command for the same version without duplicating entries or changing the release date.
If an unstaged edit conflicts with a release file, stage it for inclusion or set it aside before retrying.
Review the changes and run the [quality checks](quality.md) before publishing.

### Publish from main

```sh
uv run --locked --directory source sebmono release "$version" --publish
```

This command repeats preparation and commits the staged work plus the generated release files.
Untracked files and unstaged edits stay local, including edits to partially staged source files.
The CLI checks the committed tree against the verified snapshot, creates an annotated `vMAJOR.MINOR.PATCH` tag and pushes the commit and tag together to `origin`.
If the push fails, inspect the remote before retrying the push with the retained local commit and tag.

The [font workflow](../.github/workflows/release.yml) runs lightweight validation on pushes to `main`.
Only a newly created version tag starts a release build.
The workflow matches the tag to the source version and passes it to the compiler as `SEBMONO_RELEASE_TAG`.
OpenType name IDs 3 and 5 contain the full version, including the patch.
The numeric `head.fontRevision` matches the leading decimal number in name ID 5, as checked by FontBakery.
Use the full version for release ordering because the decimal field alone cannot distinguish patch releases or trailing zeros.
GitHub Actions rebuilds and tests the fonts, verifies the archives and publishes the matching tagged changelog section as release notes.
An existing release or draft blocks publication.
If an upload fails, inspect GitHub Releases for a partial draft before retrying.

| Asset | Contents |
| --- | --- |
| `SebMono-vMAJOR.MINOR.PATCH-TTF.zip` | 80 desktop fonts grouped by family and `OFL.txt` |
| `SebMono-vMAJOR.MINOR.PATCH-WOFF2.zip` | 80 web fonts grouped by family, `seb-mono.css` and `OFL.txt` |
| `SHA256SUMS.txt` | SHA-256 hashes of both ZIP files |

Keep the extracted stylesheet beside the five family folders so its relative URLs resolve.
To verify both downloads, place the three assets together and run `shasum -a 256 -c SHA256SUMS.txt` in that directory.
The local `build/SHA256SUMS.txt` covers the individual font files.

### Live font comparison

The tag build verifies the standalone comparison and uploads the complete `build/site/` directory as its GitHub Pages artifact.
After the release is published, the Pages job checks that its tag still matches the latest release before updating the [live comparison](https://syepes.github.io/SebMono/).
Pushes to `main` and failed releases leave the site unchanged.

Keep the Pages source set to **GitHub Actions** and allow version tags to deploy to the `github-pages` environment.
If deployment fails after publication, rerun the failed Pages job while its artifact is available.

## Licensing and distribution

See the [license guide](../source/LICENSE.md) for the terms that apply to each component.
The Python package includes both the Apache 2.0 engine and the GPLv3 Studio integration.
The standalone Rust geometry crate and its Python wheel use Apache 2.0.
Keep the bundled editor's license and corresponding source with the Studio distribution.

The build reads [OFL.txt](../source/design/OFL.txt) for the copyright notices and license text.
It writes the notices to name ID 0, the full license to ID 13 and the license URL to ID 14 in both TTF and WOFF2.
The manufacturer and designer come from [naming.toml](../source/design/naming.toml).
When notices change, run the [complete build](README.md#build-from-source) and [review the baseline](#review-a-comparison) for expected hash changes.
