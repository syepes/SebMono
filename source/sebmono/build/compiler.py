"""Compile each face directly or through fontc and finish both output formats."""

import gzip
import os
import subprocess
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont

from sebmono.engine import metadata
from sebmono.engine.model import CMAP, Model
from sebmono.engine.ufo import export
from sebmono.paths import DESIGN
from sebmono.qa import shaping


def attach_code(font):
    extra = TTFont()
    extra.setGlyphOrder(font.getGlyphOrder())
    addOpenTypeFeaturesFromString(extra, (DESIGN / "code.fea").read_text())
    gsub = font["GSUB"].table
    appended = extra["GSUB"].table
    offset = len(gsub.LookupList.Lookup)
    for lookup in appended.LookupList.Lookup:
        for table in lookup.SubTable:
            for record in getattr(table, "SubstLookupRecord", []):
                record.LookupListIndex += offset
    gsub.LookupList.Lookup.extend(appended.LookupList.Lookup)
    gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
    indices = appended.FeatureList.FeatureRecord[0].Feature.LookupListIndex
    for record in gsub.FeatureList.FeatureRecord:
        if record.FeatureTag == "calt":
            record.Feature.LookupListIndex.extend(offset + i for i in indices)
            record.Feature.LookupCount = len(record.Feature.LookupListIndex)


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
            source = export(model, Path(work))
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
        if face.code:
            attach_code(f)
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
