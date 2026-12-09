# Shape of Dreams — Wayland DXVK fixes

**GE-Proton11-17-SoD-Fix** is a Proton compatibility-tool fork that fixes
Shape of Dreams' background GPU runaway on Wayland. It bundles two
source-level DXVK corrections into one installable tool, based on
GloriousEggroll's GE-Proton11-17 (DXVK v3.2-24).

Shape of Dreams (Steam App ID 2444750) keeps rendering at full frame rate
while its window is hidden or on another workspace. Under XWayland this
produced an unthrottled present/flush loop (about 410 flushes per second
observed); under native Wine Wayland a recreated flip-model swapchain
presented 200-370 times per second while hidden. Both paths drove sustained
high GPU power draw while the game was not focused.

## The two corrections

1. **Occluded-present backpressure** (XWayland path, by Sol 5.6). After an
   acquire returns `VK_NOT_READY`, the next present paces itself with a
   50 ms sleep before flushing, bounding repeated failed submissions to
   about 20 per second while the surface is unavailable.
   Patch: `patches/dxvk-v3.2-24-d3d11-occluded-present-backpressure.patch`.
2. **Minimized early return, v2** (native Wine Wayland path, by Qwen).
   Restores the hidden-state present bypass for recreated flip-model
   swapchains and releases the frame-latency semaphore once per skipped
   present, avoiding the permanent freeze caused by the earlier v1 attempt.
   Patch: `patches/dxvk-v3.2-24-dxgi-minimized-early-return-v2.patch`,
   stacked on the unchanged base patch above.

## Verified behavior

- **XWayland (runtime-verified in-game, 2026-12-08):** hidden GPU power
  dropped from runaway to 44-50 W; about 19 occluded presents per second
  while hidden; 171-172 successful foreground presents per second restored
  on refocus.
- **Native Wine Wayland (runtime-verified in-game, 2026-12-09):** with
  the correctly deployed v2 DLLs, Reason played for 22 minutes (reaching
  World 3) and repeatedly switched workspaces and focus between Wayland
  and XWayland windows without a freeze. Foreground performance was
  reported as a locked 171 FPS (~5.8 ms frametimes); the hidden game
  drew approximately 45 W (3% GPU utilization in the measured screenshot).
  Sol independently checked the loaded DLL identities and previously
  sampled approximately 45–58 W in the hidden state.

These results come from one tested Linux configuration (Hyprland
compositor); results may vary.

## Download and install

1. Download `GE-Proton11-17-SoD-Fix-v1.0.0.tar.gz` and `SHA256SUMS.txt`
   from the [releases page](https://github.com/Reason7322/ShapeOfDreams-XWaylandFocus/releases),
   into the same directory, then verify:

   ```sh
   sha256sum -c SHA256SUMS.txt
   ```

2. Extract into Steam's compatibility tools directory:

   ```sh
   mkdir -p ~/.local/share/Steam/compatibilitytools.d
   tar -xzf GE-Proton11-17-SoD-Fix-v1.0.0.tar.gz -C ~/.local/share/Steam/compatibilitytools.d
   ```

   The result must be
   `~/.local/share/Steam/compatibilitytools.d/GE-Proton11-17-SoD-Fix/`
   containing `proton`, `compatibilitytool.vdf`, and `files/`.
3. Restart Steam completely.
4. In Steam: Shape of Dreams → Properties → Compatibility → check *Force
   the use of a specific Steam Play compatibility tool* → select
   **GE-Proton11-17-SoD-Fix**.

Installed DLL identities, for verification after extraction:

| File | SHA-256 |
|---|---|
| `files/lib/wine/dxvk/x86_64-windows/d3d11.dll` | `6fa6031995b14cef9a2bd81960079f2555ee16d20dac7289530b61b9f82e97a7` |
| `files/lib/wine/dxvk/x86_64-windows/dxgi.dll` | `88244f8bed665acc4845f3e161b1b90be9b7a7bb8a4b0fedfbbfe284bc1c4f6c` |

Rollback: select `Proton-GE Latest` (or any stock tool) in the
Compatibility tab, or delete the `GE-Proton11-17-SoD-Fix` directory from
`compatibilitytools.d`. Nothing else on the system is touched.

## Launch options

- **XWayland (default path):** no special launch options required. The
  verified test configuration capped frames with
  `DXVK_CONFIG="dxgi.maxFrameRate = 171" %command%`; adjust or omit the cap
  to suit your display.
- **Native Wine Wayland:** add `PROTON_ENABLE_WAYLAND=1`, e.g.

  ```text
  PROTON_ENABLE_WAYLAND=1 DXVK_CONFIG="dxgi.maxFrameRate = 171" %command%
  ```

## Building from source

See [docs/BUILDING.md](docs/BUILDING.md). The repository carries the exact
patch artifacts (with SHA-256 identities), structural tests
(`python3 -m unittest discover -s tests`), and the toolchain used for the
verified binaries. Large binaries are deliberately kept out of Git history;
only the release archive carries them.

## Known limitations

- **Scope of native-Wayland validation:** the correctly installed v2
  suppressed hidden GPU power to approximately 45 W and restored gameplay
  reliably in the owner's 22-minute Hyprland test. This does not establish
  behavior on other compositors, GPUs, or every possible swapchain state.
  The earlier ~340 W observation came from a deployment subsequently
  found to have installed the intended DLLs in the wrong Proton directory;
  it is **not** evidence that the final v2 release failed to reduce power.
- The minimized early return deviates from documented Windows DXGI behavior
  by reporting `DXGI_STATUS_OCCLUDED` for minimized flip-model swapchains
  (see `docs/DXVK_MINIMIZED_EARLY_RETURN_V2.md`).
- The bundled `d3d11.dll` carries bounded `SODDIAG` diagnostic records.
  They are inert unless DXVK file logging is explicitly enabled
  (`DXVK_LOG_LEVEL=info`); the stock GE-Proton default (`none`) emits
  nothing.
- The DLLs are unstripped offline builds (`d3d11.dll` is 23 MB versus GE's
  stripped 6.8 MB). Size differs; content semantics do not.
- Only the x86_64 DXVK pair was modified; the i386 DLLs are stock.

## Attribution and licensing

This project is not affiliated with Valve, GloriousEggroll, or the DXVK
project. Upstream components keep their own licenses — texts in
[licenses/](licenses/), attribution in
[licenses/NOTICE.md](licenses/NOTICE.md): Valve Corporation (Proton), the
DXVK authors (zlib), Google/Red Hat (bundled fonts, OFL). This
repository's own artifacts (patches, tools, tests, docs) are distributed
under the zlib/libpng license — see [LICENSE](LICENSE).

Contributions: Sol 5.6, (XWayland backpressure fix), Qwen 4 35b a3b (native-Wayland v2
fix), GPT-6 (consolidation and verification of the final installation).
