# SebMono build performance

An unchanged release took about one second to check on the test machine.
Editing one family rebuilt eight faces and reused the compiled drawing rules.
The clean build still spends most of its time generating outlines and encoding fonts.

## What changed

| Work | Previous build | Incremental build |
| --- | --- | --- |
| Repeat an unchanged family in a full release | 195.34 s, 349 scripts, 8 faces | 1.32 s, 0 scripts, 0 faces |
| Repeat an unchanged release | Always generated 80 faces | 1.29 s, 0 scripts, 0 faces |
| Install npm dependencies from a local cache | 3.93 s, 253 packages, 431 MiB | 1.12 s, 188 packages, 21 MiB |
| Compile all 349 drawing scripts from scratch | 39.50 s | 35.04 s |
| Assemble the stylesheet, preview and checksums | 1.49 s, 310 MiB peak RSS | 0.98 s, 190 MiB peak RSS |

These are medians of three runs on a 12-core Apple Silicon Mac with 36 GiB of memory, Python 3.14.5, Node.js 26.14, npm 11.21.3 and four workers.
These measurements predate the change to five desktop families.
The original family example measured just the eight Code faces now grouped under SebMono Nano.
A fresh `--family SebMonoNano` build now produces both editions, with 16 faces in total.
Repeat timings include uv startup, output integrity checks and process sampling at half-second intervals.
Without sampling, the median was 0.96 s for the family and 1.04 s for the full release.

Installation and compilation used three pairs of fresh workspaces with offline package caches, alternating which version ran first.
The smaller installation includes the compiler and generator packages and skips unrelated tools and optional binaries.
A populated generator workspace including intermediate files occupied about 160 MiB.
The assembly test used identical font inputs in separate processes and compared all three outputs byte for byte.
Reading font metadata once and keeping the embedded preview in bytes reduced peak resident memory during assembly.

## Clean release

| One full run per version | Wall time | CPU time | Peak process group RSS |
| --- | ---: | ---: | ---: |
| Previous build | 673.31 s | 3,038.85 s | 4,177 MiB |
| Incremental builder with `--clean` | 832.68 s | 3,165.49 s | 4,590 MiB |

The measured clean run was slower and used more peak memory.
Other build tests overlapped these runs, and the previous build replaced an existing release while the new build wrote to an empty destination.
These observations cannot establish a clean-build speedup or isolate the cost of the new code.
CPU time includes the sampler, and summing resident memory across processes can count shared pages more than once.
The new run spent about 668 seconds generating TrueType sources and 133 seconds exporting and checking both formats.

Exporting and checking the same eight faces took 49.05, 22.14 and 11.65 seconds with one, two and four workers respectively in single trials.
All sixteen output files matched across worker counts.
The default remains four workers.

A subsequent change to the shared credits rebuilt all 80 faces with `--jobs 6` in 332 seconds, including 263 seconds for generation and 52 seconds for export and verification.
This run reused installed dependencies and all 349 compiled scripts.
It illustrates a shared edit with a warm cache and a different worker count, so it is excluded from the clean-build comparison.

## Correctness checks

- Before the SebMono credit update, the clean release matched all 164 original files byte for byte, including both font formats, the license, stylesheet, manifest and offline preview.
- Changing one plan to a slashed zero rebuilt eight faces with zero script compilations in one 95.37 s trial.
  All sixteen files matched an independent build of that design.
- Removing one WOFF2 file and requesting a different family repaired only the damaged family.
  An invalid shared drawing selected all ten edition plans and failed before changing the release.
  A preview-only edit regenerated zero fonts.
- An alternative WOFF2 decoder passed 3,200 operator checks but lost the `OVERLAP_SIMPLE` flag on 730,120 glyph instances.
  The build keeps FontTools for both encoding and verification.

## Measure locally

Run from the [SebMono directory](../README.md#build-from-source) with other builds idle.
Use a temporary output directory to keep the release intact.
The generator cache is shared across output directories, so `--clean` also refreshes that cache.

```sh
trial=$(mktemp -d)
time uv run --locked --directory source build.py --out "$trial" --clean
time uv run --locked --directory source build.py --out "$trial"
time uv run --locked --directory source build.py --out "$trial" --family SebMonoNano
uv run --locked --project source python -B .agents/skills/sebmono-build/scripts/verify.py "$trial"
uv run --locked --project source python -B .agents/skills/sebmono-compare/scripts/compare.py --root "$trial" --check
```

Repeat each case at least three times and report the median separately for clean builds, unchanged builds and real edits.
For a design change, compare the incremental output with a clean build of the same edited sources.
The saved comparison baseline describes the shipped design.
