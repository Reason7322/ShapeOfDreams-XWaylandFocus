# Forge -> Qwen Handoff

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
