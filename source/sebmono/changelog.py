"""Promote Keep a Changelog entries and render the tagged GitHub release notes."""

import re
from datetime import date

REPO = "https://github.com/syepes/SebMono"
HEADING = re.compile(r"^## \[([^\]]+)\](?: - (\d{4}-\d{2}-\d{2}))?$", re.M)


def section(text: str, version: str) -> tuple[re.Match, str]:
    matches = [m for m in HEADING.finditer(text) if m[1] == version]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one [{version}] section in CHANGELOG.md")
    heading = matches[0]
    body = re.split(
        r"^## |^\[[^\]]+\]: ", text[heading.end() :], maxsplit=1, flags=re.M
    )[0]
    return heading, body.strip()


def require_entries(body: str, version: str) -> None:
    if not re.search(r"^[-*] \S", body, re.M):
        raise ValueError(f"Empty release notes for [{version}] in CHANGELOG.md")


def promote(text: str, current: str, version: str, today: date) -> str:
    pending, entries = section(text, "Unreleased")
    previous, _ = section(text, current)
    if (
        text[pending.end() : previous.start()].strip() != entries
        or previous.start() < pending.end()
    ):
        raise ValueError(f"Expected [{current}] immediately after [Unreleased]")
    if current == version:
        if entries or not previous[2]:
            raise ValueError(f"Expected a dated [{version}] and empty [Unreleased]")
        release_notes(text, version)
        return text
    if any(m[1] == version for m in HEADING.finditer(text)) or f"[{version}]:" in text:
        raise ValueError(f"CHANGELOG.md already contains [{version}]")
    require_entries(entries, "Unreleased")
    reference = f"[Unreleased]: {REPO}/compare/v{current}...HEAD"
    if (
        text.count("[Unreleased]:") != 1
        or reference not in text.splitlines()
        or HEADING.search(text).start() != pending.start()
    ):
        raise ValueError(f"Expected [{current}] as the latest CHANGELOG.md release")

    base = f"{REPO}/releases/download/v{version}"
    downloads = (
        f"Download the [desktop TTF archive]({base}/SebMono-v{version}-TTF.zip) "
        f"or [web WOFF2 archive]({base}/SebMono-v{version}-WOFF2.zip) "
        f"and verify it against the [SHA-256 checksums]({base}/SHA256SUMS.txt)."
    )
    result = (
        f"{text[: pending.end()]}\n\n## [{version}] - {today.isoformat()}\n\n"
        f"{downloads}\n\n{entries}\n\n{text[previous.start() :]}"
    )
    return result.replace(
        reference,
        f"[Unreleased]: {REPO}/compare/v{version}...HEAD\n"
        f"[{version}]: {REPO}/compare/v{current}...v{version}",
    )


def release_notes(text: str, version: str) -> str:
    heading, body = section(text, version)
    if not heading[2]:
        raise ValueError(f"Missing date for [{version}] in CHANGELOG.md")
    date.fromisoformat(heading[2])
    require_entries(body, version)
    # GitHub release descriptions have no repository-relative base URL.
    return (
        re.sub(
            r"(\]\()(?!(?:[a-zA-Z][\w+.-]*:|/|#))(\S+?)(?=\))",
            rf"\g<1>{REPO}/blob/v{version}/\g<2>",
            body,
        )
        + "\n"
    )
