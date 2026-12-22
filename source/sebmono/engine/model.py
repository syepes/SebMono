"""One coordinate model for the compiler and the editor."""

import gzip
import json
import multiprocessing
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

from sebmono.engine import extensions, geometry, metadata, optical
from sebmono.paths import DESIGN

WEIGHTS = metadata.WEIGHTS
CMAP = json.loads((DESIGN / "unicode.json").read_text())
CMAP.update(extensions.SYMBOLS)
EDITS = DESIGN / "edits.json"


def read_edits():
    return json.loads(EDITS.read_text()) if EDITS.exists() else []


def digest(obj):
    return sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


@dataclass(frozen=True)
class Face:
    family: str
    style: str = "Regular"
    code: bool = False

    def __post_init__(self):
        if self.family not in metadata.SIZES or self.style not in metadata.STYLES:
            raise ValueError("Unknown face")

    @property
    def weight(self):
        return WEIGHTS[self.style.removesuffix("Italic") or "Regular"]

    @property
    def frame(self):
        return self.family + ("Italic" if self.style.endswith("Italic") else "Upright")

    @property
    def stem(self):
        return (
            "SebMono" + self.family + ("Code" if self.code else "") + "-" + self.style
        )

    @property
    def width(self):
        return metadata.SIZES[self.family][0]

    def path(self, fmt):
        return Path(
            "build", fmt, "SebMono " + self.family, self.stem + "." + fmt.lower()
        )


FACES = {
    f.stem: f
    for family in metadata.SIZES
    for style in sorted(metadata.STYLES)
    for f in (Face(family, style), Face(family, style, True))
}


@lru_cache(maxsize=20 if multiprocessing.current_process().name == "MainProcess" else 2)
def load(section, frame):
    with gzip.open(DESIGN / section / (frame + ".json.gz")) as file:
        return json.load(file)


class Model:
    def __init__(self, face, edits=None, params=None):
        self.face = face
        self.meta = load("inventory", face.frame)[face.stem]
        self.order = self.meta["order"] + list(extensions.EXTRA)
        self.masters = load("masters", face.frame)
        self.params = params or json.loads((DESIGN / "parameters.json").read_text())
        self.settings = self.params["shared"] | self.params["families"].get(
            face.family, {}
        )
        self.edits = {}
        for edit in read_edits() if edits is None else edits:
            if face.stem in edit["targets"]:
                self.edits.setdefault(edit["glyph"], []).append(
                    edit["targets"][face.stem]
                )

    def glyph(self, name, weight=None):
        face = self.face
        w = face.weight if weight is None else weight
        if name in extensions.EXTRA:
            width, pattern, coords = extensions.outline(self, name, w)
        else:
            width, pattern, coords = self.master(name, w)
        return self.adjust(name, width, pattern, coords)

    def master(self, name, w):
        branch = geometry.topology(self.masters[name], w)
        advance, pattern = branch[:2]
        width = advance * self.face.width
        coords = geometry.coordinates(branch, w)
        coords = optical.refine(
            name, width, pattern, coords, self.settings["strokeReduction"], w
        )
        if name == "l":
            pattern, coords = optical.add_flag(pattern, coords, width)
        return width, pattern, coords

    def adjust(self, name, width, pattern, coords):
        local = self.params["glyphs"].get(name, {})
        coords = geometry.apply(
            name, width, pattern, coords, self.settings | local, local
        )
        for change in self.edits.get(name, []):
            if digest([pattern, coords]) != change["base"]:
                raise ValueError(f"{self.face.stem}/{name}: edit needs rebasing")
            coords = [a + b for a, b in zip(coords, change["delta"], strict=True)]
        return width, pattern, coords
