"""Resolve the font version before loading any build dependencies."""

import re
import tomllib

from sebmono.paths import SOURCE

with (SOURCE / "pyproject.toml").open("rb") as project:
    SOURCE_VERSION = tomllib.load(project)["project"]["version"]


def font_revision(version: str) -> float:
    """OpenType readers parse the first decimal number in name ID 5.

    Keep the complete semantic version, including the patch, in IDs 3 and 5.
    """
    major, minor, _patch = version.split(".")
    return float(f"{major}.{minor}")


def font_version(tag: str | None, source_version: str = SOURCE_VERSION) -> str:
    if tag is None:
        return source_version
    match = re.fullmatch(r"v([0-9]+\.[0-9]+\.[0-9]+)", tag)
    if not match:
        raise ValueError(f"Expected a tag like v1.0.0, got {tag!r}")
    version = match.group(1)
    if version != source_version:
        raise ValueError(
            f"Tag {tag} does not match source project.version {source_version}"
        )
    return version
