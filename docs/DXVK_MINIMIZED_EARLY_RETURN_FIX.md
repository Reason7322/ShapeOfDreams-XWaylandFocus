# DXGI minimized early-return correction — design, risks, verification plan

Status: CODED + BUILT (offline). NOT DEPLOYED. NOT RUNTIME-VERIFIED.

## The change

`patches/dxvk-v3.2-24-dxgi-minimized-early-return.patch` replaces the
swap-effect-conditional minimized gate in `DxgiSwapChain::PresentBase`
(`src/dxgi/dxgi_swapchain.cpp`, pristine line 351) with:

```cpp
if (wsi::isMinimized(m_window))
  return DXGI_STATUS_OCCLUDED;
```

Stack order: verified XWayland base patch
(`dxvk-v3.2-24-d3d11-occluded-present-backpressure.patch`, SHA-256
`0abb3a5e...fe3b7e`, unchanged) then this one-line fix. The abandoned
outer-occlusion latch candidate
(`dxvk-v3.2-24-d3d11-outer-occlusion-backpressure-candidate.patch`) is
untouched and remains mutually exclusive with this fix.

Rationale (from the RUN2 evidence, `PROJECT_STATUS.md` 2026-12-09): the
runaway began when swapchain recreation moved the game off the
DISCARD/SEQUENTIAL effects, so the upstream minimized early return stopped
firing and hidden presents ran the full Vulkan pipeline at 200-370/s with
collapsed present-timing feedback. The fix removes the effect dependency so
the hidden state (`minimized=1` in every observed hidden record) again
bypasses the pipeline entirely. The gate is stateless (re-evaluated per
Present call): nothing to arm, nothing to stick, no foreground input, no
added foreground latency.

## Compatibility risk: deviation from documented Windows DXGI behavior

Returning `DXGI_STATUS_OCCLUDED` for a **minimized flip-model swapchain**
is not documented Windows DXGI behavior. Windows DXGI itself limits its
minimized early return to the legacy DISCARD/SEQUENTIAL effects, and flip
swapchains are expected to surface occlusion through other mechanisms
(e.g. `SetFullscreenState`/occlusion events). This fix deliberately makes
DXVK report classic occlusion semantics for flip-model swapchains as well.

Consequences to watch:

- An engine that keys rendering decisions on swap-effect-specific occlusion
  semantics could behave differently while minimized (for example, skipping
  renders it otherwise would have attempted, or resynchronizing its frame
  clock on the first `S_OK` after restore).
- Empirical mitigation: the pre-recreation hidden phase of the native session
  ran with exactly this early return (~18 occluded returns/s for many
  minutes) and the game remained healthy; Sol's XWayland validation observed
  19 occluded presents/s at 44-50 W hidden GPU power. This is precedent, not
  proof, for the recreated swapchain.

## Frame-latency synchronization check (source inspection)

`D3D11SwapChain::SyncFrameLatency` (`src/d3d11/d3d11_swapchain.cpp`) is only
reached from `D3D11SwapChain::Present`. The DXGI-level early return happens
before that function is entered, so while minimized:

- the frame-latency Win32 semaphore (`m_frameLatencyEvent`, initial count =
  configured latency, exposed via `GetFrameLatencyEvent`) is **not
  released**; an application that waits on it while minimized blocks until
  restore;
- `m_frameId` is not incremented, so no latency accounting drifts;
- after un-minimize, the first normal Present waits on the existing signal,
  the GPU callback releases the semaphore when the awaited frame completes,
  and pacing resumes. No stuck state is possible because the gate has no
  state.

This semaphore starvation is inherent to the upstream early return and was
already exercised by the pre-recreation phase without observed deadlock; the
fix widens its exposure to flip-model swapchains. A refocus hang in the
verification capture would be the signal to revisit this path.

## Restore behavior

Un-minimize sets `WS_MINIMIZE` off; the next Present evaluates
`wsi::isMinimized(m_window) == false` and takes the normal path including
`UpdateTargetFrameRate`, monitor statistics, and the unchanged
fullscreen-occlusion branch (`!m_descFs.Windowed && wsi::isOccluded` ->
`SetFullscreenState(FALSE)` + `DXGI_STATUS_OCCLUDED`). Windowed games (the
observed case, `windowed=1`) never enter that branch.

## Known limitations

1. **The diagnostic patch cannot stack on top of this fix.** Its hunk
   overlaps the very early-return line being changed. An instrumented
   capture requires regenerating a combined diagnostic+fix patch (or
   applying both edits to one tree and re-emitting). The DLLs built from
   this stack contain **no SODDIAG records**; a capture using them relies on
   GPU power and observable behavior only.
2. The fix covers hidden states that set `WS_MINIMIZE`. Every observed
   hidden record had `minimized=1`; a hidden-without-minimize state (if one
   exists under native Wayland) would not be throttled.
3. Why hidden presents settled at 200-370/s instead of fully uncapped is
   bypassed, not explained (driver present-timing behavior on hidden
   surfaces; see RUN2 analysis).
4. Nothing here is runtime-verified. Compilation is not behavior.

## Proposed runtime verification (requires owner authorization)

1. Build identity: the pair below, staged only into a new separately named
   temporary derivative using the existing two-DLL procedure
   (`docs/NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md`), verifying PE architecture,
   exports, and hashes against `.local/build/receipts/dxvk-fix-SHA256SUMS`.
   Rollback = select `GE-Proton11-17-SoD-Fix` and remove the temporary
   derivative.
2. Confirm the game is actually foreground and un-minimized before starting.
3. Run the 8 s focused / 12 s other-workspace / 8 s refocused protocol with
   GPU power sampled throughout (LACT unchanged; read-only sampling).
4. Success criteria: hidden-phase GPU power back to the ~44-50 W band with
   no ~340 W runaway; no presents succeeding while hidden (observable via
   power/behavior with these DLLs; via SODDIAG only after limitation 1 is
   resolved); foreground resumes at ~171/s; refocus shows no hang, black
   screen, or frame-latency stall.

## Built artifacts (offline)

- Workspace: `.local/build/dxvk-fix-src` (isolated copy of the diag source
  tree, reverted to pristine `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`,
  base patch + this fix applied with GNU `patch --forward --batch -p1`;
  `git apply` is unusable in these trees due to a pre-existing broken
  submodule symlink).
- Output: `.local/build/dxvk-fix-src/out/dxvk-shapeofdreams-native-wayland-fix/x64/`
  - `d3d11.dll` SHA-256 `35023cacc7209928870d367f476a394b0e2152c8b183bf9895cc4d42f8f6d388`
  - `dxgi.dll` SHA-256 `d33235cc0984626b9c9b4b90c122ebd1d92cfbb4e283d5ba97b4c81275eca2e1`
- Both PE32+ x86-64 DLL; export surfaces verified identical to the
  diag-built reference pair (dxgi: `CreateDXGIFactory`,
  `CreateDXGIFactory1`, `CreateDXGIFactory2`, `DXGIDeclareAdapterRemovalSupport`,
  `DXGIGetDebugInterface1`; d3d11: `D3D11CreateDevice`,
  `D3D11CreateDeviceAndSwapChain`, `D3D11On12CreateDevice`,
  `D3D11CoreCreateDevice`).
- Toolchain: system `x86_64-w64-mingw32-gcc` 16.2.1 via
  `build-win64.txt` cross-file, meson 1.12.1, release, stripped.
