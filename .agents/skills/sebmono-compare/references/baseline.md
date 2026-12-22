# SebMono comparison baseline

The comparison uses regular upright faces at weight 400 in a 960 px text area with no tracking or padding.
The first two column counts use a fixed font size.
The last column resizes each face to an x-height of 8.736 px, matching SebMono at 16 px.
These are geometry estimates before pixel rounding, terminal settings or fallback.

| Face | Cell (em) | Cell at 16 px | x at 16 px | Cols at 14 px | Cols at 16 px | Cols at equal x-height |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SebMono Nano | 0.4160 | 6.656 | 8.74 | 164 | 144 | 144 |
| SebMono Nano Code | 0.4160 | 6.656 | 8.74 | 164 | 144 | 144 |
| SebMono Micro | 0.4300 | 6.880 | 8.74 | 159 | 139 | 139 |
| SebMono Micro Code | 0.4300 | 6.880 | 8.74 | 159 | 139 | 139 |
| SebMono Slim | 0.4750 | 7.600 | 8.74 | 144 | 126 | 126 |
| SebMono Slim Code | 0.4750 | 7.600 | 8.74 | 144 | 126 | 126 |
| SebMono Compact | 0.4950 | 7.920 | 8.74 | 138 | 121 | 121 |
| SebMono Compact Code | 0.4950 | 7.920 | 8.74 | 138 | 121 | 121 |
| SebMono Comfortable | 0.5150 | 8.240 | 8.74 | 133 | 116 | 116 |
| SebMono Comfortable Code | 0.5150 | 8.240 | 8.74 | 133 | 116 | 116 |
| OpenMono ExtraCondensed | 0.4880 | 7.808 | 8.32 | 140 | 122 | 117 |
| Iosevka | 0.5000 | 8.000 | 8.32 | 137 | 120 | 114 |
| Victor Mono | 0.5455 | 8.727 | 8.99 | 125 | 110 | 113 |
| IBM Plex Mono | 0.6000 | 9.600 | 8.26 | 114 | 100 | 94 |
| OpenMono | 0.6000 | 9.600 | 8.32 | 114 | 100 | 95 |
| Intel One Mono | 0.6140 | 9.824 | 7.44 | 111 | 97 | 83 |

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
| SebMono Nano | 1.0.0 | 1000 | 416 | 546 | 695 | 1200 | 7,730 | 0 | 20 | none |
| SebMono Nano Code | 1.0.0 | 1000 | 416 | 546 | 695 | 1200 | 7,730 | 20 | 20 | none |
| SebMono Micro | 1.0.0 | 1000 | 430 | 546 | 695 | 1200 | 7,730 | 0 | 20 | none |
| SebMono Micro Code | 1.0.0 | 1000 | 430 | 546 | 695 | 1200 | 7,730 | 20 | 20 | none |
| SebMono Slim | 1.0.0 | 1000 | 475 | 546 | 695 | 1200 | 7,730 | 0 | 20 | none |
| SebMono Slim Code | 1.0.0 | 1000 | 475 | 546 | 695 | 1200 | 7,730 | 20 | 20 | none |
| SebMono Compact | 1.0.0 | 1000 | 495 | 546 | 695 | 1220 | 7,730 | 0 | 20 | none |
| SebMono Compact Code | 1.0.0 | 1000 | 495 | 546 | 695 | 1220 | 7,730 | 20 | 20 | none |
| SebMono Comfortable | 1.0.0 | 1000 | 515 | 546 | 695 | 1250 | 7,730 | 0 | 20 | none |
| SebMono Comfortable Code | 1.0.0 | 1000 | 515 | 546 | 695 | 1250 | 7,730 | 20 | 20 | none |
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
8c838ddfbc97c0c7d59c3fd450cc9284c77f4aa72b9ef9c53dea8fd3f3df593a  SebMonoNano-Regular.ttf
79e2f212402d318577b1f85b224062a0daf212123671b878d575cc34d96b6137  SebMonoNanoCode-Regular.ttf
1ce1ab5179f94eacf1a5a4387f85455523d89a4cd97e67dc55954995ae4c6c05  SebMonoMicro-Regular.ttf
5d2bfbcecba2658bf9c91c32723438896d721c4f16da2d4ac4ae931fc94dec85  SebMonoMicroCode-Regular.ttf
9e5c99a7bb0f549b6c2a414dde2c94fe288a91abf599c9a91c8812fe2792163d  SebMonoSlim-Regular.ttf
3ccc9ee9d0cd93639b8a9aaf016460f8edb8e7fed1ff31ea45cf39455a4dd86f  SebMonoSlimCode-Regular.ttf
074a530eb4938e727407adfc98a365fa32125d2f41946af3fb6434ff1336a1f1  SebMonoCompact-Regular.ttf
2cc523c986fb522c6edac48c80ae0ce0caaac3b31f0ba133fa1d6b62bfdae8d6  SebMonoCompactCode-Regular.ttf
ffcadd1fe8d921f4874f8e19888c324782937759fc168b545a67d791ddfaced9  SebMonoComfortable-Regular.ttf
b6d6f8c15c3b14bf083be4a65db09705b723bd00e4983f2b48b52f043da426c6  SebMonoComfortableCode-Regular.ttf
22c749bcbcc19d722b507526f151a03c5e607e6c93b180323fc40fcd6ac2d96c  OpenMono ExtraCondensed.woff2
db35ae7ff45e7db873a07da4d7d7a08627ab723048807f9172043d1b49140bf1  Iosevka.woff2
0c6b5c10fc03dee582d3983f6cad6dbed9d2f89a55b9e2dfc5fc70ce9db9538d  Victor Mono.otf
372fe8f8a459baef84ee346b0a478084e80c46bd299a0c27bcb0f3412f5a9d28  IBM Plex Mono.otf
1336a5d2d8f1b57c29e41d6c061c5298a1c2d5843271334c07b15b77da58da2a  OpenMono.woff2
ca7968fea6381d0cfa91ab8f70d50a9fb256867fbe63170aa24bb5afe68532a9  Intel One Mono.otf
~~~
