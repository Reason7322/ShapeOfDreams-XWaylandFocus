# Shape of Dreams — DXVK occluded-present backpressure: runtime result

**Date:** December 8, 2026, Europe/Warsaw. Steam AppID 2444750, GE-Proton11-17, pinned GE DXVK source ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6, AMD RX 9070 XT, XWayland/Hyprland. The test was owner-authorized and scoped to one temporary x64 d3d11.dll substitution.

## Decision and scope

**PASS for the observed xterm-induced occluded-present GPU runaway.** A custom DXVK D3D11 swapchain patch compiled, loaded, and reduced the diagnosed GPU workload while the presentation surface was unavailable, without detectable loss of normal frame pacing or refocus recovery during the controlled reproduction. This is one controlled scenario, not a general compatibility guarantee, and **not a permanent installation**.

Forge source patch commit: 98afcd8006972c64a17bf14a51ea81a35cca9fa6. Sol combined it with elapsed_ms instrumentation in patches/dxvk-v3.2-24-d3d11-occluded-present-backpressure-timed.patch.

Compiled x64 DLL retained outside the live prefix:
- /home/reason/Projects/ChatGPTProjects/ShapeOfDreams-XWaylandFocus/.local/build/verified-backpressure-d3d11.dll
- SHA-256: 86e43745ff10129b2292a3787ac8185455dc4949b559f0891054ff3eb647f600

## Measured baseline versus corrected behavior

| Measurement | Original instrumented DXVK (17:03 capture) | Backpressure patch (18:26 capture) |
| --- | --- | --- |
| Occluded Present + pre-acquire flush rate | median ~410.1/s, range ~351–431/s | median **19.01/s**, range **18.86–19.09/s** in eight clean one-second occlusion windows |
| Occluded Present results | 5,445 | 165 total over transition plus occluded intervals |
| Duration of occlusion records | ~13.39 s | ~8.70 s |
| Xterm-induced GPU workload | peak **348 W**, 100% busy, game gfx ~99.7% | **44–50 W** sustained during the occluded interval, game gfx ~7–9%; no runaway |
| Overall sampled power peak | 348 W during runaway | 111 W, during active foreground rendering, **not** while occluded |
| Focused valid-present behavior | ~170–172 calls/sec | ~171–172 calls/sec |
| Normal background idle | ~44–46 W | ~44–46 W |

For the patched run, the GPU transition into the occlusion window occurred near 18:26:27: foreground power near 100–105 W dropped to approximately 44–50 W while calls returned DXGI_STATUS_OCCLUDED. From 18:26:27 to 18:26:35 the sampled median was **50 W**, game DRM graphics engine roughly **8.8%**, and the present logging showed 19–20 occluded calls and equal pre-acquire flushes per second. Upon surface recovery near 18:26:35, power rose into the ~100 W foreground rendering band and SODDIAG resumed ~171–172 successful presents per second. A later transition to normal background idle again showed ~45 W.

The patch's 50 ms pre-flush wait explains the approximately 19/s occluded rate. Normal Present behavior was not deliberately delayed.

## Build and verification

- Exact pinned source with Forge's occlusion backpressure change and Sol's previously validated elapsed_ms diagnostic. Combined source diff whitespace check passed.
- Reused existing Meson build tree and built only affected D3D11 target in disposable Fedora 45 container, **2 CPU / 8 GiB limit**, no host package install.
- Incremental compilation and link succeeded; binary PE32+ x86_64, same four D3D11 exports and dependency DLL names as the original.
- Instrumentation SODDIAG and elapsed_ms markers verified. Two parser unit tests passed.
- One-shot launcher verified file hashes, injected app-scoped WINEDLLOVERRIDES=d3d11=n;dxgi=n and bypassed GE-Proton prefix overwrite with runinprefix. Runtime game process maps confirmed the patched DLL loaded and DXVK logs identified RADV; no WineD3D fallback.
- Full 90-second GPU sampler completed with explicit END marker. The game was stopped with scoped SIGTERM, and the launcher automatically restored the original prefix DLL.
- **Verified after test:** game not running; GPU 33 W / 4% busy; original prefix DLL and backup SHA-256 both 532a5aa9bd06641397767c47dd768eca5b45c99739641bcbd8acdbac56448971.

## Evidence

All evidence is private to M A C H I N E, not uploaded or committed.

- Pre-fix baseline: .local/run-20261208/gpu-session.log, Shape of Dreams_d3d11.log, steam-2444750.log
- Post-fix: .local/run-20261208-backpressure/gpu-session.log, Shape of Dreams_d3d11.log, steam-2444750.log, launcher.log, build-provenance.txt
- Build: .local/build/backpressure-build.log, .local/build/verified-backpressure-d3d11.dll
- Source diff: patches/dxvk-v3.2-24-d3d11-occluded-present-backpressure-timed.patch

## Remaining owner action and limitation

**Steam's temporary diagnostic Launch Options remain configured.** Reason must restore the normal value in Steam UI before an ordinary launch:

    DXVK_CONFIG="dxvk.maxFrameRate=171" %command%

The one-shot wrapper refuses a second launch. The original prefix DLL is restored; normal Steam use must not rely on the temporary test wrapper.

**Do not claim permanent remediation:** the fix was verified only in the temporary instrumented test. Installing it for everyday play is a separate owner decision and would require an explicitly scoped deployment/rollback plan. No other Proton DLL, Steam game file, Hyprland setting, or installed Proton binary was modified.
