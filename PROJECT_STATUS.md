# ShapeOfDreams-XWaylandFocus - Project Status

## 2026-12-08 18:27 — Backpressure fix verified in-game (temporary installation)

- Owner-authorized integration of Forge commit 98afcd8006972c64a17bf14a51ea81a35cca9fa6 with Sol elapsed_ms diagnostic, exact GE DXVK ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6. 2-core/8 GiB container cross-build PASSED, matching PE exports/imports, 2 parser tests PASS.
- Temporary instrumented backpressure DLL sha256 86e43745ff10129b2292a3787ac8185455dc4949b559f0891054ff3eb647f600 loaded and runtime-tested. xterm-induced occluded Present/flushes **~19.01/s**, GPU **44–50 W** versus original **~410/s / 348 W**; foreground recovered at **171–172/s**. Detailed report: docs/DXVK_OCCLUSION_BACKPRESSURE_RUNTIME_RESULT_2026-12-08.md.
- The game exited, GPU recorder finished, prefix original d3d11.dll restored and SHA-256 532a5aa9bd06641397767c47dd768eca5b45c99739641bcbd8acdbac56448971 verified. This is **a successful controlled runtime test**, not a permanent installed fix.
- **OWNER ACTION REQUIRED:** Steam's Launch Options still point to the one-shot test wrapper. Restore to DXVK_CONFIG="dxvk.maxFrameRate=171" %command% in Steam UI. No other runtime test or permanent deployment authorized.

## 2026-12-08 17:04 — Verified DXVK occluded-present runaway

- Runtime diagnostic succeeded after explicitly setting WINEDLLOVERRIDES=d3d11=n;dxgi=n in the one-shot runinprefix wrapper. Compiled exact-source DXVK DLL was confirmed loaded and produced SODDIAG output.
- xterm-induced hidden-game GPU peak 348 W / 100% busy; game gfx ~99.7%; ~13.3-second sustained runaway. Present diagnostic observed 5,445 occluded results and one-second samples ~351–431 occluded calls/s, with matching forced flushes, exceeding configured 171 FPS pacing. Detailed figures and evidence: docs/DXVK_PRESENT_RUNAWAY_RUNTIME_FINDINGS_2026-12-08.md.
- Game exited via scoped SIGTERM, wrapper hash-verified original prefix d3d11.dll restoration, GPU 33 W / 4% busy. 90-second GPU recorder exited normally. Runtime bug is diagnosed but not fixed.
- Steam temporary launch options still require owner restoration to DXVK_CONFIG="dxvk.maxFrameRate=171" %command% using Steam UI. No further launch, deployment, or patch is authorized.

## 2026-12-08 16:55 — Live diagnostic aborted and restored

- Owner reported severe system lag and approximately 0.1 FPS immediately after launching via one-shot runinprefix wrapper. Sol terminated only Shape of Dreams PID 451213 with SIGTERM; process exited, wrapper recorded exit_code=0 and POST-LAUNCH RESTORE VERIFIED.
- Verified immediately afterward: game stopped; GPU 37 W / 7% and then 35 W / 4%; original prefix d3d11.dll hash 532a5aa9bd06641397767c47dd768eca5b45c99739641bcbd8acdbac56448971 matches saved backup.
- Evidence: .local/run-20261208/steam-2444750.log contains zero SODDIAG markers, repeated wined3d_context_gl_bind_shader_resources errors (shader requires 37 samplers but OpenGL path supports 32), and GL_INVALID_OPERATION glUseProgram(program not linked). No DXVK-specific log files produced. Therefore this run used WineD3D/OpenGL rather than the intended DXVK instrumentation; no presentation/occlusion hypothesis was tested.
- Likely root of diagnostic startup failure: Proton runinprefix does not run setup_prefix() (which otherwise sets DXVK native d3d11/dxgi overrides); needs verification before any future attempt.
- No further game launch is approved or planned. Steam temporary launch options must be restored by owner via Steam UI to DXVK_CONFIG="dxvk.maxFrameRate=171" %command%. Prefix DLL original already restored.

## 2026-12-08 — Sol-owned compiled DXVK diagnostic (not deployed)

- Sol-owned branch and workspace: chatgpt/dxvk-present-occlusion-run at /home/reason/Projects/ChatGPTProjects/ShapeOfDreams-XWaylandFocus, initialized from Forge checkpoint b12013f1c8476dc23624c9acb9d8cc65491ee24f. Forge worktree untouched.
- Forge's zero-context patch applied at the ends of the C++ files rather than the intended locations. Replaced with a contextual patch against exact GE DXVK source ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6 and added elapsed_ms plus actual calls-per-second parsing.
- Verified: exact source and recursive pinned submodules; two Python parser tests; 168-step cross-build/link of 64-bit d3d11.dll in capped 2-core Fedora 45 Podman builder; PE architecture, matching original D3D11 exports/import DLL names, SODDIAG marker.
- Built artifact: .local/build/dxvk-exact-src/build-soddiag/src/d3d11/d3d11.dll; SHA-256 811c2ca6ed16d1872af929cb93499d92d9e62c64263804c9d12bed4fe20978fb.
- Original preserved under .local/backup/shape-of-dreams-app2444750-d3d11-original-20261208.dll; SHA-256 532a5aa9bd06641397767c47dd768eca5b45c99739641bcbd8acdbac56448971. Original prefix DLL is unchanged.
- BLOCKER: installed GE-Proton11-17 proton script's setup_prefix() performs try_copy of DXVK d3d11.dll on normal Steam launches (waitforexitandrun). Simply replacing the prefix DLL before normal launch would be undone. Proton runinprefix skips prefix setup but uses a distinct launch path, which could alter behavior; requires owner approval for that changed method or an alternative.
- 2026-12-08 16:51:49 failed Steam launch: before wrapper invocation, prefix d3d11.dll reverted from diagnostic hash to original hash. Wrapper failed closed (exit 71), game did not launch, no Proton runtime logs. The original prefix DLL is intact.
- 2026-12-08 16:53:11 wrapper corrected to stage verified diagnostic DLL after Steam's own prefix refresh and before invoking Proton runinprefix. Offline simulated Steam launch verified the complete staging, run-argument substitution, automatic hash-verified restore, and rejection of unexpected DLL hashes. This is NOT a successful game launch.
- No successful game launch or runtime diagnostic has occurred. The original live prefix DLL remained verified after the failed launch; build container removed.

## Current milestone

**Backpressure fix source built and verified in a controlled in-game test** on
December 8, 2026. Occluded presents/flushes reduced from ~410/s to ~19/s;
occluded GPU power reduced from 348 W to ~44–50 W. Normal foreground 171 FPS
and refocus recovery were observed. See
docs/DXVK_OCCLUSION_BACKPRESSURE_RUNTIME_RESULT_2026-12-08.md.

**No permanent fix is installed.** The original prefix d3d11.dll has been
hash-restored, and the game is stopped.

## Current owner

Reason decides whether to approve permanent deployment of the verified patch.
Sol has completed the scoped integration/build/test and rollback.

## Next action

Reason must restore Steam's diagnostic Launch Options to
DXVK_CONFIG="dxvk.maxFrameRate=171" %command% before any normal launch.
A permanent install is not approved by this completed test mission.

## Important constraints

- Forge owns /home/reason/Projects/ForgeProjects/ShapeOfDreams-XWaylandFocus.
- Exchange committed work through handoff.
- Mirror every meaningful checkpoint to the GitHub remote named github.
- A complete checkpoint requires local HEAD, handoff, and github to have the same full SHA.
- Preserve meaningful work with commits/checkpoints before switching agents.
