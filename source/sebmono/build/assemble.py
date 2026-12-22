"""Generate or check the web stylesheet, offline specimen and font manifest."""

import json
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import quote

from fontTools.ttLib import TTFont

from sebmono.engine import metadata
from sebmono.paths import COMPARISON

REFERENCES = (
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

    css, faces = [], []
    for path in fonts:
        actual = resolve(path)
        with TTFont(actual, lazy=True) as font:
            key = path.stem.split("-")[0]
            header = face_header(font, metadata.FAMILIES[key])
        url = quote(path.relative_to(root / "WOFF2").as_posix())
        css.append(f'{header}{url}"); }}')
        faces.append(embedded_rule(actual, header))

    references = []
    for filename in REFERENCES:
        path = COMPARISON / "references" / filename
        with TTFont(path, lazy=True) as font:
            header = face_header(font, "Ref " + path.stem)
            references.append(
                (cell_width(font), path.stem, embedded_rule(path, header))
            )
    references.sort()
    faces.extend(rule for _, _, rule in references)
    credits = (COMPARISON / "credits.txt").read_text() + resolve(
        root / "OFL.txt"
    ).read_text()
    page = (COMPARISON / "template.html").read_text()
    page = page.replace("@GRID@", (COMPARISON / "grid.html").read_text())
    page = page.replace("@LICENSE@", escape(credits)).replace(
        "@VERSION@", escape(metadata.VERSION)
    )
    page = page.replace("@FAMILIES@", json.dumps(menu))
    page = page.replace("@REFERENCES@", json.dumps([name for _, name, _ in references]))
    # Keep the large base64 payload as bytes rather than widening it to Unicode.
    before, after = page.encode().split(b"@FACES@")
    manifest = "".join(
        f"{sha256(resolve(p).read_bytes()).hexdigest()}  {p.relative_to(root).as_posix()}\n"
        for p in desktop + fonts
    )
    return {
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
    print("Verified stylesheet, offline specimen and font checksums.")
