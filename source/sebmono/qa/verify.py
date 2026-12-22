"""Check an existing SebMono output directory without rebuilding or writing files."""

from pathlib import Path

from fontTools.ttLib import TTFont

from sebmono.build import assemble
from sebmono.engine import metadata
from sebmono.engine.model import CMAP
from sebmono.paths import DESIGN
from sebmono.qa import shaping


def verify(root: Path, stem: str | None = None) -> None:
    expected_cmap = {cp: n for n, cp in CMAP.items()}
    if not stem:
        metadata.require(
            (root / "build/OFL.txt").read_bytes() == (DESIGN / "OFL.txt").read_bytes(),
            "Release license differs from the design license",
        )
        for form in ("TTF", "WOFF2"):
            assemble.release_files(root / "build", form)
    grids = {
        key: (metrics, edition == "Code")
        for metrics, pair in metadata.family_pairs().items()
        for edition, key in pair.items()
    }
    menus = {"TTF": set(), "WOFF2": set()}
    for key, edition in metadata.FAMILIES.items():
        family = metadata.family_name(key)
        version = metadata.VERSION
        revision = metadata.REVISION
        metrics, code = grids[key]
        styles = [
            style
            for style in sorted(metadata.STYLES)
            if not stem or stem == f"{key}-{style}"
        ]
        if not styles:
            continue
        for style in styles:
            weight = metadata.WEIGHTS[style.removesuffix("Italic") or "Regular"]
            for form in ("TTF", "WOFF2"):
                path = root / "build" / form / family / f"{key}-{style}.{form.lower()}"
                shaping.check(path, family, *metrics, code)
                with TTFont(path, lazy=True) as font:
                    os2 = font["OS/2"]
                    names = font["name"]
                    label = metadata.style_label(style) + (" Code" if code else "")
                    expected = {
                        16: family,
                        17: label,
                        4: f"{family} {label}",
                        6: path.stem,
                        21: edition if code else None,
                        22: metadata.style_label(style) if code else None,
                    }
                    for name_id, value in expected.items():
                        values = {
                            entry.toUnicode()
                            for entry in names.names
                            if entry.nameID == name_id
                        }
                        metadata.require(
                            values == ({value} if value is not None else set()),
                            f"Unexpected name ID {name_id} in {path}",
                        )
                    metadata.require(
                        bool(os2.fsSelection & (1 << 8)) == (not code),
                        f"Unexpected WWS flag in {path}",
                    )
                    menus[form].add((family, label))
                    for name_id, field in metadata.CREDITS.items():
                        values = {
                            entry.toUnicode()
                            for entry in font["name"].names
                            if entry.nameID == name_id
                        }
                        metadata.require(
                            values == {metadata.NAMING[field]},
                            f"Unexpected {field} in {path}",
                        )
                    metadata.require(
                        font["name"].getDebugName(5) == f"Version {version}"
                        and font["name"].getDebugName(3).endswith(f" {version}")
                        and abs(font["head"].fontRevision - revision) <= 1 / 65536,
                        f"Unexpected version in {path}",
                    )
                    metadata.require(
                        os2.usWeightClass == weight
                        and bool(os2.fsSelection & 1) == style.endswith("Italic"),
                        f"Unexpected weight or slope in {path}",
                    )
                    metadata.require(
                        font.getBestCmap() == expected_cmap,
                        f"Coverage differs for {path}",
                    )
        if stem:
            print(f"PASS {stem} in TTF and WOFF2")
            return
        print(
            f"PASS {edition} ({len(metadata.STYLES)} styles in both formats)",
            flush=True,
        )

    metadata.require(
        menus["TTF"] == menus["WOFF2"] and len(menus["TTF"]) == 80,
        "Expected 80 distinct matching menu entries",
    )
    assemble.verify_artifacts(root)
