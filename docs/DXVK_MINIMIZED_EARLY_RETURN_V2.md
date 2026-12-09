# DXGI minimized early-return v2 — latency-safe gate

Status: CODED + BUILT (offline). Deployment script ready; the owner must
execute it (Qwen's sandbox is read-only under `~/.local/share/Steam`).
NOT RUNTIME-VERIFIED.

## Why v1 froze the game (failure analysis)

v1 (`dxvk-v3.2-24-dxgi-minimized-early-return.patch`) made the minimized
gate effect-agnostic: `if (wsi::isMinimized(m_window)) return
DXGI_STATUS_OCCLUDED;` inside `DxgiSwapChain::PresentBase`. NativeFixTest
froze the game immediately on every workspace switch (reproduced twice):
process alive, 132 threads, main thread sleeping in `ntsync_schedule`,
30 threads in ntsync waits, 92 in futex waits, GPU idle at 32-44 W.

Source evidence for the mechanism (this is a hypothesis about the blocked
object, not a proven observation — see below):

1. `DxgiSwapChain::PresentBase` is the only entry point for
   `IDXGISwapChain::Present`/`Present1`. Its early return skips
   `m_presenter->Present(...)` entirely, which is the only call path into
   `D3D11SwapChain::Present` and therefore into `SyncFrameLatency()`.
2. `SyncFrameLatency()` is the only code that releases the Win32
   frame-latency semaphore (`m_frameLatencyEvent`, exposed to the app via
   `GetFrameLatencyWaitableObject`). DXVK's own comment there states that
   failing to release it on occluded presents makes "applications using the
   semaphore ... deadlock".
3. Upstream limits the minimized early return to legacy swap effects
   (DISCARD/SEQUENTIAL). Frame-latency waitable objects exist only on
   flip-model swapchains, so upstream's gate could never starve one. The
   v1 gate removed that protection: the recreated flip-model swapchain
   early-returned, its waitable-object count drained, and the app's
   wait blocked with no remaining release path — a permanent freeze that
   survives refocus because nothing ever releases the semaphore again.
4. This reconciles all prior runtime evidence: RUN2's pre-recreation phase
   (legacy swapchain) ran healthy with the early return active because no
   waitable object existed to starve; the post-recreation flip-model
   swapchain had no early return upstream, hence the unthrottled hidden
   presents (200-370/s) and the GPU runaway; v1 restored the bypass for
   the flip-model swapchain and instantly exposed the starvation.

Established facts vs. hypothesis:

- FACT (source): the early return bypasses the only semaphore release path;
  DXVK documents the deadlock this prevents.
- FACT (runtime, twice): v1 froze on workspace switch with the main thread
  in a sync wait (`ntsync_schedule`); GPU idle.
- FACT (system): GE-Proton's `wineserver` contains the ntsync integration
  and the `ntsync` kernel module is loaded, so Win32 sync objects present
  as ntsync waits.
- HYPOTHESIS (not proven offline): the blocked object was the frame-latency
  semaphore. An ntsync wait alone does not prove this. If v2 still freezes,
  the next diagnostic step is a Wine `+sync` trace or a gdb backtrace of
  the blocked main thread to identify the object — not another blind patch.

## The v2 change

`patches/dxvk-v3.2-24-dxgi-minimized-early-return-v2.patch` (SHA-256
`935a2de13d5df02d51ed8d6f199085cbe28a0812bfeccad63ee4773166f48fb9`),
two hunks in `src/dxgi/dxgi_swapchain.cpp`, stacking on the unchanged
verified XWayland base patch (`0abb3a5e...fe3b7e`):

```cpp
if (wsi::isMinimized(m_window)) {
  // The only other release path for the frame-latency semaphore runs
  // inside the present skipped here; release it so applications
  // waiting on the waitable object do not deadlock while minimized.
  if (m_desc.Flags & DXGI_SWAP_CHAIN_FLAG_FRAME_LATENCY_WAITABLE_OBJECT) {
    if (HANDLE latencyEvent = m_presenter->GetFrameLatencyEvent()) {
      ReleaseSemaphore(latencyEvent, 1, nullptr);
      CloseHandle(latencyEvent);
    }
  }
  // Pace the hidden render loop like the verified XWayland
  // backpressure gate instead of returning instantly.
  std::this_thread::sleep_for(std::chrono::milliseconds(50));
  return DXGI_STATUS_OCCLUDED;
}
```

Design points:

- **Release honors the contract.** One release per skipped present mirrors
  `SyncFrameLatency`'s one-release-per-present semantics, so a waiting
  application cannot drain its count while minimized. The duplicated
  handle from `GetFrameLatencyEvent` is closed immediately to avoid
  leaking a handle per skipped present (~20/s while hidden).
- **The release is flag-guarded.** Swapchains without
  `DXGI_SWAP_CHAIN_FLAG_FRAME_LATENCY_WAITABLE_OBJECT` have no semaphore;
  the guard avoids `DuplicateHandle(nullptr)` error spam and matches the
  condition `GetFrameLatencyWaitableObject` itself uses.
- **The 50 ms sleep paces the hidden loop.** An instant return would let
  the hidden render loop run at the full frame-rate limit (GPU busy). The
  sleep reproduces the verified XWayland behavior: ~20 hidden presents/s,
  44-50 W hidden GPU power in Sol's validation.
- **Stateless.** No latch, no focus input, no per-swapchain state; the
  gate re-evaluates minimization per call. Restore takes the normal path
  (semaphore released via the GPU callback, `UpdateTargetFrameRate`,
  monitor statistics).
- **No added foreground latency.** The branch runs only while minimized.

## Known limitations

1. The hypothesis behind the release is source-supported but not runtime
   proven; if v2 freezes, capture a Wine sync trace before patching again.
2. The diagnostic patch cannot stack on v2 (overlapping hunk); these DLLs
   contain no SODDIAG records. Verification is behavior/power-based.
3. Hidden-without-minimize states are not covered (every observed hidden
   record had `minimized=1`).
4. Nothing here is runtime-verified. Compilation is not behavior.

## Built artifacts (offline)

- Tree: `.local/build/dxvk-fix2-src` (copy of the v1 tree with
  `dxgi_swapchain.cpp` reverted to pristine `ac01fcec` state, then v2
  applied; d3d11 side byte-identical to the verified base-patch tree).
- Output: `.local/build/dxvk-fix2-src/out/dxvk-shapeofdreams-native-wayland-fix-v2/x64/`
  - `d3d11.dll` SHA-256 `6fa6031995b14cef9a2bd81960079f2555ee16d20dac7289530b61b9f82e97a7`
  - `dxgi.dll` SHA-256 `88244f8bed665acc4845f3e161b1b90be9b7a7bb8a4b0fedfbbfe284bc1c4f6c`
  - Receipts: `.local/build/receipts/dxvk-fix-v2-SHA256SUMS`
- Both PE32+ x86-64; export surfaces identical to the diag reference pair.
- Toolchain: system `x86_64-w64-mingw32-gcc` 16.2.1, meson 1.12.1,
  `build-win64.txt` cross-file, release, stripped.

## Deployment (owner-executed)

**2026-12-09 correction:** the original v2 deployment script installed into
`files/lib/wine/x86_64-windows/`, but GE-Proton11-17's `proton` script loads
the DXVK pair from `files/lib/wine/dxvk/<arch>/` (`arch_pe_dir("wine/dxvk",
...)`, proton-script lines 789-790 and 1550-1553; same path as documented in
the SoD-Fix install receipt). The earlier `GE-Proton11-17-SoD-NativeFixV2`
test therefore ran STOCK DXVK, not the custom pair; the observed "no freeze"
result proved nothing about v2, and the continued GPU runaway does not prove
v2 failed. The corrected script now:

- uses the verified `GE-Proton11-17-SoD-Fix` derivative as parent, so its
  Wine baseline and all other functionality are preserved; the script
  verifies the parent's installed identities (`d3d11.dll`
  `86e43745...f600`, `dxgi.dll` `65e326f2...6d44`) before copying,
- reflink-copies it into a NEW separately named derivative
  `GE-Proton11-17-SoD-NativeFixV2B` (rollback = delete that directory),
- replaces only the x64 `d3d11.dll`/`dxgi.dll` at the correct
  `files/lib/wine/dxvk/x86_64-windows/` path, verifies hashes before and
  after, and sets the unique Steam identity.

All existing derivatives (including the mis-placed `-NativeFixV2`) are
untouched. The corrected script was validated end-to-end against a synthetic
parent tree in `/tmp` (DEPLOYED OK, exact hashes at the dxvk path, refusal on
re-run) and its read-only prechecks pass against the live Steam tree; the
write step itself requires owner execution because Qwen's sandbox is
read-only under `~/.local/share/Steam`.

## Runtime verification plan (requires owner authorization)

1. Owner runs `bash tools/deploy-nativefix-v2.sh`, selects
   `GE-Proton11-17-SoD-NativeFixV2B` for Shape of Dreams in Steam.
2. Launch into actual gameplay (populated world, not the menu) at the
   established 171 FPS limit.
3. Independently confirm the prefix received the custom pair (read-only):
   `bash tools/verify-nativefix-v2-runtime.sh` — both DLLs must hash to the
   v2 values in `drive_c/windows/system32/`. A successful copy into the
   Proton tool directory alone is NOT sufficient evidence.
4. Verify: foreground ~171 FPS; switch workspaces and stay away — no
   freeze (game keeps rendering, GPU power falls toward the 44-50 W band,
   no 300+ W runaway); return — immediate restoration, no hang; repeat
   transitions; observe behavior after any swapchain recreation.
5. Failure handling: if it freezes again, do not patch blind — capture a
   Wine sync trace (`WINEDEBUG=+sync`) or a gdb backtrace of the blocked
   main thread to identify the actual waited-on object. Only if the
   correctly deployed v2 fails, continue with the preserved combined
   diagnostic+v2 WIP (`.local/build/dxvk-diagv2-src`).
