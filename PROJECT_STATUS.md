# ShapeOfDreams-XWaylandFocus - Project Status

## Current milestone

Prepare the smallest native Wine-Wayland diagnostic necessary to distinguish
outer DXGI focus occlusion from the already-fixed XWayland unavailable-surface
path. The diagnostic patch and source checks are ready; no native-Wayland
build, installation, Steam change, or runtime capture has been authorized.

## Product state

PRODUCT INCOMPLETE — the native-Wayland root cause and correction require the
owner-authorized runtime capture documented below.

## Last known-good state

Sol's December 8 controlled runtime test verified the Forge backpressure patch
in-game: approximately 19 occluded presents/flushes per second and 44--50 W
hidden GPU power, with 171--172 successful foreground presents/sec on refocus.
The verified binary SHA-256 is
`86e43745ff10129b2292a3787ac8185455dc4949b559f0891054ff3eb647f600`.

Forge installed a separate Btrfs-reflinked derivative at
`/home/reason/.local/share/Steam/compatibilitytools.d/GE-Proton11-17-SoD-Fix`.
Its unique internal and display identity is `GE-Proton11-17-SoD-Fix`; only its
x64 DXVK `d3d11.dll` and `compatibilitytool.vdf` differ from the original
GE-Proton11-17 distribution. Offline integrity and metadata validation passed.
See `docs/GE_PROTON11_17_SOD_FIX_INSTALL.md`.

## Native Wine-Wayland investigation — 2026-12-08

Static source inspection establishes that the Proton Windows DXVK DLL uses
DXVK's Win32 WSI, not DXVK Native's Wayland WSI. Its fullscreen occlusion
predicate follows Wine's `GetForegroundWindow` state after 100 ms. DXGI can
therefore return `DXGI_STATUS_OCCLUDED` *after* a successful inner D3D11
present. The existing backpressure fix only responds to inner
`VK_NOT_READY`, so it deliberately does not throttle that separate path.

This is the most likely explanation for the native-Wayland workspace-switch
runaway, but there is no native-Wayland Present capture yet. Forge prepared
`patches/dxvk-v3.2-24-dxgi-present-return-diagnostic.patch`, which adds only
bounded outer-DXGI return/WSI-state logging. It is separate from the verified
XWayland patch and makes no pacing change. The parser and exact procedure are
in `docs/NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md`.

A source-only candidate is also prepared at
`patches/dxvk-v3.2-24-d3d11-outer-occlusion-backpressure-candidate.patch`.
It forwards DXGI's non-test fullscreen-occlusion state to D3D11 and reuses the
existing single pre-flush 50 ms gate. It is not a verified correction and must
not be built or used before the diagnostic confirms the relevant outer-DXGI
path.

## Current owner

Forge.

## Next action

Reason may separately authorize building the diagnostic DLL, installing it as
a new temporary compatibility tool, and conducting the short native-Wayland
capture documented in `docs/NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md`. Steam was
not restarted, the selection and launch options were not changed, and no
native-Wayland game run occurred during this milestone.

## Important constraints

- Forge owns /home/reason/Projects/ForgeProjects/ShapeOfDreams-XWaylandFocus.
- Exchange committed work through handoff.
- Mirror every meaningful checkpoint to the GitHub remote named github.
- A complete checkpoint requires local HEAD, handoff, and github to have the same full SHA.
- Preserve meaningful work with commits/checkpoints before switching agents.
