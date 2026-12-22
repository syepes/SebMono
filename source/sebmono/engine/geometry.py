"""Choose compatible masters and transform simple and component coordinates."""

import sebmono_geometry as geo


def coordinates(branch, weight):
    _, _, base, masters = branch

    def at(w):
        delta = masters[str(w)]
        return [v + d for v, d in zip(base, delta, strict=True)] if delta else base

    if str(weight) in masters:
        return at(weight)
    lo = max(int(w) for w in masters if int(w) < weight)
    hi = min(int(w) for w in masters if int(w) > weight)
    return geo.blend(at(lo), at(hi), (weight - lo) / (hi - lo))


def topology(branches, weight):
    for branch in branches:
        if str(weight) in branch[3]:
            return branch
    for branch in branches:
        weights = list(map(int, branch[3]))
        if min(weights) < weight < max(weights) and max(
            w for w in weights if w < weight
        ) + 100 == min(w for w in weights if w > weight):
            return branch
    raise ValueError("No compatible adjacent masters at this weight")


def apply(name, width, pattern, coords, settings, local):
    composite = isinstance(pattern, list)
    # Shared transforms act on component origins too. Children already
    # carry their own scale and translation, so never translate twice.
    if coords:
        sx, sy, slant = settings["scaleX"], settings["scaleY"], settings["shear"]
        tx, ty = (
            (local if composite else settings).get("dx", 0),
            (local if composite else settings).get("dy", 0),
        )
        center = 0 if composite else width / 2
        if name in ("period", "uniA78F") and not composite:
            gain = settings.get("dotGain", 0)
            sx += gain
            sy += gain
            ty -= gain * (min(coords[1::2]) + max(coords[1::2])) / 2
        coords = geo.transform(coords, [center, sx, sy, slant, tx, ty], composite)
    return coords
