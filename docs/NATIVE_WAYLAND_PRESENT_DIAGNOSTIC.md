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
change, or return-value change. It records the result returned by
`DxgiSwapChain::PresentBase`, the independent Win32/WSI state used to derive
that result, and the actual duration of each counter interval. A record is
emitted on a result/window-state transition and then at most once per second
per swapchain:

```
SODDIAG dxgi-present-return elapsed_ns=... calls=... ok=... occluded=...
  other=... windowed=... foreground=... wsi_occluded=... minimized=...
  last_windowed=... last_foreground=... last_wsi_occluded=...
  last_minimized=... last_hr=... frame_rate_option=...
```

It must be applied in addition to the existing
`dxvk-v3.2-24-d3d11-occluded-present-backpressure.patch`. The existing inner
`SODDIAG d3d11-present` line reports pre-acquire flushes, inner successes,
inner `VK_NOT_READY` mappings, the actual target FPS, and `elapsed_ns` for the
same rate calculation. `tools/summarize_present_diagnostic.py` prints both
record families without mixing them and derives call/flush rates from each
record's measured duration rather than assuming one-second buckets.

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
front end forwards foreground and fullscreen-occlusion state on each real
present before calling the D3D11 presenter. D3D11 uses a narrow latch in the
existing pre-`EndFrame`/`ExecuteFlush` wait condition:

- Outer focus occlusion and existing `VK_NOT_READY` state share one 50 ms
  wait, so the two conditions cannot create two serial sleeps.
- A non-foreground fullscreen occlusion arms the latch. DXGI's subsequent
  `SetFullscreenState(FALSE)` / `m_descFs.Windowed = TRUE` transition does not
  clear it, so the candidate does not throttle only the first occluded frame.
- The first foreground real present clears the latch before D3D11 presents,
  allowing that pre-flush path to run without a deliberate delay.
- Present-test calls do not arm the state. Presenters that do not implement
  the private extension continue on their existing path.

This is materially narrower than sleeping in `DxgiSwapChain::PresentBase`: it
is D3D11-only, occurs before newly recorded rendering is submitted, and shares
the proven unavailable-surface backpressure point. A swapchain that begins in
windowed/borderless mode and never produces a fullscreen occlusion does not arm
the latch; this avoids a global "every non-foreground window" policy. If the
capture shows Shape of Dreams is windowed before the runaway and never passes
through the fullscreen-occluded state, this candidate is not justified and a
broader policy must not be inferred from source inspection alone.

The diagnostic patch and the correction candidate are alternative second
patches on top of the existing XWayland backpressure patch; both edit
`DxgiSwapChain::PresentBase` and must not be applied together without an
intentional merge. Run the diagnostic first.

## Owner-authorized future run

This procedure is a proposal only; it is not authorization to build, install,
select a compatibility tool, alter launch options, or launch the game.

1. From this Forge checkout, first run the source-level tests. Then, in a
   separate clean DXVK checkout at `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`,
   verify `git rev-parse HEAD`, apply the existing XWayland patch followed by
   the diagnostic patch, and make one x64-only build. Both diagnostic DLLs
   must come from this same source tree, patch set, and build invocation:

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

   The build is intentionally not part of this milestone. Its expected outputs
   are `<approved-output-dir>/dxvk-shapeofdreams-native-wayland-diagnostic/x64/d3d11.dll`
   and `x64/dxgi.dll`; neither may be taken from a different checkout or build.

2. Before staging, verify both PE files and record a manifest. `file` must
   identify both as x86-64 PE DLLs. `objdump -p` must parse each file, list its
   imports, and expose its export table. Compare normalized export names and
   imported DLL names with the corresponding x64 DLLs in
   `GE-Proton11-17-SoD-Fix`; investigate any unexpected ABI-surface change.
   Record the embedded DXVK version string and SHA-256 for both files:

   ```sh
   diag_build=<approved-output-dir>/dxvk-shapeofdreams-native-wayland-diagnostic/x64
   parent_dxvk=/home/reason/.local/share/Steam/compatibilitytools.d/GE-Proton11-17-SoD-Fix/files/lib/wine/dxvk/x86_64-windows
   file "$diag_build/d3d11.dll" "$diag_build/dxgi.dll"
   objdump -p "$diag_build/d3d11.dll" > <approved-receipt-dir>/d3d11.objdump.txt
   objdump -p "$diag_build/dxgi.dll" > <approved-receipt-dir>/dxgi.objdump.txt
   strings -a "$diag_build/d3d11.dll" | rg 'DXVK|v3\.2' > <approved-receipt-dir>/d3d11.version.txt
   strings -a "$diag_build/dxgi.dll" | rg 'DXVK|v3\.2' > <approved-receipt-dir>/dxgi.version.txt
   sha256sum "$diag_build/d3d11.dll" "$diag_build/dxgi.dll" > <approved-receipt-dir>/SHA256SUMS
   objdump -p "$parent_dxvk/d3d11.dll" > <approved-receipt-dir>/parent-d3d11.objdump.txt
   objdump -p "$parent_dxvk/dxgi.dll" > <approved-receipt-dir>/parent-dxgi.objdump.txt
   ```

   `objdump -p` receipts cover PE header versions, exports, and imports; the
   `strings` receipts establish the embedded DXVK version text. Normalize
   addresses and ordinals when comparing names rather than comparing raw
   `objdump` files byte-for-byte.

3. Create a reflinked temporary copy of `GE-Proton11-17-SoD-Fix` outside its
   final path, with no hardlinks or symlinks to the parent. Replace both x64
   diagnostic DLLs:

   - `files/lib/wine/dxvk/x86_64-windows/d3d11.dll`
   - `files/lib/wine/dxvk/x86_64-windows/dxgi.dll`

   Use the matching `x64/d3d11.dll` and `x64/dxgi.dll` above. Give the copy the
   unique internal and display identity `GE-Proton11-17-SoD-NativeDiag` in
   `compatibilitytool.vdf`, while preserving the Proton entrypoint, OS mappings,
   and `toolmanifest.vdf`. Verify the staged hashes against `SHA256SUMS`, verify
   the original `GE-Proton11-17-SoD-Fix` hashes did not change, then atomically
   rename the fully validated temporary copy to:

   `/home/reason/.local/share/Steam/compatibilitytools.d/GE-Proton11-17-SoD-NativeDiag`

   Abort if that destination already exists. Do not edit the existing tool in
   place. This future installation requires separate owner authorization.

4. Preserve the currently observed launch options, then add only temporary
   diagnostic logging to the native-Wayland run:

   ```text
   PROTON_ENABLE_WAYLAND=1 MANGOHUD=1 DXVK_CONFIG="dxgi.maxFrameRate = 171" DXVK_LOG_PATH=<approved-log-dir> DXVK_LOG_LEVEL=info WINEDEBUG=+timestamp,+pid,+tid,+keyboard,+waylanddrv %command%
   ```

   `DXVK_LOG_PATH` must be a writable, owner-approved directory outside the
   game installation. `DXVK_LOG_LEVEL=info` is mandatory: the GE-Proton
   `proton` script runs `self.env.setdefault("DXVK_LOG_LEVEL", "none")`
   unless `PROTON_LOG` is set, and DXVK opens its log files only on the
   first message that passes the level filter. The Proton default therefore
   suppresses every `SODDIAG` record and creates no `d3d11.log`/`dxgi.log`
   at all even when `DXVK_LOG_PATH` is valid and writable. An explicitly
   exported launch-option value wins because Proton uses `setdefault`. The
   first `SODDIAG dxgi-present-return` line proves the diagnostic DLL
   actually loaded. The Wine trace should show the keyboard enter/leave and
   corresponding window-state update if that path occurs.

5. Capture three contiguous intervals: 8 seconds focused, 12 seconds on a
   different workspace without minimizing, and 8 seconds refocused. Record
   the transition times. Keep LACT's GPU power, graphics utilization, and
   clock view visible or otherwise record equivalent 1 Hz samples. Do not add
   a separate compositor rule or GPU limiter.

6. Run:

   ```sh
   python3 tools/summarize_present_diagnostic.py <the-emitted-d3d11-log> [the-emitted-dxgi-log]
   ```

   DXVK emits separate `d3d11.log` and `dxgi.log` sinks; pass both so the outer
   DXGI evidence is not discarded. A single combined log remains valid, and a
   missing second argument still parses the one provided file. If only one
   family appears in the summary output, capture or staging lost half the
   evidence — investigate before interpreting rates.

   Associate the ordered one-second intervals with the three recorded time
   ranges. Keep the raw DXVK and Wine logs with the GPU samples.

7. Rollback both diagnostic DLLs: restore the prior launch options, select `GE-Proton11-17-SoD-Fix`
   (or the original GE-Proton), fully
   exit Steam when convenient, then remove only the temporary compatibility
   tool directory
   `/home/reason/.local/share/Steam/compatibilitytools.d/GE-Proton11-17-SoD-NativeDiag`.
   There are no individual live DLLs to restore because both diagnostic DLLs
   exist only in that derivative. Restart Steam to refresh discovery. The
   verified XWayland tool is never overwritten.

## Decision table

| Inner D3D11 record | Outer DXGI record | Interpretation | Next correction |
| --- | --- | --- | --- |
| `ok≈171`, flushes `≈171` | fullscreen interval: `windowed≈0`, `foreground≈0`, `wsi_occluded≈171`, `occluded≈171`; next transition becomes windowed while still non-foreground | Wine focus reaches DXVK; inner presents succeed, outer DXGI occludes, and forced leave-fullscreen creates the reviewed lifetime case | The prepared latch candidate is applicable; build it separately and test focused pacing, hidden power, refocus, and XWayland recovery. |
| `ok≈171`, flushes `≈171` | `windowed≈calls`, `foreground≈0`, `ok≈171`, regardless of raw WSI occlusion | Borderless/windowed inner and outer presents remain successful; the latch candidate never arms | Do not deploy the candidate; first determine whether Wine exposes a visibility signal or whether a game-scoped policy is required. |
| `ok≈171` | `ok≈171`, `foreground≈calls`, `wsi_occluded=0` after workspace switch | Wine did not deliver a usable foreground transition | Investigate Wine keyboard/foreground events before any DXVK correction. |
| `occluded≈20`, flushes `≈20` | any | Inner image acquisition returned `VK_NOT_READY`; the established XWayland gate is active | No second native-Wayland correction is justified. |
| measured `call_rate_hz` materially above 171 while `target_fps=171` / `frame_rate_option=171` | any | Frame limiter is not effective | Verify loaded configuration and limiter path before considering focus behavior. |

## Compatibility risk

No functional Wine or DXVK behavior changes in this milestone. A future
outer-occlusion backpressure fix would have broader compatibility risk than
the proven `VK_NOT_READY` fix: Wine's foreground state can change for overlays,
Alt+Tab, and ordinary focus changes even while a window is still visible.
Once armed, the candidate deliberately retains its 50 ms gate through a
fullscreen-to-windowed transition until Wine reports the window foreground;
that can reduce frame rate for a still-visible but non-foreground former
fullscreen window. It does not arm for a borderless/windowed start, uses an
atomic flag, does not mutate state on `DXGI_PRESENT_TEST`, and clears before
the first foreground inner present. The capture must therefore prove the
arming sequence before deployment and a later runtime test must cover prompt
refocus recovery, 171 FPS foreground pacing, ordinary focus changes, and the
previously verified XWayland behavior.
