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
| Cascadia Code | 0.5859 | 9.375 | 8.28 | 117 | 102 | 97 |
| IBM Plex Mono | 0.6000 | 9.600 | 8.26 | 114 | 100 | 94 |
| JetBrains Mono | 0.6000 | 9.600 | 8.80 | 114 | 100 | 100 |
| OpenMono | 0.6000 | 9.600 | 8.32 | 114 | 100 | 95 |
| Intel One Mono | 0.6140 | 9.824 | 7.44 | 111 | 97 | 83 |
| Fira Code | 0.6154 | 9.846 | 8.64 | 111 | 97 | 96 |
| Monaspace Neon | 0.6200 | 9.920 | 8.22 | 110 | 96 | 91 |
| Atkinson Hyperlegible Mono | 0.6320 | 10.112 | 7.94 | 108 | 94 | 86 |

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
| SebMono Nano | 1.1.0 | 1000 | 416 | 546 | 695 | 1200 | 7,746 | 0 | 20 | none |
| SebMono Nano Code | 1.1.0 | 1000 | 416 | 546 | 695 | 1200 | 7,746 | 20 | 20 | none |
| SebMono Micro | 1.1.0 | 1000 | 430 | 546 | 695 | 1200 | 7,746 | 0 | 20 | none |
| SebMono Micro Code | 1.1.0 | 1000 | 430 | 546 | 695 | 1200 | 7,746 | 20 | 20 | none |
| SebMono Slim | 1.1.0 | 1000 | 475 | 546 | 695 | 1200 | 7,746 | 0 | 20 | none |
| SebMono Slim Code | 1.1.0 | 1000 | 475 | 546 | 695 | 1200 | 7,746 | 20 | 20 | none |
| SebMono Compact | 1.1.0 | 1000 | 495 | 546 | 695 | 1220 | 7,746 | 0 | 20 | none |
| SebMono Compact Code | 1.1.0 | 1000 | 495 | 546 | 695 | 1220 | 7,746 | 20 | 20 | none |
| SebMono Comfortable | 1.1.0 | 1000 | 515 | 546 | 695 | 1250 | 7,746 | 0 | 20 | none |
| SebMono Comfortable Code | 1.1.0 | 1000 | 515 | 546 | 695 | 1250 | 7,746 | 20 | 20 | none |
| OpenMono ExtraCondensed | 1.001 | 1000 | 488 | 520 | 690 | 1250 | 3,527 | 16 | 20 | U+2713 |
| Iosevka | 34.9.2 | 1000 | 500 | 520 | 735 | 1250 | 7,762 | 16 | 20 | none |
| Victor Mono | 1.560 | 1100 | 600 | 618 | 800 | 1550 | 1,267 | 18 | 20 | U+2713 |
| Cascadia Code | 2407.024 | 2048 | 1200 | 1060 | 1420 | 2380 | 2,426 | 20 | 20 | U+207B |
| IBM Plex Mono | 2.005 | 1000 | 600 | 516 | 698 | 1300 | 1,047 | 0 | 20 | U+207B |
| JetBrains Mono | 2.304 | 1000 | 600 | 550 | 730 | 1320 | 1,363 | 20 | 20 | U+207B |
| OpenMono | 1.001 | 1000 | 600 | 520 | 690 | 1250 | 3,527 | 16 | 20 | U+2713 |
| Intel One Mono | 1.500 | 1000 | 614 | 465 | 655 | 1380 | 1,116 | 1 | 20 | U+207B |
| Fira Code | 6.002 | 1950 | 1200 | 1053 | 1377 | 2400 | 1,586 | 20 | 20 | none |
| Monaspace Neon | 1.400 (Monaspace Neon) | 2000 | 1240 | 1027 | 1460 | 2490 | 2,460 | 2 | 18 | none |
| Atkinson Hyperlegible Mono | 2.001 | 1000 | 632 | 496 | 668 | 1300 | 359 | 0 | 20 | U+207B U+2502 U+2514 U+2500 U+2510 U+2588 U+2582 U+2713 U+2192 |

## Input files

SHA-256 identifies the exact desktop faces and compiled reference samples used for this run.
Regenerate with the comparison skill after an intentional baseline change.

~~~text
aa6b90be8a59051e1d3e0308e576fc7bf3111a20ab94e919e7684adbcd5fbb5a  SebMonoNano-Regular.ttf
6f828482c642d2b515b62baa9357e0679261990f6820203eeb84f4f5e7e43888  SebMonoNanoCode-Regular.ttf
1984128f5d2485fec6ce3bd858c7b6209b7b5c65c4e23159ddc60f8d0f77d1e7  SebMonoMicro-Regular.ttf
87970d19b69df560f8aa21684bc22b163e561405a748ac4d808a676e163f7985  SebMonoMicroCode-Regular.ttf
b726c823209b1374528c057baf5906ca509bf466b5b7e31a99de4588ff6fdab6  SebMonoSlim-Regular.ttf
2c6638bdd3608965320de9df99f839f429efd55549ebc3dff2c68fb8847deee8  SebMonoSlimCode-Regular.ttf
025cab4b1eff715203c6965da292e8f4ba03599492c06055d29b85427020be23  SebMonoCompact-Regular.ttf
5eed177ed21ef48c2f51bd164562216ed264eb7dc64988810674fafbb8a21d68  SebMonoCompactCode-Regular.ttf
d69e6343d11bad6ad8b285969e48f77c22eafd8f3e20afef59fb5a68440e9505  SebMonoComfortable-Regular.ttf
96d4f37d7a11e1246167e64d4a861ff352390d615c4971db5304a9b84797a84a  SebMonoComfortableCode-Regular.ttf
22c749bcbcc19d722b507526f151a03c5e607e6c93b180323fc40fcd6ac2d96c  OpenMono ExtraCondensed.woff2
db35ae7ff45e7db873a07da4d7d7a08627ab723048807f9172043d1b49140bf1  Iosevka.woff2
0c6b5c10fc03dee582d3983f6cad6dbed9d2f89a55b9e2dfc5fc70ce9db9538d  Victor Mono.otf
55e460d6c9345a4769ed28fc9f01ecc2160a10e95080523f3d340a0d208288c8  Cascadia Code.woff2
372fe8f8a459baef84ee346b0a478084e80c46bd299a0c27bcb0f3412f5a9d28  IBM Plex Mono.otf
a9cb1cd82332b23a47e3a1239d25d13c86d16c4220695e34b243effa999f45f2  JetBrains Mono.woff2
1336a5d2d8f1b57c29e41d6c061c5298a1c2d5843271334c07b15b77da58da2a  OpenMono.woff2
ca7968fea6381d0cfa91ab8f70d50a9fb256867fbe63170aa24bb5afe68532a9  Intel One Mono.otf
a6ce59520b90e15d7062ffef214f94c8add5a4085c0bbb1683602ef227a4d1fe  Fira Code.woff2
6b6980f24d115e98e96b1a5d06a5a7fe6454de9b216d479a7e6923c0456a5f41  Monaspace Neon.woff2
3b916de5c5247c5fa9736aad6c2673f1b0b0381ab306dcddfcee4a184a842a51  Atkinson Hyperlegible Mono.woff2
~~~
