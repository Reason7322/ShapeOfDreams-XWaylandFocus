# Forge -> Qwen Handoff

## 2026-12-08 — Allowance checkpoint, multi-log parser WIP

- Five-hour allowance reached the 90% stop threshold. Engineering stopped;
  PRODUCT INCOMPLETE.
- Preserved completed source work: corrected bounded D3D11/DXGI instrumentation,
  elapsed-rate parser support, fullscreen-transition latch candidate, two-DLL
  diagnostic packaging/rollback procedure, and related structural tests.
- Verified before the final WIP addition: 14/14 lightweight tests passed; the
  diagnostic and candidate stacks dry-ran against exact DXVK
  `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`; the existing XWayland patch blob
  matched incoming checkpoint `04e671eee06fabc0c9968bbc4e449d5fbe528739`.
- Incomplete WIP: DXVK has separate `d3d11.log` and `dxgi.log` sinks. A test
  requiring the summarizer to accept both files was added but not run. The
  parser and runbook still accept/document one file, so a future capture could
  omit half the evidence.
- No build, installation, Steam/Hyprland change, game launch, or live-tool
  modification occurred.
- One potential next action: continue this same milestone by implementing and
  verifying multi-file log parsing, then update the two-log runbook invocation.

## 2026-12-08 — Native Wayland diagnostic and candidate corrected

- Original product goal: eliminate Shape of Dreams' background GPU runaway
  under XWayland and native Wine Wayland without changing unrelated games or
  system configuration. XWayland remains runtime-verified fixed; native
  Wayland remains PRODUCT INCOMPLETE pending one controlled capture.
- Authorized milestone completed source-only: corrected the existing
  diagnostic and candidate review findings. No build, installation, Steam
  change, game launch, or live-tool mutation occurred.
- Diagnostic: both inner D3D11 and outer DXGI records now include measured
  `elapsed_ns`. DXGI independently logs windowed, foreground, raw WSI-occluded,
  minimized, and outer-result dimensions on state/result transitions and at
  most once per second otherwise. The parser derives real call/flush rates and
  preserves support for older records.
- Candidate: replaced the per-frame fullscreen-only assignment with a latch
  armed only by a real fullscreen occlusion, retained across
  `SetFullscreenState(FALSE)` / windowed transition, and cleared before the
  first foreground inner present. Borderless/windowed starts intentionally do
  not arm it; evidence for that case must precede any broader policy. The
  existing single 50 ms pre-flush gate and `VK_NOT_READY` behavior are intact.
- Procedure: a future diagnostic tool must stage matching x64 `d3d11.dll` and
  `dxgi.dll` from one pinned build into the unique
  `GE-Proton11-17-SoD-NativeDiag` derivative, with PE architecture,
  imports/exports/version, hashes, parent integrity, atomic install, and
  two-DLL rollback checks.
- Offline evidence: the full lightweight suite passed, 14 tests total; both corrected
  patch stacks dry-ran cleanly against exact DXVK
  `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`. Final checkpoint integrity is
  recorded in the final Forge report.
- Remaining acceptance: the diagnostic binaries have not been compiled or
  installed and no native-Wayland capture exists. Candidate applicability
  requires successful inner presents plus fullscreen outer occlusion followed
  by the hidden fullscreen-to-windowed transition; a windowed-only successful
  path rejects this candidate.
- One potential next action: separately authorize the two-DLL diagnostic build,
  temporary-tool install, and 8 s focused / 12 s other-workspace / 8 s
  refocused capture in `docs/NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md`.

## 2026-12-08 — Native Wine-Wayland outer-DXGI diagnostic prepared

- Original deliverable: establish the native Wine-Wayland workspace-switch GPU
  runaway without repeating the successful XWayland investigation or altering
  the installed custom tool.
- Static finding: Proton's Windows `d3d11.dll` is compiled with DXVK Win32
  WSI. `Win32WsiDriver::isOccluded` follows `GetForegroundWindow` after a
  100 ms delay. `DxgiSwapChain::PresentBase` can still call the inner
  presenter successfully and only then return `DXGI_STATUS_OCCLUDED` for a
  fullscreen, non-foreground window. The verified XWayland fix only paces
  inner `VK_NOT_READY`, so it does not cover this possible focus-only route.
- Status: this is the leading source-supported mechanism, not a runtime
  conclusion. Available evidence has no native-Wayland Present return,
  flush-rate, or Wine focus trace. No Wine/DXVK runtime behavior was changed.
- Prepared: `patches/dxvk-v3.2-24-dxgi-present-return-diagnostic.patch` adds
  bounded outer-DXGI return, WSI-occluded, minimized, and configured-limit
  counters; it introduces no wait or return-value change. The existing
  summarizer now prints inner D3D11 and outer DXGI records separately.
- Prepared but not validated: the separate
  `dxvk-v3.2-24-d3d11-outer-occlusion-backpressure-candidate.patch` forwards
  the outer, non-test fullscreen-occlusion state through an optional private
  presenter interface. D3D11 then reuses its existing single 50 ms pre-flush
  gate, so outer focus and `VK_NOT_READY` cannot stack waits. It is an
  unbuilt source candidate, not a result or deployment recommendation.
- Source verification: four Python tests passed; the diagnostic patch applies
  cleanly to pristine DXVK `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`.
  No build, DLL install, Steam change, game launch, or GPU measurement ran.
- Remaining acceptance: an owner-authorized isolated diagnostic-tool build and
  8 s focused / 12 s different-workspace / 8 s refocused capture must measure
  both `SODDIAG` record families, Wine keyboard/window-state events, and GPU
  power/utilization. Procedure and decision table:
  `docs/NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md`.
- One potential next action: authorize that contained diagnostic build and
  native-Wayland capture; use the correction candidate only if its measured
  outer-DXGI signature supports it.

## 2026-12-08 — GE-Proton11-17-SoD-Fix installed offline-verified

- Original deliverable: install the Sol-runtime-verified backpressure DLL as a
  selectable, independent Steam compatibility tool without touching the
  original GE-Proton distribution or game selection.
- Authorized milestone completed: Btrfs reflinked
  `Proton-GE Latest` into
  `/home/reason/.local/share/Steam/compatibilitytools.d/GE-Proton11-17-SoD-Fix`,
  replaced only its x64 DXVK `d3d11.dll`, and set the unique Steam identity
  `GE-Proton11-17-SoD-Fix` in `compatibilitytool.vdf`.
- Installed x64 DLL SHA-256:
  `86e43745ff10129b2292a3787ac8185455dc4949b559f0891054ff3eb647f600`.
  The x86 `d3d11.dll`, x64 `dxgi.dll`, toolmanifest, and executable `proton`
  entrypoint remain preserved. Offline recursive diff found only the metadata
  and replaced x64 DLL differ from the base.
- Original GE-Proton aggregate layout/content hashes and original x64 DLL hash
  matched before and after installation. The derivative has different inodes
  for checked files; it is not hardlinked to the base.
- Steam was not restarted and its dropdown was not observed. No game selection,
  launch options, prefix, game files, or runtime state changed. Full receipt
  and rollback: `docs/GE_PROTON11_17_SOD_FIX_INSTALL.md`.
- Remaining acceptance: Reason may restart Steam, manually select the custom
  entry, and separately authorize a normal launch test. Sol's existing status
  says Reason must restore temporary diagnostic Steam launch options first.
- One potential next action: owner-authorized normal launch validation after
  Steam discovers the entry and Reason selects it.

## 2026-12-08 — source-only DXVK occluded-present backpressure prepared

- Original deliverable: prevent the confirmed XWayland unavailable-surface path
  from repeatedly flushing Shape of Dreams rendering at roughly 410 Hz.
- Authorized milestone: source-only DXVK fix and lightweight verification. No
  game launch, build, Proton/prefix modification, Steam/Hyprland change, or
  new live capture occurred.
- Exact installed source identity: GE-Proton11-17's
  `files/lib/wine/dxvk/version` pins DXVK
  `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6` (v3.2-24).
- Verified runtime evidence: the December 8 instrumented run recorded 5,445
  `DXGI_STATUS_OCCLUDED` returns over about 13.3 seconds, with matching
  pre-acquire flushes and 99.7% game graphics-engine use. It supersedes the
  old diagnostic-only milestone.
- Prepared: `patches/dxvk-v3.2-24-d3d11-occluded-present-backpressure.patch`.
  After `VK_NOT_READY`, the following Present probes swapchain recovery; if it
  remains unavailable, a 50 ms `std::this_thread::sleep_for` occurs before
  `EndFrame`/`ExecuteFlush`. Successful or non-`VK_NOT_READY` acquire outcomes
  clear the state. The bounded SODDIAG counters remain for comparison.
- Source verification: the patch applies cleanly to the exact source; Python
  static tests cover the pre-flush wait, unavailable-only condition, state
  reset, and no use of DXVK's busy-wait sleep helper. DXVK was not compiled.
- Remaining acceptance: Reason must separately authorize an exact-source build
  and temporary prefix-local x64 `d3d11.dll` replacement. Compare power, DRM
  engine utilization, occluded/flush rate, 171 FPS foreground pacing, and
  refocus recovery; restore and hash-verify the original DLL afterward.
- One potential next action: owner-authorized controlled build and runtime test
  following `docs/DXVK_OCCLUDED_PRESENT_BACKPRESSURE.md`.
