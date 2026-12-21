#!/usr/bin/env python3
"""Check an existing SebMono output directory without rebuilding or writing files."""

import argparse
import subprocess
import sys
import tomllib
from datetime import date
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "source"))
import assemble  # noqa: E402
import finish  # noqa: E402


def verify(root: Path) -> None:
    parameters = finish.SOURCE / "engine/params/parameters.toml"
    naming = tomllib.loads(parameters.read_text())["iosevka"]["naming"]
    credits = {0: "copyright", 8: "manufacturer", 9: "designer", 10: "description"}
    year = str(date.today().year)
    expected_names = {
        field: naming[field]
        .replace(year + "-{{currentYear}}", year)
        .replace("{{currentYear}}", year)
        for field in credits.values()
    }
    for form in ("TTF", "WOFF2"):
        assemble.release_files(root / "build", form)
    grids = {
        key: (metrics, edition == "Code")
        for metrics, pair in finish.family_pairs().items()
        for edition, key in pair.items()
    }
    reference_cmap = None
    menus = {"TTF": set(), "WOFF2": set()}
    for key, plan in finish.PLANS.items():
        family = finish.family_name(key)
        version = plan["namingOverride"]["version"]
        major, minor, patch = map(int, version.split("."))
        revision = major + (minor * 100 + patch) / 10000
        metrics, code = grids[key]
        for style in sorted(finish.STYLES):
            weight = plan["weights"][style.removesuffix("Italic") or "Regular"]["menu"]
            for form in ("TTF", "WOFF2"):
                path = root / "build" / form / family / f"{key}-{style}.{form.lower()}"
                finish.check(path, family, *metrics, code)
                with TTFont(path, lazy=True) as font:
                    os2 = font["OS/2"]
                    names = font["name"]
                    label = finish.style_label(style) + (" Code" if code else "")
                    expected = {
                        16: family,
                        17: label,
                        4: f"{family} {label}",
                        6: path.stem,
                        21: plan["family"] if code else None,
                        22: finish.style_label(style) if code else None,
                    }
                    for name_id, value in expected.items():
                        values = {
                            entry.toUnicode()
                            for entry in names.names
                            if entry.nameID == name_id
                        }
                        finish.require(
                            values == ({value} if value is not None else set()),
                            f"Unexpected name ID {name_id} in {path}",
                        )
                    finish.require(
                        bool(os2.fsSelection & (1 << 8)) == (not code),
                        f"Unexpected WWS flag in {path}",
                    )
                    menus[form].add((family, label))
                    for name_id, field in credits.items():
                        values = {
                            entry.toUnicode()
                            for entry in font["name"].names
                            if entry.nameID == name_id
                        }
                        finish.require(
                            values == {expected_names[field]},
                            f"Unexpected {field} in {path}",
                        )
                    finish.require(
                        font["name"].getDebugName(5) == f"Version {version}"
                        and font["name"].getDebugName(3).endswith(f" {version}")
                        and abs(font["head"].fontRevision - revision) <= 1 / 65536,
                        f"Unexpected version in {path}",
                    )
                    finish.require(
                        os2.usWeightClass == weight
                        and bool(os2.fsSelection & 1) == style.endswith("Italic"),
                        f"Unexpected weight or slope in {path}",
                    )
                    cmap = set(font.getBestCmap())
                    if reference_cmap is None:
                        reference_cmap = cmap
                    finish.require(
                        cmap == reference_cmap, f"Coverage differs for {path}"
                    )
        print(
            f"PASS {plan['family']} ({len(finish.STYLES)} styles in both formats)",
            flush=True,
        )

    finish.require(
        menus["TTF"] == menus["WOFF2"] and len(menus["TTF"]) == 80,
        "Expected 80 distinct matching menu entries",
    )
    subprocess.run(
        [sys.executable, "-B", ROOT / "source/assemble.py", root, "--check"], check=True
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root",
        nargs="?",
        type=Path,
        default=ROOT,
        help="directory containing build and Compare.html",
    )
    try:
        verify(parser.parse_args().root)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
