# SebMono comparison baseline

The comparison uses regular upright faces at weight 400 in a 960 px text area with no tracking or padding.
The first two column counts use a fixed font size.
The last column resizes each face to an 8.32 px x-height, matching SebMono at 16 px.
These are geometry estimates before pixel rounding, terminal settings or fallback.

| Face | Cell (em) | Cell at 16 px | x at 16 px | Cols at 14 px | Cols at 16 px | Cols at equal x-height |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SebMono Nano | 0.4160 | 6.656 | 8.32 | 164 | 144 | 144 |
| SebMono Nano Code | 0.4160 | 6.656 | 8.32 | 164 | 144 | 144 |
| SebMono Micro | 0.4300 | 6.880 | 8.32 | 159 | 139 | 139 |
| SebMono Micro Code | 0.4300 | 6.880 | 8.32 | 159 | 139 | 139 |
| SebMono Slim | 0.4750 | 7.600 | 8.32 | 144 | 126 | 126 |
| SebMono Slim Code | 0.4750 | 7.600 | 8.32 | 144 | 126 | 126 |
| SebMono Compact | 0.4950 | 7.920 | 8.32 | 138 | 121 | 121 |
| SebMono Compact Code | 0.4950 | 7.920 | 8.32 | 138 | 121 | 121 |
| SebMono Comfortable | 0.5150 | 8.240 | 8.32 | 133 | 116 | 116 |
| SebMono Comfortable Code | 0.5150 | 8.240 | 8.32 | 133 | 116 | 116 |
| OpenMono ExtraCondensed | 0.4880 | 7.808 | 8.32 | 140 | 122 | 122 |
| Iosevka | 0.5000 | 8.000 | 8.32 | 137 | 120 | 120 |
| Victor Mono | 0.5455 | 8.727 | 8.99 | 125 | 110 | 118 |
| IBM Plex Mono | 0.6000 | 9.600 | 8.26 | 114 | 100 | 99 |
| OpenMono | 0.6000 | 9.600 | 8.32 | 114 | 100 | 100 |
| Intel One Mono | 0.6140 | 9.824 | 7.44 | 111 | 97 | 87 |

## Font metrics and operator behavior

UPM means units per em.
Cell is the shared advance of printable ASCII including space.
The x and cap heights come from OS/2, and line is hhea ascent minus descent plus line gap.
All four metrics are in each font's own units.
Mapped counts Unicode code points in the preferred cmap.

HarfBuzz shapes each operator separately with calt, liga and clig switched off and then on.
Changed counts operators whose glyph IDs differ.
Aligned counts operators that keep one nonmissing glyph, cluster and cell per character in both runs.
Missing lists unmapped code points in the accent and terminal probe.

~~~text
-> <- => <= >= == != === !== /= |> <| <=> <-> <> && || ++ -- ::
ÀÉçÿñ é 10⁻³ │└─┐█▂✓→
~~~

| Face | Version | UPM | Cell | x | Cap | Line | Mapped | Changed | Aligned | Missing |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| SebMono Nano | 1.0.0 | 1000 | 416 | 520 | 695 | 1200 | 7,730 | 0 | 20 | none |
| SebMono Nano Code | 1.0.0 | 1000 | 416 | 520 | 695 | 1200 | 7,730 | 20 | 20 | none |
| SebMono Micro | 1.0.0 | 1000 | 430 | 520 | 695 | 1200 | 7,730 | 0 | 20 | none |
| SebMono Micro Code | 1.0.0 | 1000 | 430 | 520 | 695 | 1200 | 7,730 | 20 | 20 | none |
| SebMono Slim | 1.0.0 | 1000 | 475 | 520 | 695 | 1200 | 7,730 | 0 | 20 | none |
| SebMono Slim Code | 1.0.0 | 1000 | 475 | 520 | 695 | 1200 | 7,730 | 20 | 20 | none |
| SebMono Compact | 1.0.0 | 1000 | 495 | 520 | 695 | 1220 | 7,730 | 0 | 20 | none |
| SebMono Compact Code | 1.0.0 | 1000 | 495 | 520 | 695 | 1220 | 7,730 | 20 | 20 | none |
| SebMono Comfortable | 1.0.0 | 1000 | 515 | 520 | 695 | 1250 | 7,730 | 0 | 20 | none |
| SebMono Comfortable Code | 1.0.0 | 1000 | 515 | 520 | 695 | 1250 | 7,730 | 20 | 20 | none |
| OpenMono ExtraCondensed | 1.001 | 1000 | 488 | 520 | 690 | 1250 | 3,527 | 16 | 20 | U+2713 |
| Iosevka | 34.9.2 | 1000 | 500 | 520 | 735 | 1250 | 7,762 | 16 | 20 | none |
| Victor Mono | 1.560 | 1100 | 600 | 618 | 800 | 1550 | 1,267 | 18 | 20 | U+2713 |
| IBM Plex Mono | 2.005 | 1000 | 600 | 516 | 698 | 1300 | 1,047 | 0 | 20 | U+207B |
| OpenMono | 1.001 | 1000 | 600 | 520 | 690 | 1250 | 3,527 | 16 | 20 | U+2713 |
| Intel One Mono | 1.500 | 1000 | 614 | 465 | 655 | 1380 | 1,116 | 1 | 20 | U+207B |

## Input files

SHA-256 identifies the exact desktop faces and compiled reference samples used for this run.
Regenerate with the comparison skill after an intentional baseline change.

~~~text
3d4223c14efb6cbe83ad3678b1976862fdce2c01b624245f68e97d54ba79b1e6  SebMonoNano-Regular.ttf
87f34a5ea76074670ab9bb4e9b5e0f340043e3f15233df9893a173ac6029f6a3  SebMonoNanoCode-Regular.ttf
f8b927380efce6c35cbbc004bef63144e294d07ce4da6b5e621ca62a4d4842ae  SebMonoMicro-Regular.ttf
d73a4b375c82fa65ff9a2656207115a36b8fd69909780a38fcbbe69d2e1b0f13  SebMonoMicroCode-Regular.ttf
f1ca452e32980339d2389e22f44a106d1434369dff7e58b6e918e5d5b8c65486  SebMonoSlim-Regular.ttf
82d635164ce4433223f0fd48f7503aac18fc0022dee1e8fc00c743fd7ceaeb89  SebMonoSlimCode-Regular.ttf
1f6e7d32d4183459cdc25ae42a2690a115676047f56ce2ebf39cc6f452f7ece5  SebMonoCompact-Regular.ttf
67bbb4f39534174fb8e6a833e63c6daa362743c8388676a21afce9ce84e252e7  SebMonoCompactCode-Regular.ttf
22c81067f3e378724f93f8b100d3343ec45bf946715cce381241da29446284ac  SebMonoComfortable-Regular.ttf
52e5e4361e0d841aa96591a9feab9ae647110de18565005a9bbddefc6c29ffb1  SebMonoComfortableCode-Regular.ttf
22c749bcbcc19d722b507526f151a03c5e607e6c93b180323fc40fcd6ac2d96c  OpenMono ExtraCondensed.woff2
db35ae7ff45e7db873a07da4d7d7a08627ab723048807f9172043d1b49140bf1  Iosevka.woff2
0c6b5c10fc03dee582d3983f6cad6dbed9d2f89a55b9e2dfc5fc70ce9db9538d  Victor Mono.otf
372fe8f8a459baef84ee346b0a478084e80c46bd299a0c27bcb0f3412f5a9d28  IBM Plex Mono.otf
1336a5d2d8f1b57c29e41d6c061c5298a1c2d5843271334c07b15b77da58da2a  OpenMono.woff2
ca7968fea6381d0cfa91ab8f70d50a9fb256867fbe63170aa24bb5afe68532a9  Intel One Mono.otf
~~~
