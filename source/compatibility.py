"""Package a separate desktop release for apps that only select by family."""

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from fontTools.ttLib import TTFont

import assemble
import finish
import publication


def split_face(data: bytes, key: str, style: str) -> bytes:
    """Keep outlines and shaping tables intact while splitting the menu groups."""
    plan = finish.PLANS[key]
    with TTFont(BytesIO(data), lazy=True, recalcTimestamp=False) as font:
        names = font["name"]
        finish.require(
            names.getDebugName(16) == finish.family_name(key)
            and names.getDebugName(6) == f"{key}-{style}"
            and names.getDebugName(5) == f"Version {finish.VERSION}",
            f"Unexpected source face for {key}-{style}",
        )
        if plan["noLigation"]:
            return data
        # A separate Code family now has only weight and slope variants.
        finish.name_face(font, plan["family"], style, code=False)
        out = BytesIO()
        font.save(out)
        return out.getvalue()


def package(root: Path) -> Path:
    build = root / "build"
    target = root / "compatibility" / f"SebMono-{finish.VERSION}-TTF.zip"
    target.parent.mkdir(exist_ok=True)
    with (
        publication.locked(root / ".sebmono"),
        TemporaryDirectory(dir=target.parent) as tmp,
    ):
        files = assemble.release_files(build, "TTF")
        manifest = (build / "SHA256SUMS.txt").read_text().splitlines()
        hashes = {
            path: digest for digest, path in (line.split("  ", 1) for line in manifest)
        }
        archive = Path(tmp) / target.name
        with ZipFile(archive, "w") as bundle:
            bundle.writestr(ZipInfo("OFL.txt"), (build / "OFL.txt").read_bytes())
            checksums = []
            for path in files:
                data = path.read_bytes()
                relative = path.relative_to(build).as_posix()
                finish.require(
                    sha256(data).hexdigest() == hashes.get(relative),
                    f"Checksum mismatch for {path}",
                )
                key, style = path.stem.split("-")
                output = split_face(data, key, style)
                name = f"TTF/{finish.PLANS[key]['family']}/{path.name}"
                checksums.append(f"{sha256(output).hexdigest()}  {name}\n")
                bundle.writestr(ZipInfo(name), output, compress_type=ZIP_DEFLATED)
            bundle.writestr(ZipInfo("SHA256SUMS.txt"), "".join(checksums))
        archive.replace(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=finish.SOURCE.parent)
    print(package(parser.parse_args().root.resolve()))
