"""Prepare Fontra drafts and preview, apply or undo scoped edits."""

import plistlib
import tempfile
from pathlib import Path

from sebmono.engine import metadata
from sebmono.engine.edits import Outline, plan, read_draft, revision, store
from sebmono.engine.model import FACES, Face, Model, digest, read_edits
from sebmono.engine.ufo import export
from sebmono.paths import WORK
from sebmono.studio.preview import measurements, sample


def prepare(face):
    rev = revision(face)
    directory = WORK / rev
    directory.mkdir(exist_ok=True, parents=True)
    ufo = directory / (face.stem + ".ufo")
    if not ufo.exists():
        with tempfile.TemporaryDirectory(dir=directory) as tmp:
            src = export(Model(face), Path(tmp))
            if revision(face) != rev:
                raise ValueError("Source changed during export")
            src.with_suffix(".ufo").rename(ufo)
    return dict(project=ufo.relative_to(WORK).as_posix(), revision=rev)


def preview(face, data, save):
    rev = revision(face)
    if data["revision"] != rev:
        raise ValueError("Sources changed. Reopen this face to update the draft.")
    edits = read_edits()
    name = data["name"]
    base = Model(face, edits)
    if name not in base.order:
        raise ValueError("Unknown glyph name")
    ufo = WORK / rev / (face.stem + ".ufo")
    files = plistlib.loads((ufo / "glyphs/contents.plist").read_bytes())
    file = (ufo / "glyphs" / files[name]).resolve()
    if not file.is_relative_to(ufo.resolve() / "glyphs"):
        raise ValueError("Unexpected draft path")
    try:
        draft = read_draft(file.read_bytes(), name, base.glyph(name)[0])
    except (AttributeError, SyntaxError) as err:
        raise ValueError(
            "Unsupported or incomplete Fontra draft. Check the contours and try again."
        ) from err
    entry, conflicts = plan(face, name, data["scope"], draft, data["controls"], edits)
    applicable = bool(entry["targets"]) and not conflicts
    token = digest([entry, rev])
    if save:
        if not applicable or data.get("token") != token or revision(face) != rev:
            raise ValueError("Preview the current change before applying it")
        store(digest(edits), edits + [entry])
        return {"saved": len(entry["targets"])}
    proofs = []
    for family in metadata.SIZES:
        other = Face(family, face.style, face.code)
        current = Model(other, edits)
        if name not in current.order:
            continue
        before = Outline(current, name).path()
        proposal = (
            Model(other, edits + [entry]) if other.stem in entry["targets"] else current
        )
        after = Outline(proposal, name).path() if proposal is not current else before
        proofs.append(
            dict(
                family=family,
                width=other.width,
                before=before,
                after=after,
                metrics=measurements(proposal, name),
                text=sample(
                    current, proposal, data.get("sample", ""), data.get("feature", "")
                ),
                conflicts=[c for c in conflicts if c.startswith("SebMono" + family)],
            )
        )
    return dict(
        proofs=proofs,
        conflicts=conflicts,
        token=token if applicable else None,
        count=len(entry["targets"]),
        history=len(edits),
    )


def handle(action, data):
    face = FACES[data["stem"]]
    if action == "open":
        return prepare(face)
    if action == "undo":
        edits = read_edits()
        if not edits or revision(face) != data["revision"]:
            raise ValueError("No matching revision to undo")
        store(digest(edits), edits[:-1])
        return {"undone": edits[-1]["glyph"]}
    if action in ("preview", "apply"):
        return preview(face, data, action == "apply")
    raise ValueError("Unknown request")
