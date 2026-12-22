"""Export the same outlines for Studio, fontc and editable designspaces."""

import plistlib

from fontTools.designspaceLib import DesignSpaceDocument

from sebmono.engine.features import feature_source
from sebmono.engine.metadata import CAP_HEIGHT, NAMING, X_HEIGHT
from sebmono.engine.model import CMAP

ATTRS = ("xScale", "xyScale", "yxScale", "yScale", "xOffset", "yOffset")
DEFAULT = (1, 0, 0, 1, 0, 0)


def glif(name, glyph):
    width, pattern, coords = glyph
    parts = [f'<glyph name="{name}" format="2"><advance width="{width}"/>']
    if name in CMAP:
        parts.append(f'<unicode hex="{CMAP[name]:04X}"/>')
    parts.append("<outline>")
    if isinstance(pattern, list):
        for i, base in enumerate(pattern):
            attrs = "".join(
                f' {k}="{v:g}"'
                for k, v, d in zip(
                    ATTRS, coords[6 * i : 6 * i + 6], DEFAULT, strict=True
                )
                if v != d
            )
            parts.append(f'<component base="{base}"{attrs}/>')
    else:
        start = 0
        for end, flag in enumerate(pattern):
            if not flag.isupper():
                continue
            parts.append("<contour>")
            previous = flag
            for i in range(start, end + 1):
                f = pattern[i].lower()
                kind = (
                    ""
                    if f == "o"
                    else ' type="qcurve"'
                    if previous.lower() == "o"
                    else ' type="line"'
                )
                parts.append(
                    f'<point x="{coords[2 * i]:g}" y="{coords[2 * i + 1]:g}"{kind}/>'
                )
                previous = f
            parts.append("</contour>")
            start = end + 1
    parts.append("</outline></glyph>")
    return "".join(parts)


def export(model, directory, *, include_features=True):
    face = model.face
    ufo = directory / (face.stem + ".ufo")
    glyphs = ufo / "glyphs"
    glyphs.mkdir(parents=True, exist_ok=False)

    def plist(name, obj):
        (ufo / (name + ".plist")).write_bytes(plistlib.dumps(obj, sort_keys=False))

    plist("metainfo", dict(creator="org.sebmono.studio", formatVersion=3))
    plist("layercontents", [["public.default", "glyphs"]])
    plist("lib", {"public.glyphOrder": model.order})
    plist(
        "fontinfo",
        dict(
            familyName="SebMono " + face.family,
            styleName=face.style + (" Code" if face.code else ""),
            copyright=NAMING["copyright"],
            openTypeNameDesigner=NAMING["designer"],
            openTypeNameManufacturer=NAMING["manufacturer"],
            openTypeNameLicense=NAMING["license"],
            openTypeNameLicenseURL=NAMING["license_url"],
            unitsPerEm=1000,
            ascender=940,
            descender=-200,
            xHeight=X_HEIGHT,
            capHeight=CAP_HEIGHT,
            italicAngle=model.meta["angle"],
        ),
    )
    if include_features:
        (ufo / "features.fea").write_text(
            feature_source(face.code, {cp: n for n, cp in CMAP.items()})
        )
    contents = {}
    for i, name in enumerate(model.order):
        contents[name] = f"g{i}.glif"
        (glyphs / contents[name]).write_text(glif(name, model.glyph(name)))
    plist("glyphs/contents", contents)
    doc = DesignSpaceDocument()
    doc.addSourceDescriptor(path=str(ufo), name=face.stem, location={})
    path = directory / (face.stem + ".designspace")
    doc.write(path)
    return path
