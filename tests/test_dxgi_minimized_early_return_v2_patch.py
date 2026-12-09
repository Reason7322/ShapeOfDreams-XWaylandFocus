from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches" / "dxvk-v3.2-24-dxgi-minimized-early-return-v2.patch"


class DxgiMinimizedEarlyReturnV2PatchTests(unittest.TestCase):
    def test_gate_is_effect_agnostic_and_releases_frame_latency_semaphore(self):
        """The hidden gate must fire for every swap effect and must not
        starve applications that wait on the frame-latency waitable object:
        the skipped present is the only other release path for that
        semaphore, so the gate releases it itself (v1 froze the game on
        workspace switch exactly because it did not)."""
        source = PATCH.read_text(encoding="utf-8")

        self.assertIn(
            "-    if ((m_desc.SwapEffect == DXGI_SWAP_EFFECT_DISCARD"
            " || m_desc.SwapEffect == DXGI_SWAP_EFFECT_SEQUENTIAL)"
            " && wsi::isMinimized(m_window))",
            source,
        )
        self.assertIn("+    if (wsi::isMinimized(m_window)) {", source)

        # The semaphore release must be conditional on the swapchain
        # actually having a waitable object, must release exactly one
        # count, and must close the duplicated handle it receives.
        self.assertIn(
            "if (m_desc.Flags & DXGI_SWAP_CHAIN_FLAG_FRAME_LATENCY_WAITABLE_OBJECT)",
            source,
        )
        self.assertIn("ReleaseSemaphore(latencyEvent, 1, nullptr);", source)
        self.assertIn("CloseHandle(latencyEvent);", source)

        # Model the contract: a minimized flip-model swapchain with a
        # waitable object now receives one release per skipped present,
        # so a waiting application cannot deadlock, while the hidden
        # loop stays paced instead of spinning.
        class Semaphore:
            def __init__(self, count):
                self.count = count

            def release(self):
                self.count += 1

        sem = Semaphore(1)
        for _ in range(5):
            # application waits before presenting
            self.assertGreaterEqual(sem.count, 1)
            sem.count -= 1
            # DXVK v2 gate: skipped present releases one count
            sem.release()
        self.assertEqual(1, sem.count)

    def test_gate_paces_hidden_present_loop(self):
        """The gate must pace the hidden loop like the verified XWayland
        backpressure patch (50 ms) instead of returning instantly; an
        unpaced early return lets the hidden render loop run at the full
        frame-rate limit and keeps GPU power high."""
        source = PATCH.read_text(encoding="utf-8")

        self.assertIn(
            "std::this_thread::sleep_for(std::chrono::milliseconds(50));",
            source,
        )
        self.assertIn("#include <chrono>", source)
        self.assertIn("#include <thread>", source)

    def test_patch_is_single_file_minimal_and_without_abandoned_candidate_machinery(self):
        """One file, two hunks (includes + gate), and none of the
        abandoned outer-occlusion candidate's stateful machinery."""
        source = PATCH.read_text(encoding="utf-8")

        self.assertEqual(1, source.count("diff --git"))
        self.assertIn(
            "diff --git a/src/dxgi/dxgi_swapchain.cpp b/src/dxgi/dxgi_swapchain.cpp",
            source,
        )
        self.assertEqual(2, source.count("@@ -"))

        for forbidden in (
            "SetWindowOcclusionState",
            "m_windowOccluded",
            "IDXGIVkSwapChain4",
            "GetForegroundWindow",
            "SODDIAG",
        ):
            self.assertNotIn(forbidden, source)

    def test_release_precedes_sleep_and_gate_stays_stateless(self):
        """Release before sleeping so waiters wake promptly; the gate must
        carry no per-swapchain state and re-evaluate minimization per call."""
        source = PATCH.read_text(encoding="utf-8")

        release_pos = source.find("ReleaseSemaphore(latencyEvent, 1, nullptr);")
        sleep_pos = source.find("sleep_for(std::chrono::milliseconds(50))")
        self.assertGreater(release_pos, -1)
        self.assertGreater(sleep_pos, -1)
        self.assertLess(release_pos, sleep_pos)

        added_lines = [
            line for line in source.splitlines() if line.startswith("+")
        ]
        # No stateful machinery may enter the gate: no atomics, counters,
        # latches, or focus-derived state.
        for line in added_lines:
            for forbidden in ("std::atomic", "fetch_add", "compare_exchange",
                              "exchange", "GetForegroundWindow", "latch",
                              "m_windowOccluded"):
                self.assertNotIn(forbidden, line)


if __name__ == "__main__":
    unittest.main()
