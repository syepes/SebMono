"""Define desktop families, style labels and versioned naming records."""

import os
import tomllib

from sebmono.engine.version import font_version
from sebmono.paths import DESIGN

VERSION = font_version(os.environ.get("SEBMONO_RELEASE_TAG"))
X_HEIGHT = 546
CAP_HEIGHT = 695
SIZES = {
    "Nano": (416, 1200),
    "Micro": (430, 1200),
    "Slim": (475, 1200),
    "Compact": (495, 1220),
    "Comfortable": (515, 1250),
}
WEIGHTS = {"Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}
STYLES = set(WEIGHTS) | {
    "Italic" if weight == "Regular" else weight + "Italic" for weight in WEIGHTS
}
OFL = (DESIGN / "OFL.txt").read_text(encoding="utf-8")
NAMING = tomllib.loads((DESIGN / "naming.toml").read_text())
NAMING.update(
    copyright=OFL.split("\n\n", 1)[0],
    license=OFL,
    license_url="https://openfontlicense.org/",
)
CREDITS = {
    0: "copyright",
    8: "manufacturer",
    9: "designer",
    10: "description",
    13: "license",
    14: "license_url",
}
major, minor, patch = map(int, VERSION.split("."))
REVISION = major + (minor * 100 + patch) / 10000


def family_pairs():
    return {
        metrics: {"Standard": "SebMono" + width, "Code": "SebMono" + width + "Code"}
        for width, metrics in SIZES.items()
    }


FAMILIES = {
    key: "SebMono " + width + (" Code" if edition == "Code" else "")
    for width, metrics in SIZES.items()
    for edition, key in family_pairs()[metrics].items()
}


def family_name(key):
    return FAMILIES[key].removesuffix(" Code")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def style_label(style):
    return (
        style.removesuffix("Italic") + " Italic"
        if style.endswith("Italic") and style != "Italic"
        else style
    )


def name_face(font, family, style, code):
    """Link legacy four-style groups while exposing 16 typographic styles."""
    label = style_label(style)
    preferred = label + (" Code" if code else "")
    edition = family + (" Code" if code else "")
    weight = style.removesuffix("Italic")
    legacy = edition + (" " + weight if weight in {"Medium", "SemiBold"} else "")
    full = f"{family} {preferred}"
    names = {
        **{number: NAMING[field] for number, field in CREDITS.items()},
        1: legacy,
        5: f"Version {VERSION}",
        3: f"{full} {VERSION}",
        4: full,
        6: edition.replace(" ", "") + "-" + style,
        16: family,
        17: preferred,
    }
    # Code is an attribute beyond weight, width and slope (WWS).
    if code:
        names.update({21: edition, 22: label})
        font["OS/2"].fsSelection &= ~(1 << 8)
    else:
        font["name"].removeNames(nameID=21)
        font["name"].removeNames(nameID=22)
        font["OS/2"].fsSelection |= 1 << 8
    for record in font["name"].names:
        if record.nameID in names:
            record.string = names[record.nameID].encode(record.getEncoding())
