# Shape of Dreams DXVK presentation runaway — verified runtime findings

Date: 2026-12-08, Europe/Warsaw. Steam AppID 2444750, GE-Proton11-17, AMD RX 9070 XT, XWayland/Hyprland. This experiment was a diagnostic, not a fix.

## Reproduction and measurements

The owner switched from Shape of Dreams (workspace 6) to xterm, left the game hidden, then refocused the game and returned to a native Wayland application.

- Baseline while hidden: approximately 44–46 W GPU power, game DRM gfx nearly 0%; DXVK logged roughly 1–2 successful presents/second.
- xterm-induced onset: between 17:03:46.637 (47 W) and 17:03:46.889 (+250 ms, 342 W / GPU busy 98%). At peak, 348 W / 100% total busy; per-game gfx utilization around 99.7%.
- Elevated-power interval lasted approximately 13.3 seconds, through 17:04:00.141 (339 W), followed by reduction to 146 W at 17:04:00.386 and then idle after game refocus / return.
- The diagnostic SODDIAG records show 5,445 DXGI_STATUS_OCCLUDED returns during the failed interval, and 5,446 pre-acquire flushes in rows containing occlusion (one successful frame on return).
- The 13 approximately one-second all-occluded intervals show median ~410.1 Present calls/second, min ~351, max ~431.4; 400, 432, 423, 415, 418, 411, 406, 351, 406, 412, 407, 411, 408 calls in those intervals, with the matching pre-acquire flush counts. Configured dxvk.maxFrameRate=171 was accepted by DXVK.
- On refocus the return value transitions to success and 170–172 calls/sec are observed. In the normal hidden state after switching away, only ~1–2 successful calls/sec remain.

VERIFIED MECHANISM: The game continues to call DXGI Present / force a pre-acquire flush at approximately 400–430 calls/sec when the X11 presentation surface is unavailable; DXVK returns DXGI_STATUS_OCCLUDED. Normal presenter path pacing is bypassed for these failed-acquisition frames, and the GPU saturates. This directly supports the hypothesized mechanism but does not by itself assign fault exclusively to Unity or DXVK.

NEXT TARGETED FIX HYPOTHESIS (NOT IMPLEMENTED): Add narrowly conditioned pacing/backoff when DXGI/D3D11 Present encounters VK_NOT_READY / DXGI_STATUS_OCCLUDED, or find a configuration/Unity callback that prevents excess rendering while occluded. Must assess whether any sleep/limit occurs after the rendering command flush and whether that suppresses GPU load without harming focus recovery. Avoid changing normal valid-surface presentation behavior. Any build, deployment, or game run needs new owner authorization.

## Evidence (not committed)

All paths relative to /home/reason/Projects/ChatGPTProjects/ShapeOfDreams-XWaylandFocus

- .local/run-20261208/Shape of Dreams_d3d11.log — exact diagnostic Present counters including elapsed_ms, status, pre-acquire flush count, target FPS.
- .local/run-20261208/gpu-session.log — GPU power and game process graphics-engine utilization every 250 ms. Contains START and END markers.
- .local/run-20261208/steam-2444750.log — Wine/Proton focus trace.
- .local/run-20261208/launcher.log — native DLL override and restoration verification.

Diagnostic DLL built against GE DXVK source ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6, with Sol-corrected instrumentation and interval timing in branch chatgpt/dxvk-present-occlusion-run. This DLL is not deployed now.

## Completion, rollback, and limitations

- Diagnostic completed and captured the expected failure mechanism.
- Game PID 453697 terminated via SIGTERM after owner confirmed reproduction; game no longer running.
- Guarded wrapper automatically restored the original prefix d3d11.dll.
- Live original and backup SHA-256 both 532a5aa9bd06641397767c47dd768eca5b45c99739641bcbd8acdbac56448971.
- GPU power after exit: 33 W, 4% busy. Recorder finished normally with END 2026-12-08T17:04:52.610150+01:00.
- IMPORTANT: Steam's temporary diagnostic launch options are still present in localconfig.vdf and must be restored by Reason through the Steam UI to:
  DXVK_CONFIG="dxvk.maxFrameRate=171" %command%
- No permanent fix was applied or verified.
