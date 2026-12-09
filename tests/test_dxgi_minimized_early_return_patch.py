from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches" / "dxvk-v3.2-24-dxgi-minimized-early-return.patch"


class DxgiMinimizedEarlyReturnPatchTests(unittest.TestCase):
    def test_patch_replaces_effect_conditional_gate_with_minimized_only_gate(self):
        """The hidden-state gate must depend on minimization alone, not on the swap effect."""
        source = PATCH.read_text(encoding="utf-8")

        self.assertIn(
            "-    if ((m_desc.SwapEffect == DXGI_SWAP_EFFECT_DISCARD"
            " || m_desc.SwapEffect == DXGI_SWAP_EFFECT_SEQUENTIAL)"
            " && wsi::isMinimized(m_window))",
            source,
        )
        self.assertIn("+    if (wsi::isMinimized(m_window))", source)
        # The occluded return code itself is unchanged context.
        self.assertIn("       return DXGI_STATUS_OCCLUDED;", source)

        # Model the behavioural change: every swap effect is now gated by
        # minimization alone, so a minimized FLIP-model swapchain also
        # reports occlusion instead of presenting successfully.
        def old_gate(swap_effect, minimized):
            return minimized and swap_effect in ("DISCARD", "SEQUENTIAL")

        def new_gate(swap_effect, minimized):
            return minimized

        for effect in ("DISCARD", "SEQUENTIAL", "FLIP_DISCARD", "FLIP_SEQUENTIAL"):
            self.assertFalse(old_gate(effect, True) and effect.startswith("FLIP"))
            self.assertTrue(new_gate(effect, True))
            self.assertFalse(new_gate(effect, False))

    def test_patch_is_a_single_minimal_change_without_candidate_machinery(self):
        """One file, one hunk, and none of the abandoned latch candidate's state."""
        source = PATCH.read_text(encoding="utf-8")

        self.assertEqual(1, source.count("diff --git"))
        self.assertIn(
            "diff --git a/src/dxgi/dxgi_swapchain.cpp b/src/dxgi/dxgi_swapchain.cpp",
            source,
        )
        self.assertEqual(1, source.count("@@ -"))

        # The abandoned outer-occlusion candidate mechanisms must not appear.
        for forbidden in (
            "SetWindowOcclusionState",
            "m_windowOccluded",
            "IDXGIVkSwapChain4",
            "sleep_for",
            "GetForegroundWindow",
        ):
            self.assertNotIn(forbidden, source)

    def test_gate_is_stateless_and_unaffected_by_foreground_or_windowed_state(self):
        """The correction re-evaluates per Present call; no latch, no focus input."""
        source = PATCH.read_text(encoding="utf-8")

        # Only the condition line changes; the surrounding early return and
        # the fullscreen-occlusion branch below it remain untouched context.
        self.assertIn("       return DXGI_STATUS_OCCLUDED;", source)
        self.assertIn(
            "     bool occluded = !m_descFs.Windowed && wsi::isOccluded(m_window)"
            " && !wsi::isMinimized(m_window);",
            source,
        )
        # No foreground-dependent or stateful term may enter the gate.
        gate_line = [
            line for line in source.splitlines()
            if line.startswith("+") and "isMinimized" in line
        ]
        self.assertEqual(1, len(gate_line))
        self.assertEqual("+    if (wsi::isMinimized(m_window))", gate_line[0])


if __name__ == "__main__":
    unittest.main()
