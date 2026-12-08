# Native Wayland Diagnostic Correction Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the native Wine-Wayland capture decisive and correct the source-only outer-occlusion candidate's fullscreen-transition lifetime without touching live software.

**Architecture:** Extend the existing bounded D3D11 and outer-DXGI records with exact interval duration and independent window-state dimensions. Keep one D3D11 50 ms pre-flush gate; arm its outer-occlusion latch only after a fullscreen occlusion and retain it across DXGI's forced windowed transition until the window returns to foreground. Package the future diagnostic as a separate two-DLL compatibility tool.

**Tech Stack:** Python `unittest`, unified DXVK source patches, Markdown runbook, Git.

**Spec:** `docs/NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md`

## Global Constraints

- Target DXVK commit `ac01fcec0d7d0ecd526694bcf6bbe1dd51f4e7b6`.
- Preserve the verified XWayland `VK_NOT_READY` patch and installed `GE-Proton11-17-SoD-Fix`.
- Do not compile, install, launch, or modify live Steam/Proton/Hyprland/game state.
- Keep diagnostic logging transition-bounded and at most once per second otherwise.

## Review Focus

- A fullscreen occlusion immediately followed by `SetFullscreenState(FALSE)` must keep the candidate latch armed.
- Foreground return must clear the latch before the next D3D11 flush.
- A windowed/borderless swapchain that never exhibited fullscreen occlusion must not be throttled by this candidate.
- Present-test calls must not mutate candidate state.
- Diagnostic packaging must replace both x64 DLLs from one source and patch set, and rollback must remove only the temporary derivative.

---

### Task 1: Diagnostic records and parser

**Files:**
- Modify: `tests/test_native_wayland_present_diagnostic_patch.py`
- Modify: `tests/test_summarize_present_diagnostic.py`
- Modify: `patches/dxvk-v3.2-24-dxgi-present-return-diagnostic.patch`
- Modify: `tools/summarize_present_diagnostic.py`

**Interfaces:**
- Produces: bounded `SODDIAG` records containing `elapsed_ns` plus independent windowed, foreground, WSI-occluded, minimized, inner-result, and outer-result measurements.

- [x] Add failing structural and parser tests for the five required runtime states and interval-derived rates.
- [x] Run the focused tests and confirm they fail because the new fields are absent.
- [x] Extend the diagnostic patch and parser minimally.
- [x] Run focused tests and the full lightweight suite.
- [ ] Accept and merge separate `d3d11.log` and `dxgi.log` inputs; update the runbook and rerun verification.

### Task 2: Outer-occlusion state lifetime

**Files:**
- Modify: `tests/test_outer_occlusion_backpressure_candidate_patch.py`
- Modify: `patches/dxvk-v3.2-24-d3d11-outer-occlusion-backpressure-candidate.patch`

**Interfaces:**
- Produces: `SetWindowOcclusionState(BOOL Foreground, BOOL FullscreenOccluded)` with a latch armed only by fullscreen occlusion and cleared by foreground return.

- [x] Add failing structural/state-transition tests, including forced leave-fullscreen and borderless-start cases.
- [x] Confirm the current unconditional setter fails those tests.
- [x] Revise the candidate while retaining the single pre-flush wait and unchanged `VK_NOT_READY` logic.
- [x] Run focused tests.

### Task 3: Two-DLL procedure and exact-source checks

**Files:**
- Create: `tests/test_native_wayland_diagnostic_procedure.py`
- Modify: `docs/NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md`
- Modify: `PROJECT_STATUS.md`
- Modify: `handoffs/FORGE_TO_QWEN.md`

**Interfaces:**
- Produces: a future build/stage/verification/rollback procedure for matching x64 `d3d11.dll` and `dxgi.dll` in a separately named diagnostic derivative.

- [x] Add a failing procedure test requiring both DLLs, PE verification, hashes, unique identity, and rollback.
- [x] Correct the runbook and decision table.
- [x] Apply the XWayland patch then diagnostic patch to the pinned source; separately apply the candidate atop XWayland.
- [x] Verify instrumentation, state-policy, parser, packaging, and unchanged XWayland structural checks.
- [x] Update status/handoff with structural versus build/runtime truth.
- [ ] Review intended files, run `git diff --check`, commit, push both remotes, and independently compare full SHAs.
