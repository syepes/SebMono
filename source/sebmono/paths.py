"""Locations in the editable SebMono checkout, independent of the working directory."""

from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
SOURCE = PACKAGE.parent
ROOT = SOURCE.parent
DESIGN = SOURCE / "design"
COMPARISON = SOURCE / "comparison"
GEOMETRY = SOURCE / "crates/geometry"
WORK = SOURCE / "studio-work"
UI = PACKAGE / "studio/web"
CACHE = SOURCE / ".cache"
BASELINE = ROOT / ".agents/skills/sebmono-compare/references/baseline.md"
