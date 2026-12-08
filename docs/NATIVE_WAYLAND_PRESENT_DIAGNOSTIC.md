# Native Wine-Wayland Workspace GPU Runaway

## Scope and state

This is a source-level diagnosis and a prepared diagnostic, not a runtime
fix. No game was launched; no Proton, DXVK DLL, Steam setting, prefix,
Hyprland setting, or installed `GE-Proton11-17-SoD-Fix` file was changed.
The verified XWayland backpressure DLL remains untouched.

The available December 8 runtime evidence establishes the XWayland
`VK_NOT_READY` path only. It contains no native-Wayland `Present` return-rate
or Wine focus/visibility capture. Consequently, the observed approximately
340 W native-Wayland workspace-switch event is real, but its precise DXGI
mechanism remains unverified.

## What the pinned sources establish

The target is GE-Proton11-17 DXVK `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`.
Its Windows DLL build takes the Win32 WSI path: `meson.build` defines
`DXVK_WSI_WIN32` when the target platform is Windows. The Wayland WSI files in
the source tree are for DXVK Native builds and are not the path used by
Proton's `d3d11.dll`.

`src/wsi/win32/wsi_window_win32.cpp::Win32WsiDriver::isOccluded` returns
false while the swapchain window is foreground; after it has been non-
foreground for over 100 ms it returns true. `isMinimized` is a separate Win32
style-bit test.

`src/dxgi/dxgi_swapchain.cpp::DxgiSwapChain::PresentBase` then does the
following for a fullscreen swapchain:

1. Computes `occluded` from that Win32 WSI foreground predicate.
2. Calls the underlying presenter regardless of that predicate.
3. If the presenter returned `S_OK`, changes the *outer* return to
   `DXGI_STATUS_OCCLUDED` afterwards.

That is materially different from the XWayland failure. The established
backpressure patch acts only when D3D11 image acquisition returns
`VK_NOT_READY`; it therefore cannot pace an outer DXGI occlusion result whose
inner Vulkan acquire and present still succeed.

GE's applied Wine-Wayland patch sequence also maps `wl_keyboard.leave` into a
Windows foreground-state update. In particular,
`patches/wine-hotfixes/wine-wayland/0196-winewayland-Implement-focus-changes-through-pGetWind.patch`
moves this through `WM_WINE_WINDOW_STATE_CHANGED`; the later applied pending
patch explicitly preserves the `WAYLANDDRV_FOCUS_LOSS=0` opt-out. This proves
that keyboard focus can affect Wine foreground state. It does **not** prove
that Hyprland sends a keyboard leave for this workspace change, nor that
workspace invisibility is represented as minimization.

## Most likely mechanism — inference pending capture

The leading hypothesis is:

1. Hyprland removes keyboard focus on the workspace switch.
2. Wine Wayland maps that event to a non-foreground Win32 window.
3. After 100 ms, DXVK's Win32 WSI marks the fullscreen swapchain occluded.
4. The host Wayland surface remains valid, so the inner D3D11 presenter still
   flushes and presents successfully at the configured approximately 171 FPS.
5. DXGI returns `DXGI_STATUS_OCCLUDED` to Unity after that work has already
   been submitted. If Unity keeps rendering, GPU load remains high.

This fits both the workspace-only trigger and the fact that the existing
`VK_NOT_READY` backpressure correction does not provide background idling in
native Wayland. It is not yet a confirmed root cause.

Two alternatives remain practical:

- If both inner and outer results are `DXGI_STATUS_OCCLUDED` at approximately
  20 Hz, then native Wayland also reached the unavailable-surface path and the
  custom DLL was not loaded or the test used a different path.
- If outer results remain `S_OK` with no `wsi_occluded` count, Wine did not
  deliver a usable foreground transition; the focus hypothesis is false.
- If the inner and outer call rates exceed roughly 171/s while
  `frame_rate_option` and `target_fps` are 171, the limiter is not effective
  in the native run. That is a separate DXVK/configuration investigation.

The 340 W observation alone cannot distinguish those cases.

## Prepared diagnostic patch

`patches/dxvk-v3.2-24-dxgi-present-return-diagnostic.patch` is a separate,
reversible patch for the same DXVK revision. It adds no wait, retry, state
change, or return-value change. It only records the result returned by
`DxgiSwapChain::PresentBase` at a transition and then at most once per second
per swapchain:

```
SODDIAG dxgi-present-return calls=... ok=... occluded=... other=...
  wsi_occluded=... minimized=... last_hr=... frame_rate_option=...
```

It must be applied in addition to the existing
`dxvk-v3.2-24-d3d11-occluded-present-backpressure.patch`. The existing inner
`SODDIAG d3d11-present` line reports pre-acquire flushes, inner successes,
inner `VK_NOT_READY` mappings, and the actual target FPS. The extended
`tools/summarize_present_diagnostic.py` prints both record families without
mixing them.

The diagnostic overhead is atomic counter updates per DXGI present plus one
bounded log record per second or result transition. It does not trace Vulkan
calls. Enabling Wine's `keyboard` and `waylanddrv` trace channels for the
short capture is expected to be more verbose, but is limited to the proposed
20--30 second run.

## Source-only correction candidate

`patches/dxvk-v3.2-24-d3d11-outer-occlusion-backpressure-candidate.patch`
is prepared but deliberately not built or deployed. It is to be considered
only if the diagnostic records the first decision-table row below.

The candidate adds an optional private `IDXGIVkSwapChain4` interface. The DXGI
front end forwards its already-computed, non-test fullscreen-occlusion state
to the D3D11 presenter before calling `Present`. D3D11 atomically stores that
state and uses it in the existing pre-`EndFrame`/`ExecuteFlush` wait condition:

- Outer focus occlusion and existing `VK_NOT_READY` state share one 50 ms
  wait, so the two conditions cannot create two serial sleeps.
- The state is cleared on the first foreground real present, allowing the
  next pre-flush path to run without a deliberate delay.
- Present-test calls do not arm the state. Presenters that do not implement
  the private extension continue on their existing path.

This is materially narrower than sleeping in `DxgiSwapChain::PresentBase`: it
is D3D11-only, occurs before newly recorded rendering is submitted, and shares
the proven unavailable-surface backpressure point. It still affects all D3D11
fullscreen applications for which Wine reports the window non-foreground, so
it remains a candidate rather than a claimed fix.

The diagnostic patch and the correction candidate are alternative second
patches on top of the existing XWayland backpressure patch; both edit
`DxgiSwapChain::PresentBase` and must not be applied together without an
intentional merge. Run the diagnostic first.

## Owner-authorized future run

This procedure is a proposal only; it is not authorization to build, install,
select a compatibility tool, alter launch options, or launch the game.

1. From this Forge checkout, first run the source-level tests. Then, in a
   separate clean DXVK checkout at `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`,
   apply the two Forge patch files and build:

   ```sh
   # Forge checkout
   python3 -m unittest discover -s tests -v

   # clean DXVK checkout
   patch --dry-run --batch -p1 < <forge>/patches/dxvk-v3.2-24-d3d11-occluded-present-backpressure.patch
   patch --dry-run --batch -p1 < <forge>/patches/dxvk-v3.2-24-dxgi-present-return-diagnostic.patch
   patch --batch -p1 < <forge>/patches/dxvk-v3.2-24-d3d11-occluded-present-backpressure.patch
   patch --batch -p1 < <forge>/patches/dxvk-v3.2-24-dxgi-present-return-diagnostic.patch
   ./package-release.sh shapeofdreams-native-wayland-diagnostic <approved-output-dir> --no-package --64-only
   ```

   The build is intentionally not part of this milestone.

2. Put the resulting x64 `d3d11.dll` in a new, separately named diagnostic
   compatibility tool derived from `GE-Proton11-17-SoD-Fix`. Do not overwrite
   that working tool. Hash the diagnostic DLL, preserve the parent DLL hash,
   and use the new tool only after Steam discovers it.

3. Preserve the currently observed launch options, then add only temporary
   diagnostic logging to the native-Wayland run:

   ```text
   PROTON_ENABLE_WAYLAND=1 MANGOHUD=1 DXVK_CONFIG="dxgi.maxFrameRate = 171" DXVK_LOG_PATH=<approved-log-dir> WINEDEBUG=+timestamp,+pid,+tid,+keyboard,+waylanddrv %command%
   ```

   `DXVK_LOG_PATH` must be a writable, owner-approved directory outside the
   game installation. The first `SODDIAG dxgi-present-return` line proves the
   diagnostic DLL actually loaded. The Wine trace should show the keyboard
   enter/leave and corresponding window-state update if that path occurs.

4. Capture three contiguous intervals: 8 seconds focused, 12 seconds on a
   different workspace without minimizing, and 8 seconds refocused. Record
   the transition times. Keep LACT's GPU power, graphics utilization, and
   clock view visible or otherwise record equivalent 1 Hz samples. Do not add
   a separate compositor rule or GPU limiter.

5. Run:

   ```sh
   python3 tools/summarize_present_diagnostic.py <the-emitted-d3d11-log>
   ```

   Associate the ordered one-second intervals with the three recorded time
   ranges. Keep the raw DXVK and Wine logs with the GPU samples.

6. Restore the prior launch options and select `GE-Proton11-17-SoD-Fix` (or
   the original GE-Proton) when the diagnostic tool is no longer required;
   then remove only the separate diagnostic-tool directory after verifying its
   path. The verified XWayland tool is never overwritten.

## Decision table

| Inner D3D11 record | Outer DXGI record | Interpretation | Next correction |
| --- | --- | --- | --- |
| `ok≈171`, flushes `≈171` | `occluded≈171`, `wsi_occluded≈171`, not minimized | Wine focus reaches DXVK; Unity continues submitting after outer occlusion | The prepared outer-occlusion candidate is applicable; build it separately and test focused pacing, hidden power, refocus, and XWayland recovery. |
| `occluded≈20`, flushes `≈20` | `occluded≈20` | Existing unavailable-surface backpressure is active | Verify DLL/tool selection; no second native-Wayland fix is justified. |
| `ok≈171` | `ok≈171`, `wsi_occluded=0` | Workspace switch did not produce DXVK-visible occlusion | Investigate Wine's keyboard/foreground event before any DXVK change. |
| `calls>171` | any | Frame limiter not effective | Verify loaded configuration and limiter path before considering focus behavior. |

## Compatibility risk

No functional Wine or DXVK behavior changes in this milestone. A future
outer-occlusion backpressure fix would have broader compatibility risk than
the proven `VK_NOT_READY` fix: Wine's foreground state can change for overlays,
Alt+Tab, and ordinary focus changes even while a window is still visible.
That fix must therefore be gated by this capture and tested for immediate
refocus recovery, 171 FPS foreground pacing, and continued XWayland behavior.
