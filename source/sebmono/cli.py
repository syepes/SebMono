"""Build, install, edit and check SebMono from the source checkout."""

import argparse
import json
from pathlib import Path

from sebmono.engine import metadata
from sebmono.engine.model import FACES
from sebmono.paths import CACHE, ROOT


def selection(parser):
    parser.add_argument("--family", choices=metadata.SIZES)
    parser.add_argument("--style", choices=sorted(metadata.STYLES))
    parser.add_argument("--edition", choices=["Standard", "Code"])


def parser():
    cli = argparse.ArgumentParser(prog="sebmono", description=__doc__)
    cli.add_argument(
        "--version", action="version", version=f"SebMono {metadata.VERSION}"
    )
    commands = cli.add_subparsers(dest="command", required=True)

    build = commands.add_parser("build", help="Compile and publish the selected fonts")
    selection(build)
    build.add_argument("--compiler", choices=["direct", "fontc"], default="direct")
    build.add_argument(
        "--out",
        type=Path,
        help="Output root (default project root for direct, .cache/fontc for fontc)",
    )
    build.add_argument("--jobs", type=int, help="Maximum concurrent compiler processes")
    build.add_argument(
        "--clean", action="store_true", help="Rebuild selected faces even if unchanged"
    )

    release = commands.add_parser(
        "release",
        help="Prepare a verified release from staged files",
        allow_abbrev=False,
    )
    release.add_argument("version", metavar="MAJOR.MINOR.PATCH")
    release.add_argument(
        "--dry-run", action="store_true", help="Preview without writing files"
    )
    release.add_argument(
        "--publish",
        action="store_true",
        help="Commit, tag and push to origin/main after verification",
    )

    install = commands.add_parser(
        "install",
        help="Install desktop fonts on macOS, Linux or Windows",
        allow_abbrev=False,
    )
    install.set_defaults(build_args=build.parse_args([]))
    install.add_argument(
        "--system",
        action="store_true",
        help="Install for all users (requires administrator access)",
    )
    install.add_argument(
        "--update",
        action="store_true",
        help="Replace changed SebMono fonts in the selected scope",
    )

    install.add_argument(
        "--from-release",
        action="store_true",
        help="Verify and install the latest public TTF archive",
    )
    uninstall = commands.add_parser(
        "uninstall", help="Remove unchanged, managed fonts", allow_abbrev=False
    )
    uninstall.add_argument("--system", action="store_true")
    listing = commands.add_parser("list", help="List installed fonts in both scopes")
    doctor = commands.add_parser(
        "doctor", help="Inspect font selection, shaping and fallback"
    )
    doctor.add_argument("--terminal", choices=["wezterm"])
    doctor.add_argument("--text", default="0O1Il -> => && │█   ")
    for command in (install, uninstall, listing, doctor):
        selection(command)
        if command in (install, uninstall):
            command.add_argument("--dry-run", action="store_true")
        else:
            command.add_argument("--json", action="store_true")
    export = commands.add_parser(
        "export", help="Write editable UFO and designspace files"
    )
    selection(export)
    export.add_argument(
        "--out", type=Path, required=True, help="Destination for new UFOs"
    )

    studio = commands.add_parser("studio", help="Launch the local Design Studio")
    studio.add_argument("--port", type=int, default=8790)

    verify = commands.add_parser("verify", help="Check a complete release or one face")
    verify.add_argument(
        "root", nargs="?", type=Path, default=ROOT, help="Directory containing build/"
    )
    verify.add_argument("--face", choices=FACES, metavar="POSTSCRIPT_NAME")
    verify.add_argument(
        "--against", type=Path, help="Compare layout with an original build"
    )
    verify.add_argument(
        "--terminal", action="store_true", help="Also test rendering with WezTerm"
    )

    inspect = commands.add_parser(
        "inspect", help="Inspect a glyph and optional shaping sample"
    )
    inspect.add_argument("face", choices=FACES, metavar="POSTSCRIPT_NAME")
    inspect.add_argument("glyph", help="One character or production glyph name")
    inspect.add_argument("--root", type=Path, default=ROOT)
    inspect.add_argument("--text", help="Compare HarfBuzz feature settings")

    compare = commands.add_parser(
        "compare", help="Measure the regular faces and reference fonts"
    )
    compare.add_argument("--root", type=Path, default=ROOT)
    compare.add_argument(
        "--check", action="store_true", help="Fail if the measured baseline changes"
    )
    compare.add_argument(
        "extra", nargs="*", type=Path, help="Additional static regular fonts"
    )

    audit = commands.add_parser("audit", help="Compare outlines with a reference build")
    audit.add_argument("reference", type=Path)
    audit.add_argument("--out", type=Path, default=ROOT, help="Candidate root")
    audit.add_argument("--jobs", type=int, default=3)
    audit.add_argument("--face", choices=FACES, metavar="POSTSCRIPT_NAME")

    proof = commands.add_parser(
        "proof", help="Render a side-by-side comparison at small sizes"
    )
    proof.add_argument("reference", type=Path)
    proof.add_argument("--out", type=Path, default=ROOT, help="Candidate root")
    proof.add_argument("--style", choices=sorted(metadata.STYLES), default="Regular")
    proof.add_argument("--code", action="store_true")
    proof.add_argument("--save", type=Path, default=CACHE / "proof.png")
    return cli


def dispatch(args):
    match args.command:
        case "build" | "export":
            from sebmono.build import pipeline

            if args.command == "build":
                pipeline.run(args)
            else:
                pipeline.export_sources(args)
        case "release":
            from sebmono.prepare import prepare

            prepare(ROOT, args.version, dry_run=args.dry_run, publish=args.publish)
        case "install":
            from sebmono.install import install

            install(args)
        case "uninstall":
            from sebmono.install import uninstall

            uninstall(args)
        case "list" | "doctor":
            from sebmono.qa.doctor import report

            report(args)
        case "studio":
            from sebmono.studio.server import serve

            serve(args.port)
        case "verify":
            from sebmono.qa.verify import verify

            verify(args.root, args.face)
            if args.against:
                from sebmono.qa import density

                faces = [FACES[args.face]] if args.face else FACES.values()
                density.check(args.against, args.root, faces)
            if args.terminal:
                from sebmono.qa import terminal

                terminal.verify(args.root, args.face)
        case "inspect":
            from sebmono.qa.inspect import describe

            result = describe(FACES[args.face], args.glyph, args.root, args.text)
            print(json.dumps(result, indent=2))
        case "compare":
            from sebmono.qa import compare

            compare.run(args)
        case "audit":
            from sebmono.qa import audit

            audit.run(args)
        case "proof":
            from sebmono.qa import proof

            proof.render(args.reference, args.out, args.style, args.code, args.save)


def main(argv=None):
    cli = parser()
    args = cli.parse_args(argv)
    try:
        dispatch(args)
    except (ValueError, KeyError, OSError) as exc:
        cli.error(str(exc))
