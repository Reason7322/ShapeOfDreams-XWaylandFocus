# Qwen -> Forge Handoff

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
