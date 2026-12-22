"""Validate a Git tag and optionally package a verified SebMono build."""

import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from sebmono.changelog import release_notes
from sebmono.engine.version import font_version
from sebmono.paths import ROOT


def package(build: Path, output: Path, tag: str, fonts: dict[str, list[Path]]) -> None:
    output.mkdir(parents=True, exist_ok=True)
    license_text = (build / "OFL.txt").read_bytes()
    checksums = []
    for form in ("TTF", "WOFF2"):
        path = output / f"SebMono-{tag}-{form}.zip"
        with ZipFile(path, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("OFL.txt", license_text)
            if form == "WOFF2":
                archive.write(build / form / "seb-mono.css", "seb-mono.css")
            for font in fonts[form]:
                archive.write(font, font.relative_to(build / form))
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        checksums.append(f"{digest}  {path.name}\n")
    (output / "SHA256SUMS.txt").write_text("".join(checksums), encoding="ascii")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag")
    parser.add_argument("--output", type=Path, help="Write the ZIPs and checksums here")
    parser.add_argument(
        "--notes", type=Path, help="Write the tagged changelog section here"
    )
    args = parser.parse_args()
    try:
        version = font_version(args.tag)
        if args.notes:
            notes = release_notes(
                (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), version
            )
            args.notes.parent.mkdir(parents=True, exist_ok=True)
            args.notes.write_text(notes, encoding="utf-8")
    except (ValueError, OSError) as error:
        parser.error(str(error))

    if args.output:
        # Keep tag validation independent of the font build dependencies.
        from sebmono.build.assemble import release_files

        build = ROOT / "build"
        fonts = {form: release_files(build, form) for form in ("TTF", "WOFF2")}
        package(build, args.output, args.tag, fonts)


if __name__ == "__main__":
    main()
