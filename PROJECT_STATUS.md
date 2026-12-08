# ShapeOfDreams-XWaylandFocus - Project Status

## Current milestone

Correct the native Wine-Wayland diagnostic so one controlled capture can
distinguish Wine foreground handling, outer DXGI occlusion, inner D3D11
presentation, fullscreen-to-windowed transitions, and failed frame pacing.
Review the source-only outer-occlusion candidate's state lifetime without
changing the verified XWayland implementation or any installed tool.

## Product state

PRODUCT INCOMPLETE — the original product goal is to eliminate Shape of
Dreams' background GPU runaway under both XWayland and native Wine Wayland.
XWayland is runtime-verified fixed. Native Wayland still requires the
owner-authorized diagnostic capture and, if its signature supports the
candidate, a separate build/deployment/runtime acceptance stage.

## Allowance checkpoint — 2026-12-08

The five-hour allowance guard stopped engineering at 90%. The corrected
diagnostic patch, candidate patch, two-DLL procedure, parser rate support, and
structural tests are preserved. Before the stop, the full then-current
lightweight suite passed all 14 tests; both patch stacks also dry-ran cleanly
against pinned DXVK `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`, and the
verified XWayland patch blob remained unchanged from incoming checkpoint
`04e671eee06fabc0c9968bbc4e449d5fbe528739`.

During final review, source inspection confirmed DXVK uses separate
`d3d11.log` and `dxgi.log` sinks. A new test requiring the summarizer to accept
and merge both files was added immediately before the guard, but it was not run
and the parser/runbook implementation was not updated. This is useful WIP, not
a completed diagnostic. No tests were run after that test was added.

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
The first version could lose backpressure after DXGI called
`SetFullscreenState(FALSE)` because the next frame became windowed. The
revised private interface forwards foreground plus fullscreen-occlusion state.
D3D11 arms its latch only after a real fullscreen occlusion, retains it while
the hidden swapchain becomes windowed, and clears it before the first
foreground inner present. A windowed/borderless start does not arm the latch,
avoiding a global non-foreground throttle. It still reuses the single existing
50 ms pre-flush gate, so outer and `VK_NOT_READY` conditions do not stack
delays. This remains an unbuilt, unverified candidate.

## Corrected diagnostic milestone — 2026-12-08

- The diagnostic patch now extends both bounded record families with measured
  `elapsed_ns`; the parser calculates actual call and flush rates.
- Outer DXGI records independently count/snapshot `m_descFs.Windowed`, Win32
  foreground state, raw `wsi::isOccluded()`, minimization, and final outer
  `HRESULT`. The existing D3D11 counters retain inner results, flushes, and
  configured target FPS.
- State changes as well as result changes trigger a bounded record, allowing a
  fullscreen occlusion followed by DXGI's forced windowed transition to be
  observed without per-frame logging.
- The future build/staging procedure requires matching x64 `d3d11.dll` and
  `dxgi.dll` from one pinned checkout and patch set, verifies PE architecture,
  imports, exports, versions, and hashes, and installs only into a separately
  named `GE-Proton11-17-SoD-NativeDiag` derivative. Rollback selects
  `GE-Proton11-17-SoD-Fix` and removes only that temporary derivative.
- Structural verification before the final multi-log test was added: the full
  lightweight suite passed, 14 tests total. Fresh exact-source dry-runs applied
  the unchanged XWayland patch followed by the
  corrected diagnostic patch, and separately the XWayland patch followed by
  the revised candidate, to DXVK
  `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`.
- BUILT: no. INSTALLED/DEPLOYED: no. GAME LAUNCHED: no. NATIVE-WAYLAND
  RUNTIME VERIFIED: no. The existing installed XWayland tool was not modified.

## Current owner

Forge.

## Next action

One potential next action: resume this same milestone by implementing
multi-file summarization for separate `d3d11.log` and `dxgi.log` inputs,
updating the runbook invocation, and running the lightweight verification.
Only after that checkpoint may Reason separately authorize the two-DLL build,
temporary-tool installation, and controlled capture. Steam was not restarted,
the selection and launch options were not changed, and no game run occurred.

## Important constraints

- Forge owns /home/reason/Projects/ForgeProjects/ShapeOfDreams-XWaylandFocus.
- Exchange committed work through handoff.
- Mirror every meaningful checkpoint to the GitHub remote named github.
- A complete checkpoint requires local HEAD, handoff, and github to have the same full SHA.
- Preserve meaningful work with commits/checkpoints before switching agents.
