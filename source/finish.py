"""Finish the static faces, and check both the desktop and web encodings."""

from concurrent.futures import ProcessPoolExecutor
from io import BytesIO
from pathlib import Path
from time import perf_counter
import argparse
import tomllib
import unicodedata2 as unicodedata

import uharfbuzz as hb
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

SOURCE = Path(__file__).resolve().parent
PLAN_PATH = SOURCE / "private-build-plans.toml"
PLAN_TEXT = PLAN_PATH.read_text()
CONFIG = tomllib.loads(PLAN_TEXT)
PLANS = CONFIG["buildPlans"]
VERSION = tomllib.loads((SOURCE / "pyproject.toml").read_text())["project"]["version"]
SIZES = {
    "Nano": (416, 1200),
    "Micro": (430, 1200),
    "Slim": (475, 1200),
    "Compact": (495, 1220),
    "Comfortable": (515, 1250),
}
OPERATORS = "-> <- => <= >= == != === !== /= |> <| <=> <-> <> && || ++ -- ::".split()
STYLES = {
    "Regular",
    "Italic",
    "Medium",
    "MediumItalic",
    "SemiBold",
    "SemiBoldItalic",
    "Bold",
    "BoldItalic",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def family_name(key):
    """The generator and CSS distinguish editions. Desktop menus group by width."""
    plan = PLANS[key]
    return (
        plan["family"] if plan["noLigation"] else plan["family"].removesuffix(" Code")
    )


def family_pairs():
    """Validate the two generator plans behind each desktop family."""
    pairs = {metrics: {} for metrics in SIZES.values()}
    for key, plan in PLANS.items():
        metrics = (plan["widths"]["Normal"]["shape"], plan["metricOverride"]["leading"])
        edition = "Standard" if plan["noLigation"] else "Code"
        require(
            metrics in pairs and edition not in pairs[metrics],
            f"Unexpected grid for {key}",
        )
        family = family_name(key)
        require(
            SIZES.get(family.removeprefix("SebMono ")) == metrics
            and plan["family"] == family + (" Code" if edition == "Code" else ""),
            f"Unexpected family or edition for {key}",
        )
        require(
            plan["namingOverride"]["version"] == VERSION, f"Version mismatch in {key}"
        )
        require(
            plan["family"].replace(" ", "") == key, f"Family name mismatch in {key}"
        )
        pairs[metrics][edition] = key
    require(
        all(len(pair) == 2 for pair in pairs.values()),
        "Missing Standard or Code family",
    )
    return pairs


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
        1: legacy,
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


def add_ampersand_pair(font, width):
    """Use two inward-facing optical variants, one per cell, under calt."""
    glyph_set = font.getGlyphSet()
    amp = font.getBestCmap()[ord("&")]
    source = font["glyf"][amp]
    ink_width = source.xMax - source.xMin
    scale = min(0.94, (width * 0.83) / ink_width)
    gap = round(width * 0.045)
    for name, left in [
        ("ampersand.join-r", width - gap - ink_width * scale),
        ("ampersand.join-l", gap),
    ]:
        pen = TTGlyphPen(None)
        glyph_set[amp].draw(
            TransformPen(pen, (scale, 0, 0, 1, left - source.xMin * scale, 0))
        )
        glyph = pen.glyph()
        glyph.recalcBounds(font["glyf"])
        font["glyf"][name] = glyph
        font["hmtx"][name] = (width, glyph.xMin)
    font["maxp"].numGlyphs = len(font.getGlyphOrder())

    # Compile a pair of one-to-one substitutions and append them to the
    # existing contextual feature without replacing Iosevka's language rules.
    extra = TTFont()
    extra.setGlyphOrder(font.getGlyphOrder())
    addOpenTypeFeaturesFromString(
        extra,
        """
        lookup FirstAmp { sub ampersand by ampersand.join-r; } FirstAmp;
        lookup LastAmp { sub ampersand by ampersand.join-l; } LastAmp;
        feature calt {
            sub ampersand' lookup FirstAmp ampersand' lookup LastAmp;
        } calt;
    """,
    )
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


def normalize_spacing(font, width):
    # Keep the upstream private-use diagnostics and Greek combining helpers
    # internal. They are overlays, not standalone terminal symbols.
    for table in font["cmap"].tables:
        if table.isUnicode():
            for cp in (0xF891, 0xF892, *range(0xF896, 0xF89D)):
                table.cmap.pop(cp, None)
    # Upstream supplies two overlay symbols as zero-advance marks. Expose
    # independent, centered spacing copies for their printable codepoints.
    for cp in [0x055F, 0x1CEB3]:
        original = font.getBestCmap().get(cp)
        if original is None or font["hmtx"][original][0] != 0:
            continue
        source = font["glyf"][original]
        left = round((width - (source.xMax - source.xMin)) / 2)
        pen = TTGlyphPen(None)
        font.getGlyphSet()[original].draw(
            TransformPen(pen, (1, 0, 0, 1, left - source.xMin, 0))
        )
        name = f"u{cp:04X}.spacing"
        font["glyf"][name] = pen.glyph()
        font["hmtx"][name] = (width, left)
        for table in font["cmap"].tables:
            if table.isUnicode() and cp in table.cmap:
                table.cmap[cp] = name
    font["maxp"].numGlyphs = len(font.getGlyphOrder())


def shape(font, text, enabled):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"calt": enabled, "liga": enabled, "clig": enabled})
    return [
        (g.codepoint, g.cluster, p.x_advance)
        for g, p in zip(buf.glyph_infos, buf.glyph_positions)
    ]


def check(path, family, width, leading, code):
    font = TTFont(path, recalcTimestamp=False)
    style = path.stem.split("-")[-1]
    label = style_label(style) + (" Code" if code else "")
    require(
        font["name"].getDebugName(16) == family
        and font["name"].getDebugName(17) == label
        and font["name"].getDebugName(6) == path.stem,
        f"Family or style mismatch in {path}",
    )
    require(
        font["head"].unitsPerEm == 1000
        and font["post"].isFixedPitch
        and font["OS/2"].panose.bProportion == 9,
        f"Pitch metadata in {path}",
    )
    h = font["hhea"]
    require(
        h.ascent - h.descent + h.lineGap == leading, f"Unexpected line height in {path}"
    )
    require(
        (font["OS/2"].sxHeight, font["OS/2"].sCapHeight) == (520, 695),
        f"Letter heights in {path}",
    )
    require("kern" not in font, f"Unexpected kerning table in {path}")
    require(
        all(a in {0, width} for a, _ in font["hmtx"].metrics.values()),
        f"Mixed cell sizes in {path}",
    )
    cmap = font.getBestCmap()
    for cp, name in cmap.items():
        category = unicodedata.category(chr(cp))
        advance = font["hmtx"][name][0]
        if category in {"Mn", "Me"}:
            require(advance == 0, f"Spacing accent U+{cp:04X} in {path}")
        elif category not in {"Cf", "Cc", "Zl", "Zp"}:
            require(advance == width, f"U+{cp:04X} has advance {advance} in {path}")
    if font.flavor:
        font.flavor = None
        raw = BytesIO()
        font.save(raw)
        data = raw.getvalue()
    else:
        data = path.read_bytes()
    face = hb.Font(hb.Face(data))
    for sample in OPERATORS + [
        "".join(chr(i) for i in range(32, 127)),
        "│└─┐█▂✓→",
        "ÀÉçÿñ",
    ]:
        off = shape(face, sample, False)
        on = shape(face, sample, True)
        for run in (off, on):
            require(
                len(run) == len(sample)
                and all(
                    gid and index == cluster and advance == width
                    for index, (gid, cluster, advance) in enumerate(run)
                ),
                f"{path}: cell drift in {sample!r}",
            )
        if sample in OPERATORS:
            require(
                (on != off) == code,
                f"{path}: unexpected ligature behavior for {sample!r}",
            )
    require(
        sum(s[2] for s in shape(face, "e\u0301", True)) == width,
        f"Accent positioning in {path}",
    )
    return len(cmap)


def process(task):
    path, destination, family, width, leading, code = task
    font = TTFont(path, recalcTimestamp=False)
    name_face(font, family, path.stem.split("-")[-1], code)
    normalize_spacing(font, width)
    if code:
        add_ampersand_pair(font, width)
    font["head"].created = font["head"].modified = 3880656000
    timings = []
    for form in ("TTF", "WOFF2"):
        output = destination / form / family / (path.stem + "." + form.lower())
        output.parent.mkdir(exist_ok=True, parents=True)
        font.flavor = None if form == "TTF" else "woff2"
        start = perf_counter()
        font.save(output)
        saved = perf_counter()
        count = check(output, family, width, leading, code)
        timings.extend((saved - start, perf_counter() - saved))
    print(
        f"PASS {path.stem}: {count} codepoints, {width} units, both formats", flush=True
    )
    return timings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dist", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument(
        "--family", choices=PLANS, action="append", help="finish this plan (repeatable)"
    )
    args = parser.parse_args()
    tasks = []
    for (width, leading), pair in family_pairs().items():
        for edition, plan in pair.items():
            family = family_name(plan)
            code = edition == "Code"
            if args.family and plan not in args.family:
                continue
            folder = args.dist / plan / "TTF-Unhinted"
            files = sorted(folder.glob("*.ttf"))
            require(
                {p.stem.split("-")[-1] for p in files} == STYLES,
                f"Missing styles in {folder}",
            )
            tasks.extend(
                (p, args.destination, family, width, leading, code) for p in files
            )
    require(tasks, f"No faces selected for {args.family}")
    with ProcessPoolExecutor(args.jobs) as pool:
        totals = map(sum, zip(*pool.map(process, tasks)))
        labels = ("TTF export", "TTF check", "WOFF2 export", "WOFF2 check")
        print(
            "Summed worker times: "
            + ", ".join(
                f"{name} {elapsed:.2f}s" for name, elapsed in zip(labels, totals)
            )
        )


if __name__ == "__main__":
    main()
