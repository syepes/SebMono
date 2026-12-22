"""Check candidate file selection, shaping and cell counts with WezTerm."""

import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from sebmono.engine.model import FACES

CONFIG = """
local wezterm = require 'wezterm'
return {
  font_dirs = {os.getenv('SEBMONO_DIR')},
  font_locator = 'ConfigDirsOnly',
  custom_block_glyphs = false,
  font = wezterm.font({family=os.getenv('SEBMONO_FACE'),harfbuzz_features={"calt=1"}}),
  font_size = tonumber(os.getenv('SEBMONO_SIZE'))
}
"""
SAMPLE = "0O1lI->&&│└─"


def check(job):
    config, root, face, size = job
    path = root / face.path("TTF")
    environment = dict(
        os.environ,
        SEBMONO_DIR=str(path.parent),
        SEBMONO_FACE=face.stem,
        SEBMONO_SIZE=str(size),
    )
    result = subprocess.run(
        ["wezterm", "--config-file", str(config), "ls-fonts", "--text", SAMPLE],
        env=environment,
        capture_output=True,
        check=True,
    )
    text = result.stdout.replace(b"\0", b"").decode()
    widths = re.findall(r"x_adv=(\S+)\s+cells=1\s+glyph=", text)
    selected = [
        line.strip().split(", FontDirs")[0]
        for line in text.splitlines()
        if ", FontDirs" in line
    ]
    if (
        set(selected) != {str(path)}
        or len(widths) != len(SAMPLE)
        or len(set(widths)) != 1
    ):
        raise ValueError(
            f"{face.stem} at {size}pt: files {set(selected)}, widths {widths}"
        )
    if ("ampersand.join-r" in text and "ampersand.join-l" in text) != face.code:
        raise ValueError(f"Unexpected shaping for {face.stem} at {size}pt")
    return face.family, size, widths[0]


def verify(root, stem=None):
    faces = [FACES[stem]] if stem else FACES.values()
    with TemporaryDirectory() as work, ThreadPoolExecutor(3) as pool:
        config = Path(work) / "candidate.lua"
        config.write_text(CONFIG)
        jobs = [
            (config, root.resolve(), face, size)
            for face in faces
            for size in (11, 12, 13, 14)
        ]
        results = list(pool.map(check, jobs))
        print(f"Verified {len(results)} WezTerm render runs")
        for family in dict.fromkeys(f.family for f in faces):
            print(
                family,
                sorted({(size, width) for f, size, width in results if f == family}),
            )
