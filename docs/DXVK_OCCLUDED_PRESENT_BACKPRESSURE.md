# DXVK D3D11 Occluded-Present Backpressure

## Scope and source identity

This is a source-level correction for the experimentally confirmed Shape of
Dreams XWayland presentation runaway. It targets only GloriousEggroll/dxvk
`ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6` (GE-Proton11-17 DXVK v3.2-24).
The deliverable is
`patches/dxvk-v3.2-24-d3d11-occluded-present-backpressure.patch`.

The December 8 runtime capture established that `PresentImage` flushed at
roughly 410 times/second, then received `VK_NOT_READY` and returned
`DXGI_STATUS_OCCLUDED`. No runtime result is claimed for this fix.

## Change

`D3D11SwapChain` records that the immediately preceding acquire returned
`VK_NOT_READY`. On the next `PresentImage` only, it first calls
`Presenter::checkSwapChainStatus()`:

- If the surface is available again, it skips waiting and takes the unmodified
  successful-present path.
- If it is still unavailable, it calls `std::this_thread::sleep_for(50 ms)`
  before `EndFrame` and `ExecuteFlush` submit the newly recorded work.
- A later `VK_NOT_READY` keeps the state set; every other acquisition outcome
  clears it.

The wait is deliberately outside the immediate-context lock. It uses the
standard blocking sleep rather than DXVK's precision sleep helper, whose final
spin would be inappropriate while the surface is unavailable.

This bounds repeated failed presentation/flush submission to approximately 20
per second after the first failed frame. It is not tied to the foreground
`dxvk.maxFrameRate` target. The first failed flush cannot be recalled, but each
subsequent delay occurs before the next explicit GPU submission, so it should
reduce submitted GPU work as well as log/call volume.

## Preserved instrumentation

The existing bounded `SODDIAG` counters remain because the authorized future
test needs to compare occluded return rate, pre-acquire flush rate, successful
recovery, and target FPS against the December 8 baseline. They produce a line
only on result transition and at most once per second; no Vulkan-call tracing
is added.

## Source-level verification

- `python3 -m unittest discover -s tests -v` checks the parser plus the
  backpressure patch's critical ordering and state transitions.
- `patch --dry-run --batch -p1 -d <exact-source> <patch>` verifies clean
  application to the pinned source tree.
- `git diff --check` validates the Forge change set.

These are source/static checks only. No DXVK compilation, DLL installation,
game launch, or runtime GPU measurement was performed.

## Tradeoffs and future runtime criteria

The maximum recovery delay is 50 ms when the surface becomes valid during an
already-started wait; if `checkSwapChainStatus()` can recreate the surface at
the next call, recovery has no deliberate delay. Other D3D11 applications are
affected only after their own `VK_NOT_READY` acquisition, where a 50 ms delay
may reduce background rendering cadence. The patch adds no waits on normal
successful presents and does not alter return values, frame-latency signaling,
present-worker synchronization, or Wine focus handling.

The future owner-authorized run must compare GPU power, DRM graphics-engine
utilization, `occluded`/`pre_acquire_flushes` rate, focused 171 FPS behavior,
and refocus recovery. The 45 W hidden baseline is a runtime target, not a
source-level result.

## Exact future build and deployment requirements

1. Obtain a recursive checkout of the GE fork at the exact pinned commit;
   verify `git rev-parse HEAD` before applying the patch.
2. Require Wine 10+, Meson 0.58+, a threaded MinGW-w64 toolchain, glslang, and
   DXVK's required submodules. Apply with `patch -p1 <
   dxvk-v3.2-24-d3d11-occluded-present-backpressure.patch` and re-run the
   source checks above.
3. For the 64-bit game build only, run
   `./package-release.sh shapeofdreams-occlusion <approved-output-dir> --no-package --64-only`.
   Verify the resulting `x64/d3d11.dll` hash and retain its source commit and
   build log. This build step was not run here.
4. With the game stopped and only after separate authorization, hash and back
   up the active prefix-local `d3d11.dll`, temporarily substitute only the
   built x64 `d3d11.dll`, and preserve the original outside the prefix. Do not
   modify installed Proton, `dxgi.dll`, Steam options, Hyprland, or game files.
5. After the controlled run, restore the original DLL and verify its hash
   before any normal launch. Preserve the diagnostic DLL and logs outside the
   live prefix for reproducibility.
