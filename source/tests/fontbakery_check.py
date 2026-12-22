"""Run an independent universal profile on each width, outside the build environment."""

import json
import subprocess
import tempfile
from pathlib import Path

# Only known legacy diagnostic codes, documented in docs/quality.md.
EXCEPTIONS = {
    "family/win_ascent_and_descent": {"ascent", "descent"},
    "name/trailing_spaces": {"trailing-space"},
    "nested_components": {"found-nested-components"},
    "no_mac_entries": {"mac-names"},
    "os2_metrics_match_hhea": {"descender"},
    "smart_dropout": {"lacks-smart-dropout"},
    "valid_glyphnames": {"found-invalid-names"},
}


def review(report):
    failures = []
    if not report["result"].get("PASS"):
        raise ValueError("No successful FontBakery checks")
    for section in report["sections"]:
        for check in section["checks"]:
            status = check["result"]
            if status not in {"FAIL", "ERROR", "FATAL"}:
                continue
            key = check["key"][1].removeprefix("<FontBakeryCheck:").removesuffix(">")
            codes = {
                log["message"]["code"]
                for log in check["logs"]
                if log["status"] == "FAIL"
            }
            if status != "FAIL" or not codes or not codes <= EXCEPTIONS.get(key, set()):
                failures.append((key, status, codes))
    if failures:
        raise ValueError(f"Unexpected FontBakery findings: {failures}")


def main():
    directory = Path(__file__).resolve().parents[2] / "build/TTF"
    for family in ("Nano", "Micro", "Slim", "Compact", "Comfortable"):
        with tempfile.TemporaryDirectory() as work:
            output = Path(work) / "result.json"
            font = (
                directory
                / ("SebMono " + family)
                / ("SebMono" + family + "-Regular.ttf")
            )
            proc = subprocess.run(
                [
                    "uvx",
                    "--python",
                    "3.12",
                    "--from",
                    "fontbakery==1.1.0",
                    "fontbakery",
                    "check-universal",
                    "--no-progress",
                    "-l",
                    "FAIL",
                    "--json",
                    str(output),
                    str(font),
                ]
            )
            if proc.returncode not in (0, 1) or not output.is_file():
                raise SystemExit(proc.returncode or 1)
            report = json.loads(output.read_text())
            print(f"{family}: {report['result']}", flush=True)
            review(report)


if __name__ == "__main__":
    main()
