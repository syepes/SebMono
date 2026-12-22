"""Read the public release without extracting arbitrary ZIP paths."""

import json
import re
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile

from fontTools.ttLib import TTFont

from sebmono.engine.model import FACES

REPO = "syepes/SebMono"


def download(url, limit):
    with urlopen(url, timeout=60) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"Oversized download from {url}")
    return data


def fetch(directory: Path, selected):
    from sebmono.install import identity

    tag = json.loads(
        download(f"https://api.github.com/repos/{REPO}/releases/latest", 1048576)
    )["tag_name"]
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError("Invalid release tag")
    base = f"https://github.com/{REPO}/releases/download/{tag}/"
    name = f"SebMono-{tag}-TTF.zip"
    sums = download(base + "SHA256SUMS.txt", 4096).decode().splitlines()
    data = download(base + name, 128 << 20)
    if sums.count(sha256(data).hexdigest() + "  " + name) != 1:
        raise ValueError("Release archive checksum mismatch")
    sources = {}
    try:
        with ZipFile(BytesIO(data)) as archive:
            members = {
                f.path("TTF").relative_to("build/TTF").as_posix(): f.stem
                for f in FACES.values()
            }
            if (
                set(archive.namelist()) != set(members) | {"OFL.txt"}
                or len(archive.infolist()) != len(members) + 1
            ):
                raise ValueError("Unexpected release archive contents")
            for path, stem in members.items():
                if stem not in selected:
                    continue
                if archive.getinfo(path).file_size > 8 << 20:
                    raise ValueError(f"Oversized font {stem}")
                blob = archive.read(path)
                output = directory / (stem + ".ttf")
                output.write_bytes(blob)
                with TTFont(output, lazy=True) as font:
                    if (
                        identity(output) != stem
                        or font["name"].getDebugName(5) != "Version " + tag[1:]
                    ):
                        raise ValueError(f"Incorrect identity for {stem}")
                sources[stem] = (output, sha256(blob).hexdigest())
    except BadZipFile as exc:
        raise ValueError("Invalid release ZIP") from exc
    return sources
