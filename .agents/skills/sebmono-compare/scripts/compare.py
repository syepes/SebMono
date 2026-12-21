#!/usr/bin/env python3
"""Measure the regular SebMono faces and the local comparison fonts."""

import argparse
import difflib
import sys
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont, TTLibError

SKILL = Path(__file__).resolve().parents[1]
ROOT = SKILL.parents[2]
BASELINE = SKILL / "references/baseline.md"
sys.path.insert(0, str(ROOT / "source"))
import assemble  # noqa: E402
import finish  # noqa: E402

PROBE = "ÀÉçÿñ e\u0301 10⁻³ │└─┐█▂✓→"


def operator_counts(face: hb.Font, advance: int) -> tuple[int, int]:
    changed = aligned = 0
    for op in finish.OPERATORS:
        off, on = (finish.shape(face, op, enabled) for enabled in (False, True))
        changed += [g[0] for g in off] != [g[0] for g in on]
        aligned += all(
            len(run) == len(op)
            and all(
                gid and i == cluster and width == advance
                for i, (gid, cluster, width) in enumerate(run)
            )
            for run in (off, on)
        )
    return changed, aligned


def measure(path: Path) -> tuple[str, str, str]:
    data = path.read_bytes()
    with TTFont(BytesIO(data), recalcTimestamp=False) as font:
        name = font["name"]
        family = name.getBestFullName() or path.stem
        version = (name.getDebugName(5) or "n/a").split(";")[0].removeprefix("Version ")
        os2 = font["OS/2"]
        if "fvar" in font or os2.usWeightClass != 400 or os2.fsSelection & 1:
            raise ValueError(f"{path}: use a static upright 400 instance")
        cmap = font.getBestCmap()
        ascii_codes = range(32, 127)
        if not cmap or not set(ascii_codes).issubset(cmap):
            raise ValueError(f"{path}: missing printable ASCII")
        advances = {font["hmtx"][cmap[cp]][0] for cp in ascii_codes}
        if len(advances) != 1 or 0 in advances:
            raise ValueError(
                f"{path}: printable ASCII does not share one positive advance"
            )
        cell = advances.pop()
        upm = font["head"].unitsPerEm
        hhea = font["hhea"]
        leading = hhea.ascent - hhea.descent + hhea.lineGap
        x = getattr(os2, "sxHeight", 0)
        cap = getattr(os2, "sCapHeight", 0)
        missing = " ".join(f"U+{ord(ch):04X}" for ch in PROBE if ord(ch) not in cmap)
        raw = data
        if font.flavor:
            font.flavor = None
            stream = BytesIO()
            font.save(stream)
            raw = stream.getvalue()
    changed, aligned = operator_counts(hb.Font(hb.Face(raw)), cell)
    cols14 = 960 * upm // (14 * cell)
    cols16 = 960 * upm // (16 * cell)
    matched = 960 * 100 * x // (832 * cell) if x else "n/a"
    x_px = f"{16 * x / upm:.2f}" if x else "n/a"
    density = (
        f"| {family} | {cell / upm:.4f} | {16 * cell / upm:.3f} | {x_px} | "
        f"{cols14} | {cols16} | {matched} |"
    )
    metrics = (
        f"| {family} | {version} | {upm} | {cell} | {x or 'n/a'} | {cap or 'n/a'} | "
        f"{leading} | {len(cmap):,} | {changed} | {aligned} | {missing or 'none'} |"
    )
    return density, metrics, f"{sha256(data).hexdigest()}  {path.name}"


def report(root: Path, extra: list[Path]) -> str:
    fonts = sorted(
        (root / "build/TTF").glob("*/*-Regular.ttf"), key=assemble.cell_width_key
    )
    if not fonts:
        raise ValueError(f"No regular faces under {root / 'build/TTF'}")
    refs = assemble.reference_fonts()
    density, metrics, hashes = zip(*(measure(p) for p in [*fonts, *refs, *extra]))
    return "\n".join(
        [
            "# SebMono comparison baseline",
            "",
            "The comparison uses regular upright faces at weight 400 in a 960 px text area with no tracking or padding.",
            "The first two column counts use a fixed font size.",
            "The last column resizes each face to an 8.32 px x-height, matching SebMono at 16 px.",
            "These are geometry estimates before pixel rounding, terminal settings or fallback.",
            "",
            "| Face | Cell (em) | Cell at 16 px | x at 16 px | Cols at 14 px | Cols at 16 px | Cols at equal x-height |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
            *density,
            "",
            "## Font metrics and operator behavior",
            "",
            "UPM means units per em.",
            "Cell is the shared advance of printable ASCII including space.",
            "The x and cap heights come from OS/2, and line is hhea ascent minus descent plus line gap.",
            "All four metrics are in each font's own units.",
            "Mapped counts Unicode code points in the preferred cmap.",
            "",
            "HarfBuzz shapes each operator separately with calt, liga and clig switched off and then on.",
            "Changed counts operators whose glyph IDs differ.",
            "Aligned counts operators that keep one nonmissing glyph, cluster and cell per character in both runs.",
            "Missing lists unmapped code points in the accent and terminal probe.",
            "",
            "~~~text",
            " ".join(finish.OPERATORS),
            PROBE,
            "~~~",
            "",
            "| Face | Version | UPM | Cell | x | Cap | Line | Mapped | Changed | Aligned | Missing |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
            *metrics,
            "",
            "## Input files",
            "",
            "SHA-256 identifies the exact desktop faces and compiled reference samples used for this run.",
            "Regenerate with the comparison skill after an intentional baseline change.",
            "",
            "~~~text",
            *hashes,
            "~~~",
            "",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=ROOT,
        help="directory containing a candidate build/TTF tree",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="show baseline differences and exit 1 if changed",
    )
    parser.add_argument(
        "extra", nargs="*", type=Path, help="additional static regular fonts"
    )
    args = parser.parse_args()
    try:
        current = report(args.root, args.extra)
    except (OSError, ValueError, TTLibError) as error:
        raise SystemExit(str(error)) from error
    if not args.check:
        sys.stdout.write(current)
        return
    baseline = BASELINE.read_text()
    if current != baseline:
        sys.stdout.writelines(
            difflib.unified_diff(
                baseline.splitlines(True),
                current.splitlines(True),
                "baseline.md",
                "measured.md",
            )
        )
        raise SystemExit(1)
    print("Measurements and font hashes match the baseline.")


if __name__ == "__main__":
    main()
