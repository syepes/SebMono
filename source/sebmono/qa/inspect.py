"""Read a SebMono master and optionally compare its installed-size metrics with a TTF."""

import uharfbuzz as hb
from fontTools.ttLib import TTFont

from sebmono.engine.geometry import topology
from sebmono.engine.model import CMAP, Model
from sebmono.qa import shaping


def describe(face, query, root, sample):
    model = Model(face)
    if len(query) == 1:
        name = next((key for key, cp in CMAP.items() if cp == ord(query)), query)
    else:
        name = query
    if name not in model.order:
        raise ValueError(f"{query!r} is absent from {face.stem}")
    advance, pattern, coords = model.glyph(name)
    branch = (
        topology(model.masters[name], face.weight) if name in model.masters else None
    )
    result = {
        "face": face.stem,
        "frame": face.frame,
        "weight": face.weight,
        "glyph": name,
        "unicode": f"U+{CMAP[name]:04X}" if name in CMAP else None,
        "advance": advance,
        "cell": face.width,
        "branch_weights": list(branch[3]) if branch else [face.weight],
        "points": len(coords) // 2 if isinstance(pattern, str) else 0,
        "components": pattern if isinstance(pattern, list) else [],
        "settings": model.settings | model.params["glyphs"].get(name, {}),
        "saved_edits": len(model.edits.get(name, [])),
    }
    file = root / face.path("TTF")
    if file.is_file():
        with TTFont(file, lazy=True) as font:
            result["compiled"] = {
                "file": str(file),
                "family": font["name"].getDebugName(16),
                "style": font["name"].getDebugName(17),
                "version": font["name"].getDebugName(5),
                "metrics": font["hmtx"][name],
            }
        if sample:
            engine = hb.Font(hb.Face(file.read_bytes()))
            result["shaping"] = {
                mode: shaping.shape(engine, sample, mode == "on")
                for mode in ("off", "on")
            }
    elif sample:
        raise ValueError(f"Build {file} before checking shaping")
    return result
