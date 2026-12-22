"""Describe the selected fonts and separate host evidence from offline shaping."""

from collections import Counter
import json
import re
import subprocess
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

from sebmono.build.cache import checksum
from sebmono.build.pipeline import select
from sebmono.engine.model import Face
from sebmono.install import inventory, locations, managed
from sebmono.paths import ROOT
from sebmono.qa.shaping import shape


def installed(selected):
    rows = []
    for scope, directory in zip(("user", "system"), locations(), strict=True):
        records = managed(directory)
        for stem, paths in sorted(inventory(directory).items()):
            if stem not in selected:
                continue
            for path in sorted(paths):
                with TTFont(path, lazy=True) as f:
                    names = f["name"]
                    rows.append(
                        dict(
                            scope=scope,
                            file=str(path),
                            stem=stem,
                            version=names.getDebugName(5),
                            aliases=sorted(
                                {
                                    n
                                    for k in (1, 4, 6, 16, 21)
                                    if (n := names.getDebugName(k))
                                }
                            ),
                            managed=path == directory / (stem + ".ttf")
                            and records.get(stem) == checksum(path),
                        )
                    )
    return rows


def terminal(family, text):
    try:
        result = subprocess.run(
            [
                "wezterm",
                "--skip-config",
                "--config",
                f'font=wezterm.font("{family}")',
                "--config",
                "font_size=13.0",
                "--config",
                "dpi=144",
                "ls-fonts",
                "--text",
                text,
            ],
            timeout=20,
            capture_output=True,
            check=True,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return {"unavailable": str(exc)}
    lines = result.stdout.replace(b"\0", b"").decode(errors="replace").splitlines()
    runs = []
    for i, line in enumerate(lines):
        match = re.search(r"x_adv=(\S+)\s+cells=(\d+)\s+glyph=(\S+)", line)
        if match:
            source = lines[i + 1].strip() if i + 1 < len(lines) else ""
            runs.append(
                dict(
                    advance=float(match[1]),
                    cells=int(match[2]),
                    glyph=match[3],
                    source=source,
                    renderer=line[match.end() :].strip(),
                )
            )
        elif "drawn by wezterm" in line:
            runs.append({"renderer": line.strip()})
    return (
        {"sizePt": 13, "dpi": 144, "measured": runs}
        if runs
        else {"unavailable": "No recognized WezTerm measurements"}
    )


def diagnose(args, rows):
    face = Face(args.family or "Micro", args.style or "Regular", args.edition == "Code")
    alias = "SebMono " + face.family + (" Code" if face.code else "")
    files = [Path(r["file"]) for r in rows if r["stem"] == face.stem]
    counts = Counter(r["stem"] for r in rows)
    result = {
        "requested": face.stem,
        "recommendedFamily": alias,
        "duplicates": sorted(stem for stem, n in counts.items() if n > 1),
    }
    path = files[0] if len(files) == 1 else ROOT / face.path("TTF")
    if path.is_file():
        with TTFont(path, lazy=True) as f:
            cmap = f.getBestCmap()
            font = hb.Font(hb.Face(path.read_bytes()))
            run = shape(font, args.text, True)
            result["offline"] = {
                "file": str(path),
                "origin": "installed" if path in files else "local build",
                "version": f["name"].getDebugName(5),
                "mapped": len(cmap),
                "powerline": {
                    "supported": sum(cp in cmap for cp in range(0xE0B0, 0xE0C0)),
                    "total": 16,
                },
                "blocks": {
                    "supported": sum(cp in cmap for cp in range(0x2580, 0x25A0)),
                    "total": 32,
                },
                "cellUnits": f["hmtx"][cmap[48]][0],
                "missing": sorted(
                    {f"U+{ord(c):04X}" for c in args.text if ord(c) not in cmap}
                ),
                "glyphs": [f.getGlyphName(g) for g, _, _ in run],
                "advances": [w for _, _, w in run],
                "shapingChanged": run != shape(font, args.text, False),
            }
    else:
        result["offline"] = {"unavailable": "No unique installation or local build"}
    if args.terminal and face.style == "Regular":
        result["wezterm"] = terminal(alias, args.text)
        runs = result["wezterm"].get("measured", [])
        if runs:
            result["wezterm"]["fallbackSources"] = sorted(
                {
                    r["source"]
                    for r in runs
                    if r.get("source") and face.stem not in r["source"]
                }
            )
    else:
        result["wezterm"] = {
            "unavailable": "Use --terminal wezterm with Regular to measure fallback"
        }
    return result


def report(args):
    rows = installed(select(args))
    result = {"installed": rows}
    if args.command == "doctor":
        result.update(diagnose(args, rows))
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return
    print(f"{len(rows)} installed files")
    for item in rows:
        print(
            item["scope"],
            item["version"],
            item["file"],
            "managed" if item["managed"] else "manual",
            ", ".join(item["aliases"]),
        )
    for label, value in result.items():
        if label != "installed":
            print(
                label,
                json.dumps(value, ensure_ascii=False, indent=2)
                if isinstance(value, dict)
                else value,
            )
