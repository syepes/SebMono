"""Generate or check the web stylesheet, comparison pages and font manifest."""

import json
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import quote

from fontTools.ttLib import TTFont

from sebmono.engine import metadata
from sebmono.paths import COMPARISON
from sebmono.engine.extensions import FEATURES
from sebmono.engine.model import CMAP

REFERENCES = (
    "Atkinson Hyperlegible Mono.woff2",
    "Cascadia Code.woff2",
    "Fira Code.woff2",
    "JetBrains Mono.woff2",
    "Monaspace Neon.woff2",
    "IBM Plex Mono.otf",
    "Intel One Mono.otf",
    "Iosevka.woff2",
    "OpenMono ExtraCondensed.woff2",
    "OpenMono.woff2",
    "Victor Mono.otf",
)


def cell_width(font: TTFont) -> float:
    """Compare cell widths in em across fonts with different units per em."""
    zero = font.getBestCmap()[ord("0")]
    advance, _ = font["hmtx"][zero]
    return advance / font["head"].unitsPerEm


def cell_width_key(path: Path) -> tuple[float, str]:
    with TTFont(path, lazy=True) as font:
        return cell_width(font), path.stem


def reference_fonts() -> list[Path]:
    paths = (COMPARISON / "references" / name for name in REFERENCES)
    return sorted(paths, key=cell_width_key)


def face_header(font: TTFont, family: str) -> str:
    style = "italic" if font["OS/2"].fsSelection & 1 else "normal"
    weight = font["OS/2"].usWeightClass
    return (
        f'@font-face {{ font-family: "{family}"; font-style: {style}; '
        f'font-weight: {weight}; font-display: swap; src: url("'
    )


def embedded_rule(path: Path, header: str) -> bytes:
    prefix = f"{header}data:font/{path.suffix[1:]};base64,"
    return prefix.encode() + b64encode(path.read_bytes()) + b'"); }'


def family_files(key: str, form: str) -> list[Path]:
    directory = Path(form) / metadata.family_name(key)
    return [
        directory / f"{key}-{style}.{form.lower()}" for style in sorted(metadata.STYLES)
    ]


def release_files(root: Path, form: str) -> list[Path]:
    expected = {
        root / path for key in metadata.FAMILIES for path in family_files(key, form)
    }
    actual = set((root / form).rglob(f"*.{form.lower()}"))
    if actual != expected:
        raise ValueError(
            f"{form} missing {sorted(expected - actual)}, unexpected {sorted(actual - expected)}"
        )
    return sorted(actual)


def artifacts(project: Path, *, existing: Path | None = None) -> dict[Path, bytes]:
    """Read staged fonts first, falling back to verified unchanged release files."""
    root = project / "build"

    def resolve(path: Path) -> Path:
        if existing is None or path.is_file():
            return path
        return existing / path.relative_to(project)

    def inputs(form: str) -> list[Path]:
        if existing is None:
            return release_files(root, form)
        return sorted(
            root / p for key in metadata.FAMILIES for p in family_files(key, form)
        )

    desktop = inputs("TTF")
    fonts = inputs("WOFF2")
    menu = [
        {
            "name": metadata.family_name(pair["Standard"]),
            **{edition: metadata.FAMILIES[key] for edition, key in pair.items()},
        }
        for _, pair in sorted(metadata.family_pairs().items())
    ]
    versions = set()
    for path in desktop:
        with TTFont(resolve(path), lazy=True) as font:
            versions.add(font["name"].getDebugName(5))
    if versions != {f"Version {metadata.VERSION}"}:
        raise ValueError(f"Expected version {metadata.VERSION}, found {versions}")

    css, faces, online = [], [], []
    site = root / "site"
    files = {}
    stats = {}

    def add_font(path, header):
        blob = path.read_bytes()
        files[site / "fonts" / path.name] = blob
        version = sha256(blob).hexdigest()[:16]
        online.append(f'{header}fonts/{quote(path.name)}?v={version}"); }}')
        faces.append(embedded_rule(path, header))

    for family, (cell, _) in metadata.SIZES.items():
        stats["SebMono " + family] = [cell / 1000, metadata.X_HEIGHT / 1000]

    for path in fonts:
        actual = resolve(path)
        with TTFont(actual, lazy=True) as font:
            key = path.stem.split("-")[0]
            header = face_header(font, metadata.FAMILIES[key])
        url = quote(path.relative_to(root / "WOFF2").as_posix())
        css.append(f'{header}{url}"); }}')
        add_font(actual, header)

    references = []
    for path in reference_fonts():
        with TTFont(path, lazy=True) as font:
            name = path.stem
            cmap = font.getBestCmap()
            if (
                "fvar" in font
                or font["OS/2"].usWeightClass != 400
                or font["OS/2"].fsSelection & 1
            ):
                raise ValueError(f"{name}: expected static upright Regular")
            if not all(cp in cmap for cp in range(32, 127)):
                raise ValueError(f"{name}: missing ASCII")
            add_font(path, face_header(font, "Ref " + name))
            references.append(name)
            stats[name] = [
                cell_width(font),
                getattr(font["OS/2"], "sxHeight", 0) / font["head"].unitsPerEm,
                sorted(cmap),
            ]
    credits = (COMPARISON / "credits.txt").read_text() + resolve(
        root / "OFL.txt"
    ).read_text()
    for license in sorted((COMPARISON / "licenses").glob("*.txt")):
        credits += "\n\n" + license.stem + "\n" + license.read_text()
    page = (COMPARISON / "template.html").read_text()
    for token, filename in (
        ("GRID", "grid.html"),
        ("APP", "app.js"),
        ("CSS", "style.css"),
    ):
        if "@" + token + "@" in page:
            page = page.replace("@" + token + "@", (COMPARISON / filename).read_text())
    page = page.replace("@LICENSE@", escape(credits)).replace(
        "@VERSION@", escape(metadata.VERSION)
    )
    for token, data in {
        "FAMILIES": menu,
        "REFERENCES": references,
        "STATS": stats,
        "FEATURES": FEATURES,
        "GLYPHS": {v: k for k, v in CMAP.items()},
    }.items():
        page = page.replace(
            "__" + token + "__",
            json.dumps(data, separators=(",", ":")).replace("<", "\\u003c"),
        )
    files[site / "index.html"] = page.replace("@FACES@", "\n".join(online)).encode()
    # Keep the large base64 payload as bytes rather than widening it to Unicode.
    before, after = page.encode().split(b"@FACES@")
    manifest = "".join(
        f"{sha256(resolve(p).read_bytes()).hexdigest()}  {p.relative_to(root).as_posix()}\n"
        for p in desktop + fonts
    )
    return {
        **files,
        root / "WOFF2/seb-mono.css": ("\n".join(css) + "\n").encode(),
        project / "Compare.html": b"".join([before, b"\n".join(faces), after]),
        root / "SHA256SUMS.txt": manifest.encode(),
    }


def verify_artifacts(root: Path) -> None:
    outputs = artifacts(root)
    stale = [
        str(p)
        for p, data in outputs.items()
        if not p.is_file() or p.read_bytes() != data
    ]
    if stale:
        raise ValueError("Missing or stale files: " + ", ".join(stale))
    print("Verified stylesheet, comparison pages and font checksums.")
