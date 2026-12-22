"""Compile each face directly or through fontc and finish both output formats."""

import gzip
import os
import subprocess
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from fontTools.ttLib import TTFont

from sebmono.engine import features, metadata
from sebmono.engine.model import CMAP, Model
from sebmono.engine.ufo import export
from sebmono.paths import DESIGN
from sebmono.qa import shaping


def compile_face(face, stage, edits=None, params=None, backend="direct"):
    model = Model(face, edits, params)
    ttf = stage / face.path("TTF")
    web = stage / face.path("WOFF2")
    for p in (ttf, web):
        p.parent.mkdir(parents=True, exist_ok=True)
    if backend == "direct":
        from sebmono.build.direct import compile_direct

        compile_direct(model, ttf)
    else:
        with TemporaryDirectory() as work:
            # Both backends attach GSUB after compiling outlines.
            source = export(model, Path(work), include_features=False)
            result = subprocess.run(
                [
                    "fontc",
                    str(source),
                    "-o",
                    str(ttf),
                    "--keep-direction",
                    "--no-production-names",
                    "--flatten-components=false",
                ],
                cwd=work,
                env={**os.environ, "RAYON_NUM_THREADS": "2"},
                capture_output=True,
                text=True,
            )
            if result.returncode:
                raise RuntimeError((result.stdout + result.stderr)[-1800:])
    with TTFont(ttf, recalcTimestamp=False) as f:
        order = f.getGlyphOrder()
        if order != model.order:
            raise ValueError(
                f"{face.stem}: changed glyph names {list(set(model.order) ^ set(order))[:10]}"
            )
        if f.getBestCmap() != {cp: n for n, cp in CMAP.items()}:
            raise ValueError(f"{face.stem}: cmap drift")
        for tag in ("OS/2", "name", "hhea", "GSUB", "GPOS", "GDEF"):
            if tag in f:
                del f[tag]
        f.importXML(
            BytesIO(
                gzip.decompress(
                    (DESIGN / "layout" / (face.stem + ".ttx.gz")).read_bytes()
                )
            )
        )
        f["OS/2"].sxHeight = metadata.X_HEIGHT
        f["OS/2"].sCapHeight = metadata.CAP_HEIGHT
        features.attach(f, face.code)
        f["post"].isFixedPitch = 1
        f["post"].italicAngle = model.meta["angle"]
        f["post"].underlinePosition = -50
        f["post"].underlineThickness = 50
        f["head"].macStyle = int(face.weight == 700) + 2 * model.meta["italic"]
        f["head"].created = f["head"].modified = 3880656000
        f["head"].fontRevision = metadata.REVISION
        metadata.name_face(f, "SebMono " + face.family, face.style, face.code)
        raw = BytesIO()
        f.save(raw)
    ttf.write_bytes(raw.getvalue())
    f = TTFont(raw, recalcTimestamp=False)
    f.flavor = "woff2"
    f.save(web)
    for p in (ttf, web):
        if shaping.check(
            p, "SebMono " + face.family, *metadata.SIZES[face.family], face.code
        ) != len(CMAP):
            raise ValueError("coverage drift")
    return face.stem
