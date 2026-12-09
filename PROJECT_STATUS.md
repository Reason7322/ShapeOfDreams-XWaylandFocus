# ShapeOfDreams-XWaylandFocus - Project Status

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

Correct the native Wine-Wayland diagnostic so one controlled capture can
distinguish Wine foreground handling, outer DXGI occlusion, inner D3D11
presentation, fullscreen-to-windowed transitions, and failed frame pacing.
Review the source-only outer-occlusion candidate's state lifetime without
changing the verified XWayland implementation or any installed tool.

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
