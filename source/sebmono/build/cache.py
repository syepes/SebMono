"""Track face inputs separately from comparison and release packaging."""

from hashlib import sha256

from sebmono.engine.model import FACES, digest
from sebmono.paths import COMPARISON, DESIGN, GEOMETRY, PACKAGE, SOURCE


def checksum(path):
    if not path.is_file():
        return None
    return sha256(path.read_bytes()).hexdigest()


def fingerprints(params, edits, backend="direct"):
    shared = [
        PACKAGE / "paths.py",
        PACKAGE / "build/compiler.py",
        PACKAGE / "build/pipeline.py",
        PACKAGE / "build/cache.py",
        PACKAGE / "qa/shaping.py",
        *sorted((PACKAGE / "engine").rglob("*.py")),
        GEOMETRY / "Cargo.toml",
        GEOMETRY / "pyproject.toml",
        GEOMETRY / "Cargo.lock",
        *sorted((GEOMETRY / "src").rglob("*.rs")),
        SOURCE / "uv.lock",
        SOURCE / "pyproject.toml",
        DESIGN / "naming.toml",
        DESIGN / "OFL.txt",
        DESIGN / "unicode.json",
        DESIGN / "features.json",
    ]
    if backend == "direct":
        shared.append(PACKAGE / "build/direct.py")
    common = digest(
        [backend, [(str(p.relative_to(SOURCE)), checksum(p)) for p in shared]]
    )
    code = [checksum(DESIGN / f) for f in ("code.fea", "operators.json")]
    frames = {
        key: [
            checksum(DESIGN / section / (key + ".json.gz"))
            for section in ("inventory", "masters")
        ]
        for key in {face.frame for face in FACES.values()}
    }
    result = {}
    for stem, face in FACES.items():
        changes = [
            (e["glyph"], e["targets"][stem]) for e in edits if stem in e["targets"]
        ]
        rules = [
            params["shared"],
            params["families"].get(face.family),
            params["glyphs"],
        ]
        layout = checksum(DESIGN / "layout" / (stem + ".ttx.gz"))
        result[stem] = digest(
            [
                common,
                frames[face.frame],
                changes,
                rules,
                layout,
                code if face.code else None,
            ]
        )
    return result


def package_key(records):
    files = [
        PACKAGE / "build/assemble.py",
        DESIGN / "OFL.txt",
        *(p for p in sorted(COMPARISON.rglob("*")) if p.is_file()),
    ]
    return digest([records, [checksum(p) for p in files]])
