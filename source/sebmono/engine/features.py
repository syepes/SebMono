"""Append opt-in GSUB rules without replacing the existing layout or changing glyph IDs."""

import json
from collections import defaultdict

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
from sebmono.engine.extensions import FEATURES, CONTEXT, MATH, PUNCT, VARIANTS
from sebmono.paths import DESIGN


def feature_source(code, cmap):
    def glyph(c):
        return cmap[ord(c)]

    def feature(tag, rules):
        return f"feature {tag} {{ " + " ".join(rules) + f" }} {tag};"

    rules = []
    if code:
        rules.append((DESIGN / "code.fea").read_text())
        operators = json.loads((DESIGN / "operators.json").read_text())
        substitutions = {}
        # Register lookup batches by length across all enabled groups. A shorter
        # prefix or suffix must never steal the middle of a longer operator.
        groups = defaultdict(list)
        for tag, (_, tokens) in FEATURES["operators"].items():
            for token in tokens.split():
                inputs = []
                for c, target in zip(token, operators[token].split(), strict=True):
                    src = glyph(c)
                    if src == target:
                        inputs.append(src + "'")
                    else:
                        label = substitutions.setdefault(
                            (src, target), f"op{len(substitutions)}"
                        )
                        inputs.append(f"{src}' lookup {label}")
                groups[-len(token), tag].append("sub " + " ".join(inputs) + ";")
        for (src, target), label in substitutions.items():
            rules.append(f"lookup {label} {{ sub {src} by {target}; }} {label};")
        rules.extend(
            feature(tag, groups[length, tag]) for length, tag in sorted(groups)
        )

    targets = {"0": "zero.VS01"}
    for c, tag in VARIANTS.items():
        targets[c] = "alt." + tag
        rules.append(feature(tag, [f"sub {glyph(c)} by alt.{tag};"]))
    targets.update({c: "strong." + name for c, name in PUNCT.items()})
    targets.update({c: "math." + name for c, name in MATH.items()})
    for tag, (_, chars) in FEATURES["sets"].items():
        if tag == "ss06":
            lines = [
                f"sub {glyph(c)}' [{' '.join(map(glyph, following))}] by space.{ord(c)};"
                for c, following in CONTEXT.items()
            ]
        else:
            lines = [f"sub {glyph(c)} by {targets[c]};" for c in chars]
        rules.append(feature(tag, lines))
    return "\n".join(rules)


def shift_indices(table, offset):
    # feaLib may use format 1, 2 or 3 for contextual substitution.
    if hasattr(table, "LookupListIndex") and isinstance(table.LookupListIndex, int):
        table.LookupListIndex += offset
    for child in table.iterSubTables():
        shift_indices(child.value, offset)


def attach(font, code):
    extra = TTFont()
    extra.setGlyphOrder(font.getGlyphOrder())
    addOpenTypeFeaturesFromString(extra, feature_source(code, font.getBestCmap()))
    base = font["GSUB"].table
    added = extra["GSUB"].table
    offset = len(base.LookupList.Lookup)
    for lookup in added.LookupList.Lookup:
        shift_indices(lookup, offset)
    base.LookupList.Lookup.extend(added.LookupList.Lookup)
    base.LookupList.LookupCount = len(base.LookupList.Lookup)
    records = base.FeatureList.FeatureRecord
    original = list(records)
    new = []
    for record in added.FeatureList.FeatureRecord:
        f = record.Feature
        f.LookupListIndex = [i + offset for i in f.LookupListIndex]
        if record.FeatureTag == "calt":
            for old in original:
                if old.FeatureTag == "calt":
                    old.Feature.LookupListIndex.extend(f.LookupListIndex)
                    old.Feature.LookupCount = len(old.Feature.LookupListIndex)
        else:
            new.append(record)
    records.extend(new)
    records.sort(key=lambda r: r.FeatureTag)
    base.FeatureList.FeatureCount = len(records)
    remap = {id(record): i for i, record in enumerate(records)}
    for entry in base.ScriptList.ScriptRecord:
        script = entry.Script
        for lang in [script.DefaultLangSys, *(r.LangSys for r in script.LangSysRecord)]:
            if lang is None:
                continue
            if lang.ReqFeatureIndex != 0xFFFF:
                lang.ReqFeatureIndex = remap[id(original[lang.ReqFeatureIndex])]
            selected = [original[i] for i in lang.FeatureIndex] + new
            lang.FeatureIndex = sorted(remap[id(r)] for r in selected)
            lang.FeatureCount = len(lang.FeatureIndex)
