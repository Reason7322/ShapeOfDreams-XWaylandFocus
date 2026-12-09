# ShapeOfDreams-XWaylandFocus - Project Status

## 2026-12-09 — Sol: correction to published native-Wayland runtime result

The release was published with an outdated claim that native-Wayland hidden
GPU power remained unresolved. That assessment came from a test later shown
to have used the wrong Proton DXVK deployment path; it does not describe the
correctly installed `GE-Proton11-17-SoD-Fix` v2 release.

**Verified deployment:** Sol independently checked the v2 `d3d11.dll` and
`dxgi.dll` SHA-256 hashes in the canonical Proton installation and the active
game Wine prefix, and verified that the game loaded those DLLs. The correct
path is `files/lib/wine/dxvk/x86_64-windows/`, not the parallel
`files/lib/wine/x86_64-windows/` directory.

**Verified gameplay:** Reason reported 22 minutes of native-Wayland gameplay,
reaching World 3; multiple workspace and focus switches involving native
Wayland and XWayland windows; no repeat of the v1 freeze; locked 171 FPS and
~5.8 ms frametimes in the foreground; and ~45 W while hidden (3% GPU
utilization in the supplied screenshot). Sol's earlier independent hidden
power samples with the correct DLLs were ~45–58 W.

**Outcome:** The native-Wayland hidden-power and resume objectives are
satisfied for the tested machine/configuration. Other GPUs, compositors,
longer sessions, and unusual swapchain states have not been independently
validated. This correction changes documentation only; the working DLLs,
release archive, and v1.0.0 tag are unchanged. Historical entries below
remain as evidence of intermediate failures, not the current product state.

## 2026-12-09 — Qwen: publication mission — public GitHub release of GE-Proton11-17-SoD-Fix

Reason authorized publishing the consolidated final fork. This mission
prepared the repository for public distribution and published exactly one
release. No rebuild occurred; the installed tool, game files, saves, and
system configuration were not altered.

Completed in this mission:

- Repository content for public distribution: user-facing `README.md`
  (installation, Steam selection, launch options, verified behavior, known
  limitations), root `LICENSE` (zlib for the repository's own artifacts)
  plus `licenses/` (Valve Proton, DXVK, OFL, and AV1 patent texts with
  `NOTICE.md` attribution), `docs/BUILDING.md` (source pin, patch stack with
  SHA-256 identities, toolchain, verified binary identities, deployment
  caveats), and `docs/WORKSPACE-NOTES.md` (preserved internal notes).
  `.gitignore` now excludes `.local/` and `__pycache__/`. No patch, tool,
  or test content changed; lightweight suite re-run: 23/23 OK.
- Release asset built directly from the live installed tool:
  `GE-Proton11-17-SoD-Fix-v1.0.0.tar.gz` (662,366,775 bytes, all
  `__pycache__` excluded), SHA-256
  `dfe5d9ef7167ea90d12c8137542cd715d3be1dd14f5da3eeda3b7b2c8a1605bb`,
  published alongside `SHA256SUMS.txt`.
- Archive verification: `d3d11.dll`/`dxgi.dll` were extracted FROM the
  archive and hashed; results `6fa60319...97a7`/`88244f8b...4f6c` are
  identical to the installed working build and Sol's pinned hashes. The
  stock `files/lib/wine/x86_64-windows/` pair was confirmed untouched
  (`8eb96beb...`/`1c904f74...`), i.e., the custom pair exists only at the
  correct `files/lib/wine/dxvk/x86_64-windows/` path.
- Publication executed on GitHub immediately after this checkpoint commit,
  in order: branch `qwen/shape-of-dreams-native-wayland` pushed to the
  `github` remote (fast-forward from `a9c5359`), repository visibility set
  to public, tag `v1.0.0` and release `GE-Proton11-17-SoD-Fix v1.0.0`
  created from this commit with both assets, then public accessibility
  verified unauthenticated. Exact remote SHAs and the release URL are in
  the completion report.
- The four obsolete experimental derivatives (ChatGPTProjects rollback
  archive) were NOT published, per mission instruction.

**TESTED:** structural suite 23/23; archive hash verification passed.
**DEPLOYED:** N/A — the live tool was not changed. **GAME LAUNCHED:** no.
**POST-PUBLICATION CORRECTION:** the above "hidden GPU power remains
open" assessment was superseded by Sol and Reason's verified 22-minute test
of the correctly installed v2 DLLs (see the newer entry at the top of this
file). The measured native-Wayland hidden-power and resume objectives passed
on the owner's configuration; wider hardware/compositor coverage remains
unverified. Further investigation is optional, not a prerequisite for this
release.

## 2026-12-09 — Qwen: v2 deployment-path error confirmed and corrected; owner deployment + runtime test pending

**Deployment error (confirmed independently; supersedes the runtime claim
in the entry below).** The owner-executed v2 deployment used
`tools/deploy-nativefix-v2.sh`, which installed the custom pair into
`files/lib/wine/x86_64-windows/`. GE-Proton11-17's `proton` script actually
loads the DXVK pair from `files/lib/wine/dxvk/<arch>/` (`arch_pe_dir(
"wine/dxvk", ...)`, proton-script lines 789-790 and 1550-1553; same path as
documented in the SoD-Fix install receipt). Live check: the
`GE-Proton11-17-SoD-NativeFixV2` derivative's `dxvk/x86_64-windows/` still
holds the STOCK pair (`d3d11.dll` `532a5aa9...`, `dxgi.dll` `65e326f2...` =
base identities), while the custom v2 pair sits unused in the wrong
directory. The game prefix (`compatdata/2444750`) currently holds the
SoD-Fix pair (`86e43745...`/`65e326f2...`), i.e. the last
prefix-writing launch used `-SoD-Fix`. Therefore the earlier "v2 no longer
freezes" observation did NOT involve the v2 DLLs, and the continued ~340 W
hidden power draw does not prove v2 failed. Sol's independent finding is
confirmed.

**Correction implemented (CODED; offline-TESTED; not yet DEPLOYED).**

- `tools/deploy-nativefix-v2.sh` corrected: parent is now the verified
  `GE-Proton11-17-SoD-Fix` derivative (script verifies its installed
  identities `86e43745...`/`65e326f2...` before copying); installs the
  SAME v2 pair into the correct `files/lib/wine/dxvk/x86_64-windows/` path
  of a NEW separately named derivative
  `GE-Proton11-17-SoD-NativeFixV2B`; unique Steam identity; pre/post hash
  verification; `SOD_TOOLS` env override added for synthetic testing. All
  existing derivatives (including the mis-placed `-NativeFixV2`) preserved
  untouched.
- Reused the already-built v2 pair without rebuilding: `d3d11.dll`
  `6fa60319...97a7`, `dxgi.dll` `88244f8b...4f6c` — re-hashed from
  `.local/build/dxvk-fix2-src/out/dxvk-shapeofdreams-native-wayland-fix-v2/
  x64/`, matching the receipts and Reason's pinned hashes. No genuine build
  problem found: the source tree carries the v2 gate (ReleaseSemaphore +
  50 ms pace) and the base backpressure patch; lightweight suite re-run
  **23/23 OK**; v2 `d3d11.dll` binary carries the `SODDIAG d3d11-present`
  marker. (The 23 MB vs SoD-Fix's 6.8 MB d3d11 size is unstripped offline
  builds vs GE's stripped build, not a content difference; source diff
  between build trees shows only the expected dxgi gate change.)
- New `tools/verify-nativefix-v2-runtime.sh`: READ-ONLY check that the
  game prefix's `system32` received the exact v2 pair (a copy into the
  Proton tool directory alone is insufficient). It currently FAILS as
  expected (prefix still holds the SoD-Fix pair); it must pass after
  Reason deploys `-NativeFixV2B` and launches the game with it.
- Deployment logic validated end-to-end against a synthetic parent tree in
  `/tmp`: `DEPLOYED OK`, exact hashes at the dxvk path, re-run refused.
  Running it against the live Steam tree passes all read-only prechecks and
  is then blocked by the sandbox (read-only under `~/.local/share/Steam`),
  so the owner command remains exactly:
  `bash /home/reason/Projects/QwenProjects/ShapeOfDreams-XWaylandFocus/tools/deploy-nativefix-v2.sh`

**DEPLOYED:** no — pending owner execution. **RUNTIME VERIFIED IN GAME:**
no — PRODUCT INCOMPLETE, acceptance unchanged.

One potential next action: Reason runs the deploy command above, selects
`GE-Proton11-17-SoD-NativeFixV2B`, launches populated-world gameplay at
the 171 FPS limit; Qwen then runs `tools/verify-nativefix-v2-runtime.sh`
and coordinates the workspace-switch / foreground-restoration / hidden
GPU-power test per `docs/DXVK_MINIMIZED_EARLY_RETURN_V2.md`. Only if the
correctly deployed v2 fails, continue with the preserved combined
diagnostic+v2 WIP (`.local/build/dxvk-diagv2-src`).
## 2026-12-09 — Qwen checkpoint: v2 freeze fix confirmed at runtime; hidden GPU power NOT fixed; combined diagnostic+v2 WIP preserved

- Runtime result (Reason, v2 deployed as `GE-Proton11-17-SoD-NativeFixV2`):
  **no freeze** on workspace switch or when moving the game to another
  workspace — the frame-latency semaphore starvation mechanism is
  confirmed by this outcome. However, **hidden GPU power is NOT fixed**:
  the game still draws ~340 W when not in focus. Acceptance criteria for
  the power issue remain unmet; PRODUCT INCOMPLETE.
- Open question: whether the v2 minimized gate fires at all in the
  ~340 W state (if `wsi::isMinimized` is false there, the gate never runs
  and presents proceed unthrottled). Deciding evidence requires a
  capture with state dimensions + present rates.
- WIP preserved (unbuilt): combined diagnostic+v2 source tree
  `.local/build/dxvk-diagv2-src` — pristine `ac01fcec` dxgi source +
  verified base patch + existing dxgi-present-return diagnostic patch
  applied cleanly, then the v2 gate (semaphore release + 50 ms pace,
  recorded via `recordAndReturn`) layered on top. Not yet compiled; no
  patch artifact generated yet. Its purpose: one capture answers both
  "is the gate firing" (occluded rate while hidden) and "what state is
  the window in" (minimized/foreground/wsi_occluded dimensions).
- Checkpoint SHA before this note: `a28a8d6fee0b9bb91acd3e42c7871dfbefc56f07`
  (local == handoff, verified). GitHub mirroring remains auth-blocked.
- One potential next action: build `.local/build/dxvk-diagv2-src`,
  generate its patch artifact + receipts, prepare a
  `GE-Proton11-17-SoD-NativeDiagV2` deploy script, then request one
  owner capture (8 s focused / 12 s hidden / 8 s refocused,
  `DXVK_LOG_LEVEL=info`, GPU power sampled) to decide the next correction.

## 2026-12-09 — Qwen: v1 freeze analyzed; latency-safe v2 correction built offline

Reason reported the v1 minimized early-return patch failing runtime
verification twice (game froze immediately on every workspace switch;
main thread in `ntsync_schedule`, 30 threads in ntsync, 92 in futex,
GPU idle 32-44 W) and authorized deployment if a real solution exists.

- Failure analysis (source + runtime evidence, documented in
  `docs/DXVK_MINIMIZED_EARLY_RETURN_V2.md`): v1's effect-agnostic early
  return in `DxgiSwapChain::PresentBase` skips the only code path that
  releases the frame-latency semaphore (`SyncFrameLatency` via
  `D3D11SwapChain::Present`). Flip-model swapchains with waitable objects
  therefore drain their count and block permanently — upstream's
  legacy-effect-only gate could never expose this because waitable
  objects are flip-model-only. This reconciles all prior observations
  (RUN2 pre-recreation health, post-recreation runaway, v1 freeze).
  Caveat: which exact object blocked is a hypothesis, not proven; if v2
  freezes, the next step is a Wine `+sync` trace, not another blind patch.
- New correction `patches/dxvk-v3.2-24-dxgi-minimized-early-return-v2.patch`
  (SHA-256 `935a2de13d5df02d51ed8d6f199085cbe28a0812bfeccad63ee4773166f48fb9`):
  same effect-agnostic gate, but it releases the frame-latency semaphore
  once per skipped present (flag-guarded, handle closed) and paces the
  hidden loop with the same 50 ms sleep as the verified XWayland patch.
  Stateless; stacks on the unchanged verified base patch
  (`0abb3a5e...fe3b7e`, hash re-confirmed). v1 patch preserved untouched.
- Tests: new `tests/test_dxgi_minimized_early_return_v2_patch.py` (4
  tests); full lightweight suite **23/23 OK**. Patch dry-run + applied
  against pristine `ac01fcec`-state source; result byte-matches the build
  tree.
- **BUILT:** yes, from `.local/build/dxvk-fix2-src` (pristine
  `dxgi_swapchain.cpp` + base patch + v2; d3d11 side byte-identical to the
  verified tree): `out/dxvk-shapeofdreams-native-wayland-fix-v2/x64/`
  `d3d11.dll` SHA-256 `6fa6031995b14cef9a2bd81960079f2555ee16d20dac7289530b61b9f82e97a7`,
  `dxgi.dll` SHA-256 `88244f8bed665acc4845f3e161b1b90be9b7a7bb8a4b0fedfbbfe284bc1c4f6c`
  (receipts `.local/build/receipts/dxvk-fix-v2-SHA256SUMS`). PE32+ x86-64,
  export surfaces identical to the diag reference pair, differs from the
  failed v1 pair. Compiled object postdates the source edit.
- **DEPLOYED:** yes (owner-executed, 2026-12-09). Reason ran
  `tools/deploy-nativefix-v2.sh`; output `DEPLOYED OK`. Qwen
  independently re-hashed the installed pair: `d3d11.dll`
  `6fa60319...97a7`, `dxgi.dll` `88244f8b...4f6c`, identical to the
  receipts; manifest verified; `GE-Proton11-17-SoD-Fix`, `-NativeDiag`,
  `-NativeFixTest` untouched. Rollback = delete the new derivative
  directory. (Qwen's own sandbox is read-only under
  `~/.local/share/Steam`, hence owner execution.)
- **NATIVE-WAYLAND RUNTIME VERIFIED:** no. **PRODUCT INCOMPLETE** —
  unchanged: acceptance requires owner-run deployment plus a gameplay
  runtime test (171 FPS foreground, no freeze on workspace switch,
  sustained low hidden GPU power, reliable restoration, repeated
  transitions, post-recreation behavior).

One potential next action: Reason runs `bash
tools/deploy-nativefix-v2.sh`, selects `GE-Proton11-17-SoD-NativeFixV2`,
and performs the gameplay runtime test from
`docs/DXVK_MINIMIZED_EARLY_RETURN_V2.md`.

## 2026-12-08 — Sol: repair two non-applying native-Wayland patch artifacts

Reason authorized Sol to repair the diagnostic and source-only candidate
patches after Qwen independently reproduced their failures on pristine
DXVK `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6` + the XWayland
backpressure base patch. Original second-stage artifacts contained fragile
zero-context hunks: one diagnostic hunk searched for the logger anchor at
an incompatible location, and the candidate likewise failed as delivered.
The prior recorded apply/dry-run claim for these exact artifacts is superseded
by the reproduced failure; it must not be used as evidence for deployment.

In Sol's **separate** worktree `/home/reason/Projects/ChatGPTProjects/ShapeOfDreams-PatchRepair`
on branch `chatgpt/native-wayland-patch-repair`, from Qwen incoming
`b8f1d10ad1732baae05fe328c3e86509677e75f9`, we regenerated:

- `patches/dxvk-v3.2-24-dxgi-present-return-diagnostic.patch`
- `patches/dxvk-v3.2-24-d3d11-outer-occlusion-backpressure-candidate.patch`

Both now use ordinary contextual `git diff` hunks derived from the exact
post-base DXVK source rather than hand-written zero-context hunks. The base
backpressure patch remains **byte-identical** to Forge's SHA-256
`0abb3a5e5721ef0f84e1503270fbe01e32951c161c568f630ff2e31770fe3b7e`.
The alternatives remain mutually exclusive and must not be stacked together.

Offline verification: two fresh source checkouts at the exact pinned DXVK
commit; each received the unchanged base patch, then either the diagnostic or
candidate second-stage patch. Both sequences passed `git apply --check`,
GNU `patch --dry-run --batch --fuzz=0 -p1`, full application, and `git diff --check`
on the resulting DXVK source. The complete project lightweight suite passed
**15/15 tests**. `.gitattributes` disables Git's whitespace lint only for
encoded patch assets, whose literal upstream context may contain whitespace;
source whitespace checking remains in effect.

**BUILT:** no. **DEPLOYED:** no. **NATIVE-WAYLAND RUNTIME VERIFIED:** no.
Neither Qwen's nor Forge's worktree, the original Sol DXVK evidence checkout,
nor any installed Proton derivative was modified. A matching two-DLL build and
native-Wayland capture remain separately owner-authorized future work.
See `handoffs/SOL_TO_QWEN.md` for the receiving steps.


## Current milestone

Deliver a native-Wayland DXVK correction that suppresses hidden-window GPU
work without freezing gameplay. v1 (effect-agnostic minimized early
return, no semaphore release) failed runtime verification twice by
starving the frame-latency waitable object. v2 (`dxgi-minimized-early-
return-v2`) releases the semaphore per skipped present and paces the
hidden loop at 50 ms; it is built offline and awaiting owner-executed
deployment plus a gameplay runtime test. See the top section and
`docs/DXVK_MINIMIZED_EARLY_RETURN_V2.md`.

## Product state

PRODUCT INCOMPLETE — the original product goal is to eliminate Shape of
Dreams' background GPU runaway under both XWayland and native Wine Wayland.
XWayland is runtime-verified fixed. Native Wayland still requires the
owner-authorized diagnostic capture and, if its signature supports the
candidate, a separate build/deployment/runtime acceptance stage.

## Allowance checkpoint — 2026-12-08

The five-hour allowance guard stopped engineering at 90%. The corrected
diagnostic patch, candidate patch, two-DLL procedure, parser rate support, and
structural tests are preserved. Before the stop, the full then-current
lightweight suite passed all 14 tests; both patch stacks also dry-ran cleanly
against pinned DXVK `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`, and the
verified XWayland patch blob remained unchanged from incoming checkpoint
`04e671eee06fabc0c9968bbc4e449d5fbe528739`.

During final review, source inspection confirmed DXVK uses separate
`d3d11.log` and `dxgi.log` sinks. A new test requiring the summarizer to accept
and merge both files was added immediately before the guard, but it was not run
and the parser/runbook implementation was not updated. This is useful WIP, not
a completed diagnostic. No tests were run after that test was added.

## Last known-good state

Sol's December 8 controlled runtime test verified the Forge backpressure patch
in-game: approximately 19 occluded presents/flushes per second and 44--50 W
hidden GPU power, with 171--172 successful foreground presents/sec on refocus.
The verified binary SHA-256 is
`86e43745ff10129b2292a3787ac8185455dc4949b559f0891054ff3eb647f600`.

Forge installed a separate Btrfs-reflinked derivative at
`/home/reason/.local/share/Steam/compatibilitytools.d/GE-Proton11-17-SoD-Fix`.
Its unique internal and display identity is `GE-Proton11-17-SoD-Fix`; only its
x64 DXVK `d3d11.dll` and `compatibilitytool.vdf` differ from the original
GE-Proton11-17 distribution. Offline integrity and metadata validation passed.
See `docs/GE_PROTON11_17_SOD_FIX_INSTALL.md`.

## Native Wine-Wayland investigation — 2026-12-08

Static source inspection establishes that the Proton Windows DXVK DLL uses
DXVK's Win32 WSI, not DXVK Native's Wayland WSI. Its fullscreen occlusion
predicate follows Wine's `GetForegroundWindow` state after 100 ms. DXGI can
therefore return `DXGI_STATUS_OCCLUDED` *after* a successful inner D3D11
present. The existing backpressure fix only responds to inner
`VK_NOT_READY`, so it deliberately does not throttle that separate path.

This is the most likely explanation for the native-Wayland workspace-switch
runaway, but there is no native-Wayland Present capture yet. Forge prepared
`patches/dxvk-v3.2-24-dxgi-present-return-diagnostic.patch`, which adds only
bounded outer-DXGI return/WSI-state logging. It is separate from the verified
XWayland patch and makes no pacing change. The parser and exact procedure are
in `docs/NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md`.

A source-only candidate is also prepared at
`patches/dxvk-v3.2-24-d3d11-outer-occlusion-backpressure-candidate.patch`.
The first version could lose backpressure after DXGI called
`SetFullscreenState(FALSE)` because the next frame became windowed. The
revised private interface forwards foreground plus fullscreen-occlusion state.
D3D11 arms its latch only after a real fullscreen occlusion, retains it while
the hidden swapchain becomes windowed, and clears it before the first
foreground inner present. A windowed/borderless start does not arm the latch,
avoiding a global non-foreground throttle. It still reuses the single existing
50 ms pre-flush gate, so outer and `VK_NOT_READY` conditions do not stack
delays. This remains an unbuilt, unverified candidate.

## Corrected diagnostic milestone — 2026-12-08

- The diagnostic patch now extends both bounded record families with measured
  `elapsed_ns`; the parser calculates actual call and flush rates.
- Outer DXGI records independently count/snapshot `m_descFs.Windowed`, Win32
  foreground state, raw `wsi::isOccluded()`, minimization, and final outer
  `HRESULT`. The existing D3D11 counters retain inner results, flushes, and
  configured target FPS.
- State changes as well as result changes trigger a bounded record, allowing a
  fullscreen occlusion followed by DXGI's forced windowed transition to be
  observed without per-frame logging.
- The future build/staging procedure requires matching x64 `d3d11.dll` and
  `dxgi.dll` from one pinned checkout and patch set, verifies PE architecture,
  imports, exports, versions, and hashes, and installs only into a separately
  named `GE-Proton11-17-SoD-NativeDiag` derivative. Rollback selects
  `GE-Proton11-17-SoD-Fix` and removes only that temporary derivative.
- Structural verification before the final multi-log test was added: the full
  lightweight suite passed, 14 tests total. Fresh exact-source dry-runs applied
  the unchanged XWayland patch followed by the
  corrected diagnostic patch, and separately the XWayland patch followed by
  the revised candidate, to DXVK
  `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`.
- BUILT: no. INSTALLED/DEPLOYED: no. GAME LAUNCHED: no. NATIVE-WAYLAND
  RUNTIME VERIFIED: no. The existing installed XWayland tool was not modified.

## Current owner

Qwen (multi-log parser milestone); Forge retains project history.

## Qwen multi-log parser checkpoint — 2026-12-09

Reason authorized a narrow offline mission in the new Qwen worktree at
`/home/reason/Projects/QwenProjects/ShapeOfDreams-XWaylandFocus`, branch
`qwen/shape-of-dreams-native-wayland`, incoming Forge SHA
`5b82780889f95b52cf93563016f6dc83b693f077`.

Completed and verified (offline, no builds/installs/game launches):

- `tools/summarize_present_diagnostic.py` now accepts one or more log files.
  A separate `d3d11.log` and `dxgi.log` can be passed together; a single
  combined log still works unchanged. Both record families are merged in
  argument order but printed separately, with rates derived from each
  record's measured `elapsed_ns`. Missing/invalid paths exit non-zero with an
  explicit error instead of silently omitting evidence.
- The previously added unrun test
  `test_merges_separate_d3d11_and_dxgi_log_files` was executed and passes; the
  full lightweight suite ran green: **15/15 tests OK** (`python3 -m unittest
  discover -s tests`). This supersedes the earlier "14/14 before final WIP"
  state.
- Manual runtime checks confirmed: two-file invocation merges both families;
  single combined file still parses; no arguments prints usage (exit 2); a
  nonexistent path is reported and exits 2 without partial output.
- The runbook `docs/NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md` step 6 now documents
  the two-log invocation `<d3d11-log> [dxgi-log]`, warns that only one family
  in the summary means half the evidence was lost, and notes single-file
  backward compatibility. The runbook structural tests still pass against it.

Checkpoint: `62b950734f96af5f0a80662c80a8cdf4e20c13b8`, verified identical on
local HEAD, `handoff`, and `github`. The XWayland patch stack was not touched;
the diagnostic and candidate patches were NOT applied together (they remain
alternative second patches).

## Next action

One potential next action: Reason separately authorizes the two-DLL diagnostic
build, temporary-tool installation, and controlled 8 s focused / 12 s other-
workspace / 8 s refocused native-Wayland capture per the corrected runbook.
Steam was not restarted, launch options were not changed, and no game run
occurred in this mission.

## Important constraints

- Forge owns /home/reason/Projects/ForgeProjects/ShapeOfDreams-XWaylandFocus.
- Exchange committed work through handoff.
- Mirror every meaningful checkpoint to the GitHub remote named github.
- A complete checkpoint requires local HEAD, handoff, and github to have the same full SHA.
- Preserve meaningful work with commits/checkpoints before switching agents.

## Qwen independent verification of repaired patch stacks — 2026-12-09

Qwen independently re-verified both Sol-regenerated second-stage patches in
fresh isolated scratch clones of the pinned DXVK source
`ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6` (shared local clone of the exact
source import, per `handoffs/SOL_TO_QWEN.md`). For each stack, in order:
`git rev-parse HEAD` matched the pin; the unchanged XWayland base patch
(`0abb3a5e5721ef0f84e1503270fbe01e32951c161c568f630ff2e31770fe3b7e`) passed
`git apply --check` and GNU `patch --dry-run --batch --fuzz=0 -p1` before
application; then either the diagnostic
(`91f771f7c9519827d6eda1c6b5629d0d98e73a758d8397f7c30e0168ec60eb86`) or the
candidate (`916bf4443e50863678aaddb3cbe865feec3c3fdbbfaf106c3e933d252cd85037`)
passed both dry-run methods and applied cleanly; `git diff --check` on the
resulting source was clean for both. The lightweight suite ran green again:
**15/15 tests OK**. The diagnostic and candidate were never applied to the
same tree. No DLL builds, installs, Steam changes, or game launches occurred.

**BUILT:** no. **DEPLOYED:** no. **GAME LAUNCHED:** no. The next action
remains the owner-authorized two-DLL diagnostic build and controlled
native-Wayland capture per `docs/NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md`.

## Missing diagnostic logs root-caused; runbook corrected — 2026-12-09

The two diagnostic DLLs were built from `.local/build/dxvk-diag-src` at
pinned DXVK `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6` (source confirmed to
contain the `SODDIAG` records) and staged into the installed
`GE-Proton11-17-SoD-NativeDiag` derivative; staged hashes match the build
receipts. A game run at 02:25 local did use that derivative and the
`DXVK_LOG_PATH` launch option (confirmed in Steam `gameprocess_log.txt`),
yet `.local/capture-logs` remained empty.

Root cause, verified against the installed `proton` script and DXVK source:
the GE-Proton script contains `self.env.setdefault("DXVK_LOG_LEVEL", "none")`
("for performance, logging is disabled by default"; the `info` default applies
only when `PROTON_LOG` is set), and DXVK's `Logger::emitMsg` opens its log
file only on the first message that passes the level filter. With the Proton
default, every `Logger::info` SODDIAG record is dropped and no
`d3d11.log`/`dxgi.log` is ever created, regardless of `DXVK_LOG_PATH`.

Smallest corrective action (no rebuild, no reinstall, no tool change): the
owner adds `DXVK_LOG_LEVEL=info` to the existing Shape of Dreams launch
options; because Proton uses `setdefault`, the explicit value wins. The
existing staged diagnostic DLLs are sufficient for the repeat capture.

Corrected in this worktree (offline only): `docs/NATIVE_WAYLAND_PRESENT_
DIAGNOSTIC.md` step 4 now includes `DXVK_LOG_LEVEL=info` in the launch-option
line with an explanatory note, and a new structural test
`test_launch_options_enable_dxvk_file_logging` pins it. Full lightweight
suite: **16/16 tests OK**. The uncommitted diagnostic-patch working-tree
change was preserved untouched. **GAME LAUNCHED:** no new run. **BUILT/
DEPLOYED:** no changes; the previously staged DLLs remain in place.

Preliminary owner runtime observation (not proof): a subsequent informal
run with repeated window moves and focus changes did not reproduce the
approximately 340 W runaway; highest observed draw was about 290 W even with
Qwen4 generating concurrently. Treat as anecdotal until the controlled
capture above completes.

## RUN2 native-Wayland capture analysis — 2026-12-09 (Qwen)

Reason authorized the controlled native-Wayland diagnostic capture using the
staged `GE-Proton11-17-SoD-NativeDiag` derivative with `DXVK_LOG_LEVEL=info`.
Capture blocks on 2026-12-09: 04:01:06 failed (Hyprland `hl.dispatch(workspace 3)`
syntax error; no switch occurred), 04:07:49 executed (informal), and RUN2
(04:28:50.5–04:29:18.6) completed while the game was running. The game was
automatically terminated around 04:33 by an owner-authorized timer, so RUN3
(04:34:41–04:35:09) is invalid: its anchor counters are frozen at the final
file line counts (1,849,717 / 2,259) and GPU power was 44–58 W (desktop idle).
This session performed offline analysis only of the existing artifacts in
`.local/capture-logs/` (`Shape of Dreams_d3d11.log` ~100 MB / 1,849,717 lines,
`Shape of Dreams_dxgi.log` 2,259 lines, `capture-timeline.txt`, GPU CSVs).
No tests were run, no game launched, no builds/installs, no Steam or system
changes in this session.

Verified findings from the logs:

- Timeline anchoring: SODDIAG records carry measured `elapsed_ns`; the record
  stream's cumulative elapsed time matched RUN2's wall-clock anchors within
  ~0.05 s (spacings +8.05/+12.02/+8.03 s). Game process first present
  ≈ 03:44:54; log end ≈ 04:33:30 (the kill). Session totals: 486,424 outer
  DXGI presents over 2,916.2 s; 486,262 inner D3D11 presents (parser totals
  agree).
- RUN2 never measured a focused phase: every record across all four RUN2
  anchors shows `windowed=1 foreground=0 wsi_occluded=1 minimized=1`, and no
  `foreground=1` record exists after game-time 1396.4 s (~04:08:11) through
  log end. The game stayed hidden/minimized through the whole 8 s / 12 s / 8 s
  protocol, so the refocus case was not answered by RUN2 (a minimized window
  is not restored by workspace dispatch).
- Hidden-state signature is successful, unthrottled presents: throughout RUN2
  inner presents all succeeded (`ok=calls`, `last_hr=0`) at 269–325/s — above
  the 171 limiter in every phase (269–290/s "focused", 312–325/s away,
  305–325/s back/end). 385,582 presents (79.3%) occurred while hidden (avg
  191.2/s); visible steady state held ~171/s (583 records at 170–171/s).
  Inner `VK_NOT_READY` mappings occurred in only 1,425 of 486,262 presents
  (0.29%): the verified XWayland backpressure trigger essentially never fires
  on native Wayland.
- The mechanism changed mid-session at swapchain recreation: until game-time
  727.4 s, hidden presents returned `DXGI_STATUS_OCCLUDED` (0x087A0001,
  decoded from `last_hr=142213121`) at ~17.8–18.6/s — the minimized
  early-return path that requires a legacy swap effect. Three swapchain
  creations at t≈726.8/742.8/742.8 s bracketed a brief foreground window
  (t≈727.9–742.8 s); from t≈746.6 s onward, hidden presents returned `S_OK`
  at 200–370/s for the remaining ~25 minutes, including all of RUN2 until the
  kill. Per-instance counters plus a single active record stream (1:1 with
  wall clock) imply the post-recreation swapchain no longer takes the
  early-return path; the differing swap effect is inferred from source, not
  logged.
- The anchor "anomaly" (~1600 lines/s growth) is noise, not frames: anchors
  counted raw log lines, which are 99.8% presenter noise — 731,182 ×
  "Absolute timing enabled (171.0 FPS)" + 731,175 × "Unable to determine
  display refresh rate" + 384,510 × "Report queue overflow" = 1,846,867 of
  1,849,717 lines. Source-verified cause: `updatePresentTimingFeedback`
  re-queries every frame because the timing counters change per call; on a
  hidden surface the swapchain timing query returns zero refresh (warn per
  present), stale timing info still lets `updateTimingMode` log "enabled"
  (info per present), and the presentation-report queue overflows on ~53% of
  frames. The trustworthy signal is the ~1/s SODDIAG stream.
- The ~270→320/s ramp ~2 s into RUN2 has no structural cause in the logs (no
  swapchain creation or limiter change at that point); treat as game-side load
  variance, not significant.

Implication for the source-only candidate: it arms its latch only on
`!minimized && !Windowed && wsiOccluded`. RUN2's hidden state had
`minimized=1` (and later `Windowed=1`), so `fullscreenOccluded` was never true
in any record; the candidate would never have armed and could not throttle
this flow. No observed state in the session (`0001/0100/1001/1011/1100/1101`)
satisfies its arm condition. Deploying it to "test the hypothesis" would burn
an authorized capture on a patch this evidence says cannot fire.

Uncertainties: who set `WS_MINIMIZE` (owner, Unity, or Wine-Wayland
representing surface invisibility as minimized) is not logged — would require
Wine `waylanddrv`/`keyboard` trace channels. Who flipped the swapchain to
windowed while hidden is also not logged (the DXGI occlusion override is
blocked by `minimized=1`, so it was not the override). Why hidden presents
settle at 200–370/s rather than fully uncapped is not logged. No GPU power was
sampled during RUN2 (the CSV covers only 3 samples at 04:07 and the post-kill
RUN3 window), so power is not directly tied to the 200–370/s presents.

This checkpoint also preserves the previously uncommitted working-tree edit to
`patches/dxvk-v3.2-24-dxgi-present-return-diagnostic.patch` (+2/−1: hunk-header
line count plus an added closing brace). The dry-run verification status of
this exact edited blob is not recorded in this session; it must be re-verified
before any build use. `.local/` (build source and capture artifacts) and
`tests/__pycache__/` remain untracked on disk; the ~100 MB logs were not
committed.

**BUILT:** no new builds. **DEPLOYED:** no. **GAME LAUNCHED:** no (analysis
only; RUN2/RUN3 were owner-executed before this session). **NATIVE-WAYLAND
RUNTIME VERIFIED (fix):** no. **PRODUCT INCOMPLETE** — unchanged: the product
goal remains eliminating the native-Wayland background GPU runaway.

One potential next action: Reason decides the fix direction — e.g., an offline
source revision re-targeting the candidate latch to the observed hidden state
(`!foreground && (minimized || wsi_occluded)`), or a Wine-trace capture to
learn who minimizes the window. If/when a verification capture is authorized,
the procedure must (1) confirm the game is actually foreground/unminimized
before starting, (2) sample GPU power during the run, and (3) anchor on SODDIAG
record counts rather than raw line counts.

— Qwen

## DXGI minimized early-return correction implemented and built offline — 2026-12-09 (Qwen)

Reason authorized implementation and offline verification of the proposed
one-line correction for the native-Wayland background GPU runaway.

- New patch artifact `patches/dxvk-v3.2-24-dxgi-minimized-early-return.patch`
  (SHA-256 `29b742a14bdd18bd3ac9e9d6a26e6bd49a596ace1d164943fa352a07760d3e27`):
  in `DxgiSwapChain::PresentBase`, the minimized gate loses its swap-effect
  condition (`if (wsi::isMinimized(m_window)) return DXGI_STATUS_OCCLUDED;`),
  restoring the hidden-state bypass for the recreated flip-model swapchain.
  Stacks on the unchanged verified XWayland base patch
  (`0abb3a5e...fe3b7e`, hash re-confirmed). The abandoned latch candidate
  was not touched.
- Isolated build workspace `.local/build/dxvk-fix-src` (copy of the diag
  source tree, reverted to pristine `ac01fcec`, base+fix applied with GNU
  `patch --forward --batch -p1` after both dry-runs passed; `git apply`
  remains unusable in these trees due to the pre-existing broken submodule
  symlink). Original diag tree and all prior artifacts untouched.
- **BUILT:** yes. Matching pair from one tree:
  `out/dxvk-shapeofdreams-native-wayland-fix/x64/d3d11.dll` SHA-256
  `35023cacc7209928870d367f476a394b0e2152c8b183bf9895cc4d42f8f6d388`,
  `dxgi.dll` SHA-256
  `d33235cc0984626b9c9b4b90c122ebd1d92cfbb4e283d5ba97b4c81275eca2e1`
  (receipts: `.local/build/receipts/dxvk-fix-SHA256SUMS`). Both PE32+
  x86-64; export surfaces verified identical to the diag-built reference
  pair. Toolchain: system mingw-w64 gcc 16.2.1, meson 1.12.1, release,
  stripped.
- Tests: new structural test
  `tests/test_dxgi_minimized_early_return_patch.py` (3 tests) pins the
  effect-agnostic gate, the single-hunk minimalism, and the absence of the
  abandoned candidate's machinery. Full lightweight suite: **19/19 OK**
  (`python3 -m unittest discover -s tests`).
- Compatibility risk documented in
  `docs/DXVK_MINIMIZED_EARLY_RETURN_FIX.md`: the fix deviates from documented
  Windows DXGI behavior by reporting `DXGI_STATUS_OCCLUDED` for minimized
  flip-model swapchains; frame-latency semaphore starvation while minimized
  and clean restore behavior were source-checked (see the doc). The existing
  diagnostic patch cannot stack on this fix (overlapping hunk); an
  instrumented capture needs a regenerated combined patch first.
- **DEPLOYED:** no. **GAME LAUNCHED:** no. **NATIVE-WAYLAND RUNTIME
  VERIFIED:** no. **PRODUCT INCOMPLETE** — unchanged.

One potential next action: Reason authorizes staging this pair into a new
temporary derivative and the controlled 8/12/8 s capture with GPU power
sampling per `docs/DXVK_MINIMIZED_EARLY_RETURN_FIX.md` (behavior/power-only
observation, since these DLLs carry no SODDIAG records).

— Qwen
