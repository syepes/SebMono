# SebMono licenses

Copyright (c) 2026, Sebastian YEPES (original SebMono software).

| Component | License |
| --- | --- |
| Original Python engine, CLI, build and QA tools, Rust geometry crate and their tests | [Apache License 2.0](crates/geometry/LICENSE-APACHE) |
| Design Studio integration, browser interface and combined application with Fontra | [GNU GPL version 3](vendor/fontra/FONTRA-LICENSE.txt) |
| SebMono font design, masters, layout, editable font exports, desktop and web fonts | [SIL Open Font License 1.1](design/OFL.txt) |

The engine and tools in `sebmono/` outside `sebmono/studio/` and the code in `crates/geometry/` are available separately under Apache 2.0.
The Python distribution includes both the engine and Studio integration.
The combined Studio application is distributed under GPLv3, with the original Apache terms retained for the reusable engine files.
The bundled Fontra wheel, corresponding source and license are in `vendor/fontra/`.

The font copyright notices credit Renzhi Li and Sebastian YEPES for the original work and SebMono modifications respectively.
Keep both notices and the OFL with distributed font data.
Third-party dependencies and comparison fonts retain their own licenses and credits.
