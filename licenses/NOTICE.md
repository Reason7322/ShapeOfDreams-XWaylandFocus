# Attribution and licensing notes

## Repository's own artifacts

The patch files, tools, tests, and documentation in this repository are
original engineering work produced during the Shape of Dreams Wayland fix
project (December 2026) by Forge, Qwen, and Sol. They are distributed under
the zlib/libpng license (see `../LICENSE`).

## Bundled and upstream components

The downloadable release `GE-Proton11-17-SoD-Fix` is a derivative of
GloriousEggroll's GE-Proton11-17 distribution. It retains all upstream
licensing; verbatim license texts shipped in the release archive are
reproduced here:

| Component | Rights holder | License | Text |
|---|---|---|---|
| Proton/Wine runtime (`files/`) | Valve Corporation | BSD-style redistribution terms | `valve-proton-LICENSE.txt` |
| DXVK v3.2-24 (source of the corrected DLLs) | Philip Rebohle, Joshua Ashton, Robin Kertels, Jeffrey Ellison, and DXVK contributors | zlib/libpng | `dxvk-LICENSE.txt` |
| Bundled fonts | Google Corporation, Red Hat, Inc., and others | SIL Open Font License 1.1 | `fonts-OFL.txt` |
| AV1 patent grant | Valve Corporation | Patent grant | `PATENTS.AV1.txt` |

## Contribution attribution

- **Forge** — XWayland occluded-present backpressure correction
  (`patches/dxvk-v3.2-24-d3d11-occluded-present-backpressure.patch`),
  runtime-verified in-game 2026-12-08.
- **Qwen** — native-Wayland DXGI minimized early-return v2 correction
  (`patches/dxvk-v3.2-24-dxgi-minimized-early-return-v2.patch`),
  runtime-verified 2026-12-09 (workspace-switch freeze eliminated).
- **Sol** — consolidation and verification of the final installation
  (2026-12-09).
- **Upstream** — Valve Corporation (Proton), GloriousEggroll (GE-Proton
  distribution), the DXVK authors.

This project is not affiliated with Valve, GloriousEggroll, or the DXVK
project. "GE-Proton11-17-SoD-Fix" is a descriptive tool identity, not a
trademark claim.
