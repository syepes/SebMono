# SebMono build performance

[Developer quick start](README.md) · [Build pipeline](architecture.md#from-outlines-to-a-release) · [Development](development.md)

## Measured runs

These are historical measurements from before the package reorganization on a 12-core macOS machine using Python 3.14 and the locked dependencies.
Times come from the builder and exclude dependency installation and uv startup.
The output directories were empty for the full release and first single-face runs.

| Build | Compiled | Reused | Elapsed |
| --- | ---: | ---: | ---: |
| Full release, in-memory compiler | 80 | 0 | 81.56 s |
| Unchanged release | 0 | 80 | 0.17 s |
| Nano Regular Code | 1 | 0 | 5.52 s |
| Complete Nano using the previous output | 15 | 1 | 17.14 s |
| Nano Regular Code through UFO and fontc | 1 | 0 | 13.54 s |

The default compiler builds quadratic outlines in memory and uses up to six worker processes.
The fontc path exports individual UFO files and uses up to three workers.
Each compiler uses its own default output directory.
Use `--jobs` to adjust concurrency for available CPU, RAM and disk throughput.

## Repeat the measurements

Run from the SebMono root.
Choose fresh directories for cold runs.
The second command checks the output created by the first.

```sh
uv run --locked --directory source sebmono build --out .cache/bench
uv run --locked --directory source sebmono build --out .cache/bench
uv run --locked --directory source sebmono build --family Nano --style Regular --edition Code --out .cache/single
uv run --locked --directory source sebmono build --family Nano --out .cache/single
uv run --locked --directory source sebmono build --compiler fontc --family Nano --style Regular --edition Code --out .cache/independent
uv run --locked --directory source sebmono audit .cache/independent --out .cache/single --face SebMonoNanoCode-Regular
```

## Invalidation and recovery

[The build cache](../source/sebmono/build/cache.py) fingerprints the source inputs for each face.
Changes to the shared model, geometry, dependency locks, naming, [font license](../source/design/OFL.txt), Unicode map or shared parameters invalidate every face.
Family settings affect both editions and slopes of that width.
Master and inventory files affect their width and slope.
Layout changes affect the corresponding face and `code.fea` and `operators.json` affect Code faces.
Shared feature definitions and procedural glyphs affect both editions.
A saved Studio edit invalidates its selected targets.
A missing or altered TTF or WOFF2 causes both encodings of that face to be rebuilt.

A scoped build also repairs stale faces already present in the selected output's manifest.
Use a fresh `--out` for an isolated experiment.
The complete set receives the stylesheet, offline comparison, optimized site and font checksum manifest.
Changes to [comparison inputs](../source/comparison/) can regenerate the package without recompiling outlines.

[The publication module](../source/sebmono/build/publication.py) serializes writers with a per-output lock.
It stages files, records backups in `.sebmono/pending/` and replaces outputs only after the build succeeds.
After an interruption, rerun the same command to recover the previous complete set before publication.
Preserve the journal until recovery is complete.
Use `--clean` to bypass reuse for the selected faces.
If a design edit conflicts with a changed master, resolve the saved point mapping before rebuilding.
