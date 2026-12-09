# Qwen -> Forge Handoff

### Addendum 2026-12-09 — Publication mission: GitHub release of the consolidated fork

Reason authorized publishing the consolidated final fork. This mission
prepared the repository for public distribution and published one release:

- Repository: https://github.com/Reason7322/ShapeOfDreams-XWaylandFocus
  (visibility set to public as part of this mission).
- Branch published: `qwen/shape-of-dreams-native-wayland`; the publication
  commit adds README/LICENSE/licensing, `docs/BUILDING.md`, preserved
  workspace notes, and record updates. No patch, tool, or test content
  changed; the verified patch identities are unchanged.
- Release: tag `v1.0.0`, asset `GE-Proton11-17-SoD-Fix-v1.0.0.tar.gz`
  (full installed tool, `__pycache__` excluded) plus `SHA256SUMS.txt`.
  Archive contents were verified against the live installed build:
  `d3d11.dll` `6fa60319...97a7`, `dxgi.dll` `88244f8b...4f6c`.
- The four obsolete experimental derivatives under the ChatGPTProjects
  rollback archive were NOT published, per mission instruction.

No rebuild occurred; the published binaries are the already-verified pair.
Exact archive SHA-256, release URL, and final remote SHAs are in the
completion report and PROJECT_STATUS.md. No action is required from Forge;
do not re-audit previously verified hashes without a specific trigger.

One potential next action (if Reason wants it): continue the open
native-Wayland hidden GPU power investigation per PROJECT_STATUS.md.

### Addendum 2026-12-09 — v2 deployment-path error found and corrected; awaiting owner deployment + runtime test

The owner-executed v2 deployment was flawed: `tools/deploy-nativefix-v2.sh`
installed the custom pair into `files/lib/wine/x86_64-windows/`, but
GE-Proton11-17's `proton` script loads the DXVK pair from
`files/lib/wine/dxvk/<arch>/`. The `-NativeFixV2` runtime test therefore
ran STOCK DXVK (confirmed live: its `dxvk/` dir holds base identities
`532a5aa9...`/`65e326f2...`; the game prefix holds the `-SoD-Fix` pair
`86e43745...`/`65e326f2...`). The "v2 no freeze" observation is invalid;
the continued ~340 W hidden draw does not prove v2 failed. Sol's finding
confirmed independently.

Corrected procedure (CODED, offline-TESTED, NOT deployed):
`tools/deploy-nativefix-v2.sh` now uses the verified `GE-Proton11-17-
SoD-Fix` as parent (identity-checked before copying), deploys the same v2
pair (`6fa60319...`/`88244f8b...`, re-hashed, no rebuild needed) into the
CORRECT dxvk path of a new derivative
`GE-Proton11-17-SoD-NativeFixV2B`, and verifies hashes pre/post. New
read-only `tools/verify-nativefix-v2-runtime.sh` checks the game prefix
after launch. Script validated end-to-end on a synthetic /tmp parent; the
live write step needs owner execution (Qwen sandbox read-only under
Steam). All existing derivatives untouched.

Do NOT redo: the deployment-path investigation (done, confirmed), v2
artifact verification (hashes/source/tests re-checked, 23/23 OK), deploy
script logic test (synthetic end-to-end passed).

One potential next action: Reason runs
`bash /home/reason/Projects/QwenProjects/ShapeOfDreams-XWaylandFocus/tools/deploy-nativefix-v2.sh`,
selects `-NativeFixV2B`, launches gameplay; then prefix verification and
the coordinated runtime test proceed per
`docs/DXVK_MINIMIZED_EARLY_RETURN_V2.md`. Diagv2 WIP stays unbuilt unless
the correctly deployed v2 fails.
### Addendum 2026-12-09 — runtime result: v2 fixed the freeze, NOT the hidden GPU power; combined diagnostic+v2 WIP preserved unbuilt

Reason runtime-tested the deployed `GE-Proton11-17-SoD-NativeFixV2`:
**no freeze** on workspace switch or move-to-workspace (confirms the
frame-latency semaphore starvation mechanism), but **hidden GPU power
still ~340 W** when not in focus. Power acceptance criteria unmet;
PRODUCT INCOMPLETE.

Open question: does the v2 minimized gate fire in the ~340 W state at
all? If `wsi::isMinimized` is false there, presents proceed
unthrottled and no power change is possible.

WIP preserved unbuilt: `.local/build/dxvk-diagv2-src` = pristine
`ac01fcec` dxgi source + verified base patch + the existing dxgi-present-
return diagnostic patch (applied cleanly via GNU patch), with the v2 gate
(release + 50 ms pace, recorded through `recordAndReturn`) layered on
top. Not compiled; no patch artifact/receipts yet. Purpose: one capture
yields both present rates and window-state dimensions.

Pre-note checkpoint: `a28a8d6fee0b9bb91acd3e42c7871dfbefc56f07`
(local == handoff). GitHub mirroring still auth-blocked.

One potential next action: build the diagv2 tree, emit patch + receipts,
prepare a `NativeDiagV2` deploy script, request one owner capture
(8/12/8 s, `DXVK_LOG_LEVEL=info`, GPU power sampled).

### Addendum 2026-12-09 — v2 deployed by owner; hashes independently re-verified

Reason ran `tools/deploy-nativefix-v2.sh` (after Qwen fixed two script
bugs: receipt awk patterns and the Steam vdf schema — commit `a3ec59d`);
output `DEPLOYED OK`. Qwen re-hashed the installed pair in
`GE-Proton11-17-SoD-NativeFixV2/files/lib/wine/x86_64-windows/`:
`d3d11.dll` `6fa6031995b14cef9a2bd81960079f2555ee16d20dac7289530b61b9f82e97a7`,
`dxgi.dll` `88244f8bed665acc4845f3e161b1b90be9b7a7bb8a4b0fedfbbfe284bc1c4f6c`
— identical to the build receipts. Remaining acceptance unchanged:
owner-executed gameplay runtime test (171 FPS foreground, no freeze on
workspace switch, sustained low hidden GPU power, reliable restoration,
repeated transitions, post-recreation behavior). If it freezes: capture a
Wine `+sync` trace before any further patch.

## 2026-12-09 — v1 freeze root-caused in source; latency-safe v2 built; deployment blocked by sandbox (Qwen)

- Original goal: eliminate Shape of Dreams' background GPU runaway under
  native Wine Wayland without freezing gameplay. v1 (effect-agnostic
  minimized early return) failed runtime verification twice: the game
  froze immediately on every workspace switch (main thread in
  `ntsync_schedule`, 30 threads in ntsync, 92 in futex, GPU idle).
- Source finding: `DxgiSwapChain::PresentBase` is the only Present entry;
  its early return skips `D3D11SwapChain::Present`/`SyncFrameLatency`, the
  only code releasing the frame-latency semaphore. Waitable objects exist
  only on flip-model swapchains, so upstream's legacy-only gate could
  never starve one — v1's effect-agnostic gate did. This explains the
  freeze and reconciles RUN2 (pre-recreation health, post-recreation
  runaway). Flagged as hypothesis: the exact blocked object is not proven;
  if v2 freezes, capture a Wine `+sync` trace before patching again.
- New artifact `patches/dxvk-v3.2-24-dxgi-minimized-early-return-v2.patch`
  (SHA-256 `935a2de13d5df02d51ed8d6f199085cbe28a0812bfeccad63ee4773166f48fb9`):
  same gate, plus flag-guarded `ReleaseSemaphore`/`CloseHandle` of the
  frame-latency event per skipped present and a 50 ms pace matching the
  verified XWayland patch. Stateless; stacks on the unchanged base patch
  (`0abb3a5e...fe3b7e`). v1 patch preserved untouched.
- Tests: `tests/test_dxgi_minimized_early_return_v2_patch.py` (4 tests);
  suite **23/23 OK**. Patch verified by dry-run and application against
  pristine source; result byte-matches the build tree.
- **BUILT:** yes — `.local/build/dxvk-fix2-src/out/dxvk-shapeofdreams-
  native-wayland-fix-v2/x64/`: `d3d11.dll`
  `6fa6031995b14cef9a2bd81960079f2555ee16d20dac7289530b61b9f82e97a7`,
  `dxgi.dll` `88244f8bed665acc4845f3e161b1b90be9b7a7bb8a4b0fedfbbfe284bc1c4f6c`
  (receipts `.local/build/receipts/dxvk-fix-v2-SHA256SUMS`). PE32+ x86-64,
  exports identical to the diag reference pair.
- **DEPLOYED:** no — enforced sandbox is read-only under
  `~/.local/share/Steam`. Owner runs `tools/deploy-nativefix-v2.sh`
  (hash-verified reflink copy into new `GE-Proton11-17-SoD-NativeFixV2`;
  existing derivatives untouched; rollback = delete the directory).
- Remaining acceptance: owner-executed deployment + gameplay runtime test
  (171 FPS foreground, no freeze on workspace switch, sustained low hidden
  GPU power, reliable restoration, repeated transitions, post-recreation
  behavior) per `docs/DXVK_MINIMIZED_EARLY_RETURN_V2.md`.
- One potential next action: Reason runs the deploy script and the
  gameplay test; if it freezes, collect a Wine `+sync` trace instead of
  patching blind.

— Qwen

## 2026-12-09 — Minimized early-return correction implemented and built offline (Qwen)

- Original goal: eliminate Shape of Dreams' background GPU runaway under both
  XWayland and native Wine Wayland. XWayland is runtime-verified fixed via
  `GE-Proton11-17-SoD-Fix`; native Wayland is PRODUCT INCOMPLETE pending an
  owner-authorized runtime capture.
- Authorized milestone: implement and offline-verify the proposed one-line
  DXGI correction (effect-agnostic `wsi::isMinimized` early return), keep the
  abandoned latch candidate untouched, build the matching DLL pair, document
  compatibility risks, and propose runtime verification. No game launch,
  deployment, Steam/Proton/LACT change, or live-file modification.
- Completed: new `patches/dxvk-v3.2-24-dxgi-minimized-early-return.patch`
  (single hunk in `DxgiSwapChain::PresentBase`; gate is now
  `if (wsi::isMinimized(m_window)) return DXGI_STATUS_OCCLUDED;`). Applied
  on the unchanged verified base patch in isolated workspace
  `.local/build/dxvk-fix-src` after both dry-run methods passed
  (`git apply` itself is blocked by the pre-existing broken submodule
  symlink; GNU `patch --forward --batch -p1` used). Built pair:
  `out/dxvk-shapeofdreams-native-wayland-fix/x64/d3d11.dll`
  `35023cacc7209928870d367f476a394b0e2152c8b183bf9895cc4d42f8f6d388` and
  `dxgi.dll` `d33235cc0984626b9c9b4b90c122ebd1d92cfbb4e283d5ba97b4c81275eca2e1`
  (receipts in `.local/build/receipts/dxvk-fix-SHA256SUMS`); PE32+ x86-64,
  export surfaces identical to the diag reference pair.
- Tests: new `tests/test_dxgi_minimized_early_return_patch.py` (3 tests);
  full suite **19/19 OK**.
- Risks documented in `docs/DXVK_MINIMIZED_EARLY_RETURN_FIX.md`: deviation
  from documented Windows DXGI behavior for minimized flip-model swapchains;
  frame-latency semaphore starvation while minimized (source-checked, no
  drift, clean resume on restore); the diagnostic patch cannot stack on this
  fix (overlapping hunk) so an instrumented capture needs a regenerated
  combined patch; hidden-without-minimize states remain uncovered.
- Remaining acceptance: one owner-authorized controlled native-Wayland
  capture (8 s focused / 12 s other-workspace / 8 s refocused, GPU power
  sampled, game confirmed foreground before start) showing hidden-phase
  power near the 44-50 W band, no hidden `S_OK` presents, ~171/s foreground
  resume, and no refocus hang.
- One potential next action: Reason authorizes staging the built pair into a
  new temporary derivative and running that capture (behavior/power-only
  with these DLLs).

— Qwen

## 2026-12-09 — Root-cause the missing diagnostic logs and correct the runbook (Qwen)

- Original goal: eliminate Shape of Dreams' background GPU runaway under both
  XWayland and native Wine Wayland. XWayland is runtime-verified fixed via
  `GE-Proton11-17-SoD-Fix`; native Wayland is PRODUCT INCOMPLETE pending one
  owner-authorized controlled capture.
- Authorized milestone: diagnose why the staged diagnostic DLLs produced no
  `d3d11.log`/`dxgi.log` during the 02:25 game run, then correct the runbook.
  No rebuild, reinstall, Steam-setting change, or game launch.
- Confirmed root cause (Sol's finding, independently verified): both installed
  GE-Proton derivatives contain `self.env.setdefault("DXVK_LOG_LEVEL", "none")`
  ("for performance, logging is disabled by default"; the `info` setdefault
  applies only with `PROTON_LOG` set), and DXVK `Logger::emitMsg`
  (`src/util/log/log.cpp`) opens its log file only on the first message that
  passes the level filter. With the Proton default every `Logger::info`
  SODDIAG record is dropped and no log file is created, even with a valid
  writable `DXVK_LOG_PATH`. Steam `gameprocess_log.txt` confirms the 02:25 run
  used `GE-Proton11-17-SoD-NativeDiag` with the intended `DXVK_LOG_PATH`, and
  the built source contains the SODDIAG records; the staged DLLs
  (`d3d11.dll` `fbb8602...`, `dxgi.dll` `c36dc24...`) are unchanged and
  sufficient.
- Smallest corrective action, owner step only: add `DXVK_LOG_LEVEL=info` to
  the existing Shape of Dreams launch options; `setdefault` respects an
  explicit value.
- Changes in this checkpoint: `docs/NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md`
  step 4 now includes `DXVK_LOG_LEVEL=info` with an explanatory note;
  `tests/test_native_wayland_diagnostic_procedure.py` gains
  `test_launch_options_enable_dxvk_file_logging` pinning it;
  `PROJECT_STATUS.md` records the root cause and Reason's preliminary
  observation (~290 W max, no ~340 W runaway during informal focus/window
  tests; anecdotal, not proof). Lightweight suite: **16/16 tests OK**.
- The unfinished working-tree change to
  `patches/dxvk-v3.2-24-dxgi-present-return-diagnostic.patch` was preserved
  untouched and deliberately NOT committed.
- Remaining acceptance: Reason applies the launch-option change, then repeats
  the controlled 8 s focused / 12 s other-workspace / 8 s refocused
  native-Wayland capture with the existing staged DLLs, confirming the first
  `SODDIAG dxgi-present-return` line appears before interpreting rates.
- One potential next action: the owner-authorized repeat capture described
  above.

— Qwen

## 2026-12-09 — Multi-log parser milestone completed offline (Qwen)

- Original goal: eliminate Shape of Dreams' background GPU runaway under both
  XWayland and native Wine Wayland. XWayland remains runtime-verified fixed via
  the installed `GE-Proton11-17-SoD-Fix`; native Wayland is PRODUCT INCOMPLETE
  pending one owner-authorized diagnostic capture.
- Authorized milestone (narrow, offline): finish multi-file log summarization in
  Qwen's own worktree at `/home/reason/Projects/QwenProjects/ShapeOfDreams-XWaylandFocus`,
  branch `qwen/shape-of-dreams-native-wayland`, from incoming Forge checkpoint
  `5b82780889f95b52cf93563016f6dc83b693f077`. No DLL compilation, Proton install,
  Steam/Hyprland change, game launch, or heavyweight test occurred.
- Completed: `tools/summarize_present_diagnostic.py` now accepts one or more log
  files; separate `d3d11.log` + `dxgi.log` are merged in argument order but printed
  as distinct record families with per-record rates from measured `elapsed_ns`.
  Missing paths exit non-zero with an explicit error. The previously added unrun
  test `test_merges_separate_d3d11_and_dxgi_log_files` was executed and passes;
  the full lightweight suite ran green: **15/15 tests OK**. Manual checks confirmed
  two-file merging, single-combined-log backward compatibility, usage on no arguments,
  and non-zero exit for nonexistent paths. The runbook step 6 now documents the
  two-log invocation `<d3d11-log> [dxgi-log]` with a warning that only one family in
  output means half the evidence was lost; single-file remains valid. Both patch stacks
  were not applied together (diagnostic and candidate remain alternative second patches).
- Checkpoint: `62b950734f96af5f0a80662c80a8cdf4e20c13b8`, verified identical on local HEAD,
  handoff remote, and github. The XWayland patch stack remained untouched; the installed
  `GE-Proton11-17-SoD-Fix` tool was not modified.
- Remaining acceptance: an owner-authorized isolated diagnostic build (both matching x64 DLLs),
  temporary-tool staging into a separate derivative, and controlled 8 s focused / 12 s other-workspace /
  8 s refocused native-Wayland capture per the corrected runbook in `docs/NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md`.
  Candidate applicability requires measured outer-DXGI fullscreen occlusion followed by forced windowed transition.
- One potential next action: Reason separately authorizes that contained diagnostic build and runtime capture;
  use the correction candidate only if its measured signature supports it.

— Qwen

## 2026-12-09 — Independent verification of repaired patch stacks (Qwen)

Qwen completed the targeted independent check requested in
`handoffs/SOL_TO_QWEN.md`: fresh isolated scratch clones at pinned DXVK
`ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`, one per stack (base +
diagnostic; base + candidate). All four dry-run methods
(`git apply --check`, GNU `patch --dry-run --batch --fuzz=0 -p1`) passed for
base and second-stage patches; application and `git diff --check` were clean;
the two second-stage patches were never combined. Lightweight suite: 15/15
OK. Patch SHA-256 values match Sol's recorded hashes. No builds, installs,
Steam changes, or game launches. Remaining acceptance is unchanged: the
owner-authorized two-DLL diagnostic build, temporary `GE-Proton11-17-SoD-NativeDiag`
staging, and controlled 8 s / 12 s / 8 s native-Wayland capture.

— Qwen

## 2026-12-09 — RUN2 native-Wayland capture analysis (Qwen)

Reason authorized the controlled native-Wayland diagnostic capture
(`GE-Proton11-17-SoD-NativeDiag` + `DXVK_LOG_LEVEL=info`). RUN2 ran
04:28:50.5–04:29:18.6 with the game running; an owner-authorized timer
terminated the game around 04:33, invalidating RUN3 (04:34–04:35; counters
frozen at final line counts, GPU 44–58 W idle). This session was offline
analysis of `.local/capture-logs/` only: no tests run, no builds/installs, no
game launches, no Steam/system changes. Incoming checkpoint `42f2d1d` plus the
previously uncommitted diagnostic-patch working-tree edit (+2/−1), which this
checkpoint now preserves; that edited blob's dry-run status is not recorded
and must be re-verified before build use.

What the logs establish (all numbers from the artifacts, parser totals
cross-checked):

- Session: 486,424 outer presents / 2,916.2 s (first present ≈ 03:44:54, log
  end ≈ 04:33:30). 385,582 presents (79.3%) occurred while hidden at avg
  191.2/s; visible steady state held ~171/s. Cumulative SODDIAG `elapsed_ns`
  matched RUN2's wall-clock anchors within ~0.05 s.
- RUN2 never measured a focused phase: every RUN2 record shows
  `windowed=1 foreground=0 wsi_occluded=1 minimized=1`; no `foreground=1`
  record exists after ~04:08:11 through the kill. The refocus case is
  unanswered — the minimized window was never restored by workspace dispatch.
- Hidden-state signature: all inner presents succeeded (`last_hr=0`) at
  269–325/s, above the 171 limiter in every RUN2 phase. Inner `VK_NOT_READY`
  fired in only 0.29% of presents, so the verified XWayland backpressure
  trigger essentially never occurs on native Wayland.
- Mechanism changed at swapchain recreation: until t≈727.4 s hidden presents
  returned `DXGI_STATUS_OCCLUDED` at ~18/s (minimized early-return, legacy
  swap effect); after three creations at t≈726.8–742.8 s, hidden presents
  returned `S_OK` at 200–370/s for the remaining ~25 minutes (all of RUN2).
  The differing swap effect is inferred from per-instance counters, not logged.
- The anchor "anomaly" (~1600 lines/s) was raw-line noise: 1,846,867 of
  1,849,717 d3d11.log lines are per-present presenter messages ("Absolute
  timing enabled", "Unable to determine display refresh rate", "Report queue
  overflow") caused by the broken past-presentation-timing loop on hidden
  surfaces. The ~1/s SODDIAG stream is the trustworthy signal.
- Candidate implication: its latch requires `!minimized && !Windowed &&
  wsiOccluded`; RUN2's hidden state (`minimized=1`, later `Windowed=1`) never
  satisfies that, so the candidate would never have armed. No observed state
  in the session satisfies its arm condition. Do not spend an authorized
  capture testing it as-is.

Uncertainties: who set `WS_MINIMIZE` and who forced the windowed transition
are not logged (need Wine `waylanddrv`/`keyboard` trace channels); the
200–370/s hidden ceiling mechanism is not logged; no GPU power was sampled
during RUN2.

Remaining acceptance: unchanged — PRODUCT INCOMPLETE. The native-Wayland
background GPU runaway still lacks a verified fix. A fix-direction decision is
needed from Reason (candidate latch re-target vs Wine-trace investigation),
and any verification capture must confirm the game is actually
foreground/unminimized before starting, sample GPU power during the run, and
anchor on SODDIAG record counts rather than raw line counts.

One potential next action: Reason chooses between (a) an offline source
revision re-targeting the candidate latch to `!foreground && (minimized ||
wsi_occluded)`, or (b) a Wine-trace-channel capture to establish who
minimizes the window, before any build/deployment authorization.

— Qwen
