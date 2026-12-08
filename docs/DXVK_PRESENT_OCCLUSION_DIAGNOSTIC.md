# DXVK D3D11 Present-Occlusion Diagnostic

> Historical source diagnostic procedure (completed December 8, 2026).
> Runtime mechanism and follow-up implementation verification are documented in
> DXVK_PRESENT_RUNAWAY_RUNTIME_FINDINGS_2026-12-08.md and
> DXVK_OCCLUSION_BACKPRESSURE_RUNTIME_RESULT_2026-12-08.md.
> This historical procedure is not a request for another run. The temporary
> Steam Launch Options must be restored by Reason.


## Purpose and source identity

This is a one-run diagnostic for Shape of Dreams (Steam AppID 2444750). It
answers whether the application continues high-rate D3D11 rendering while DXVK
returns `DXGI_STATUS_OCCLUDED` after XWayland focus loss.

Target source is exactly GloriousEggroll/dxvk commit
`ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`, recorded by the installed
GE-Proton11-17 payload at `files/lib/wine/dxvk/version`. Do not apply this patch
to a different DXVK tree without re-review.

## Verified static path

1. `Presenter::acquireNextImage()` calls `recreateSwapChain()` when the old
   acquire status is not successful or no swapchain exists.
2. A zero extent returns `VK_NOT_READY`; a lost/out-of-date surface is softened
   to `VK_NOT_READY`. The exact source logs `Surface does not allow swapchain
   creation` for this case.
3. `D3D11SwapChain::PresentImage()` runs `EndFrame()` and `ExecuteFlush()`
   before `acquireNextImage()`.
4. A `VK_NOT_READY` result returns `DXGI_STATUS_OCCLUDED` before the DXVK
   compositor/present worker is queued.
5. The present worker contains DXVK's present-wait and target-time pacing.
   Therefore that pacing is not reached by the unavailable-image Present call.

This proves the candidate path statically. It does not prove the game's runtime
call rate; the patch measures that missing fact.

## Instrumentation

`patches/dxvk-v3.2-24-d3d11-present-occlusion-diagnostic.patch` changes only
`src/d3d11/d3d11_swapchain.{h,cpp}`. It adds relaxed atomic counters for:

- D3D11 `Present` calls;
- render flushes immediately before image acquisition;
- `S_OK`, `DXGI_STATUS_OCCLUDED`, and other HRESULT returns.

It emits `SODDIAG d3d11-present` on an HRESULT transition and then no more than
once per second per swapchain. Records include elapsed_ms for calculating
real call frequency. The first startup interval may be too short to interpret.
It neither delays, retries, changes the return
value, changes frame-latency signaling, nor adds Vulkan API tracing.

`tools/summarize_present_diagnostic.py` parses only those bounded records.

## Post-build deployment blocker (verified 2026-12-08)

Installed GE-Proton11-17 calls setup_prefix() on a normal Steam
waitforexitandrun launch, and its DXVK install loop unconditionally copies
d3d11.dll into the app's prefix. Therefore step 3 followed by a standard
Steam Play launch would overwrite the diagnostic DLL before gameplay.

Historical note: a temporary runinprefix launch skips GE-Proton's copy, but
also skips native DXVK DLL override configuration. The tested one-shot launcher
therefore installed the prefix DLL *after* Steam's setup and passed native
d3d11=n and dxgi=n overrides explicitly. The initial launch without overrides
fell back to WineD3D and caused severe slowdown; it was aborted and restored.
See the dated runtime findings and backpressure result for successful runs.
This procedure has already been completed; do not repeat it by default.

## Future authorized procedure

This section is a procedure proposal, not authorization to act.

1. With the game stopped, verify the exact Proton tool directory, target DXVK
   source SHA, prefix path, and SHA-256 of the prefix's active `d3d11.dll`.
   Preserve a byte-identical backup outside the prefix and record its hash.
2. Build only this exact DXVK revision with the diagnostic patch. Verify the
   produced `d3d11.dll` identity; do not alter `dxgi.dll`.
3. Substitute only that one DLL in the AppID 2444750 prefix while the game is
   stopped. Keep the original beside the verified backup, never delete it.
4. For one launch, retain the existing `DXVK_CONFIG=dxvk.maxFrameRate=171` and
   `WINEDEBUG=+timestamp,+pid,+tid,+focus`. Set `DXVK_LOG_PATH` to a fresh
   dedicated diagnostic directory so the game process's DXVK log is separate.
   Do not enable a Vulkan API dump or a Steam overlay.
5. Record a 3--5 second focused calibration, perform one xterm focus-loss
   reproduction, keep it hidden for 3--5 seconds, then refocus and exit. Keep
   the existing DRM sampler running unchanged.
6. Restore the exact original `d3d11.dll` before any normal launch, verify its
   SHA-256 against the pre-test value, and preserve the three logs and backup.

## Interpretation

| Result | Meaning |
| --- | --- |
| `occluded` and `pre_acquire_flushes` both rise rapidly while GPU work is high | Unity/game code is repeatedly calling Present and its completed rendering is still being flushed before DXVK returns `DXGI_STATUS_OCCLUDED`. This establishes mechanism A. |
| Focused calibration is near the configured cap, while hidden occluded calls/flushes greatly exceed 171/s | DXVK's configured pacing is bypassed on the unavailable-image path. The renderer is not paced by normal present handling. |
| `occluded` rises but `pre_acquire_flushes` does not, while GPU remains high | Investigate a non-swapchain submission path before blaming Unity's normal Present loop; this is the only result that materially supports B. |
| No rapid `occluded` result despite the known surface message | The source path differs at runtime; capture the raw SODDIAG lines before expanding scope. |
| A is established but Wine activation still needs attribution | Run one separate, short `+msg` capture filtered after collection for the game HWND's `WM_ACTIVATEAPP`, `WM_ACTIVATE`, `WM_SETFOCUS`, and `WM_KILLFOCUS`. Do not enable it in the first run. A correct deactivate message makes C unlikely; a contradictory activation requires Wine focus-path investigation. |

## Cost and risk

The diagnostic adds two relaxed atomic increments on a normal Present path and
one bounded log summary per second plus state transitions. The expected output
is roughly one short line per second per active D3D11 swapchain, rather than a
per-call or per-Vulkan-call trace. It may slightly perturb timing, so results
are evidence of call/flush state, not a performance acceptance result.

The only future live mutation is temporary replacement of one prefix-local DLL.
The original hash-verified DLL must be restored before normal use. No Steam,
Hyprland, installed Proton, RADV, or game-directory file changes are required.
