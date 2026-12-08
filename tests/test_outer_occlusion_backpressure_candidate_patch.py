from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches" / "dxvk-v3.2-24-d3d11-outer-occlusion-backpressure-candidate.patch"


class OuterOcclusionBackpressureCandidatePatchTests(unittest.TestCase):
    def test_forwards_outer_occlusion_state_to_the_existing_pre_flush_gate(self):
        """The focus-only state must arrive before D3D11 submits rendering work."""
        source = PATCH.read_text(encoding="utf-8")

        self.assertIn("IDXGIVkSwapChain4 : public IDXGIVkSwapChain3", source)
        self.assertIn("SetWindowOcclusionState", source)
        self.assertIn("Com<IDXGIVkSwapChain4>", source)
        self.assertIn(
            "m_presenter4->SetWindowOcclusionState(foreground, fullscreenOccluded);",
            source,
        )
        self.assertIn("if (m_presenter4 && !(PresentFlags & DXGI_PRESENT_TEST))", source)
        self.assertIn("ComObject<IDXGIVkSwapChain4>", source)
        self.assertIn("std::atomic<bool>         m_windowOccluded = false", source)

        # The existing 50 ms mechanism remains the sole sleep and is reached
        # before EndFrame/ExecuteFlush when either occlusion source is set.
        self.assertEqual(1, source.count("std::this_thread::sleep_for"))
        self.assertIn("m_windowOccluded.load(std::memory_order_relaxed)", source)
        self.assertIn("m_occluded.load(std::memory_order_relaxed)", source)

        throttle = source.index("m_windowOccluded.load(std::memory_order_relaxed)")
        wait = source.index("std::this_thread::sleep_for")
        self.assertLess(throttle, wait)

    def test_latch_survives_forced_windowed_transition_until_refocus(self):
        """SetFullscreenState(FALSE) must not clear a hidden-window latch."""
        source = PATCH.read_text(encoding="utf-8")

        self.assertIn("SetFullscreenState(FALSE, nullptr)", source)
        self.assertIn("!m_descFs.Windowed", source)
        self.assertIn("D3D11SwapChain::SetWindowOcclusionState", source)
        setter = source[source.index("D3D11SwapChain::SetWindowOcclusionState") :]
        self.assertIn("if (Foreground)", setter)
        self.assertIn("m_windowOccluded.store(false", setter)
        self.assertIn("else if (FullscreenOccluded)", setter)
        self.assertIn("m_windowOccluded.store(true", setter)
        self.assertNotIn("m_windowOccluded.store(!!", setter)

        # The policy is armed only by a real fullscreen occlusion. A later
        # m_descFs.Windowed=TRUE update sends neither condition and therefore
        # preserves the latch; foreground return clears it.
        def update(latched: bool, foreground: bool, fullscreen_occluded: bool) -> bool:
            if foreground:
                return False
            if fullscreen_occluded:
                return True
            return latched

        latched = update(False, foreground=False, fullscreen_occluded=True)
        self.assertTrue(latched)
        latched = update(latched, foreground=False, fullscreen_occluded=False)
        self.assertTrue(latched)
        latched = update(latched, foreground=True, fullscreen_occluded=False)
        self.assertFalse(latched)

    def test_windowed_or_borderless_start_does_not_arm_global_background_throttle(self):
        source = PATCH.read_text(encoding="utf-8")

        self.assertIn(
            "const bool fullscreenOccluded = !minimized && !m_descFs.Windowed",
            source,
        )
        self.assertNotIn("m_windowOccluded.store(!Foreground", source)

        def update(latched: bool, foreground: bool, fullscreen_occluded: bool) -> bool:
            if foreground:
                return False
            if fullscreen_occluded:
                return True
            return latched

        self.assertFalse(update(False, foreground=False, fullscreen_occluded=False))


if __name__ == "__main__":
    unittest.main()
