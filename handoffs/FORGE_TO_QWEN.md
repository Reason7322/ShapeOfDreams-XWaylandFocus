# Forge -> Qwen Handoff

## 2026-12-08 — source-only DXVK present-occlusion diagnostic prepared

- Original deliverable: establish whether the XWayland focus transition permits
  unpaced Unity/D3D11 rendering after DXVK loses its swapchain.
- Authorized milestone: static source inspection and preparation only. No game
  launch, build, Proton/prefix modification, Steam/Hyprland change, or live
  capture occurred.
- Exact installed source identity: GE-Proton11-17's
  `files/lib/wine/dxvk/version` pins DXVK
  `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6` (v3.2-24).
- Finding: `D3D11SwapChain::PresentImage` calls `EndFrame` and
  `ExecuteFlush` before `Presenter::acquireNextImage`. Its `VK_NOT_READY`
  result returns `DXGI_STATUS_OCCLUDED`; no presenter frame is queued, so its
  normal present-worker timing wait is not entered for that call.
- Prepared: a minimal patch that reports one bounded summary per second and on
  result transitions, plus a parser and exact future install/reproduction/
  rollback procedure. See `patches/` and `docs/`.
- Remaining acceptance: Reason must authorize a single controlled test. The
  eventual logs must show whether high-rate `DXGI_STATUS_OCCLUDED` calls also
  have matching pre-acquire render flushes.
- One potential next action: after approval, build the exact DXVK revision and
  substitute only the instrumented `d3d11.dll` for one controlled run, with a
  verified backup and restore.
