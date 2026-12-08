from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches" / "dxvk-v3.2-24-d3d11-outer-occlusion-backpressure-candidate.patch"


class OuterOcclusionBackpressureCandidatePatchTests(unittest.TestCase):
    def test_forwards_outer_occlusion_to_the_existing_pre_flush_gate(self):
        """The focus-only state must arrive before D3D11 submits rendering work."""
        source = PATCH.read_text(encoding="utf-8")

        self.assertIn("IDXGIVkSwapChain4 : public IDXGIVkSwapChain3", source)
        self.assertIn("SetWindowOccluded", source)
        self.assertIn("Com<IDXGIVkSwapChain4>", source)
        self.assertIn(
            "m_presenter4->SetWindowOccluded(occluded && !(PresentFlags & DXGI_PRESENT_TEST));",
            source,
        )
        self.assertIn("ComObject<IDXGIVkSwapChain4>", source)
        self.assertIn("std::atomic<bool>         m_windowOccluded = false", source)

        # The existing 50 ms mechanism remains the sole sleep and is reached
        # before EndFrame/ExecuteFlush when either occlusion source is set.
        self.assertEqual(1, source.count("std::this_thread::sleep_for"))
        self.assertIn("m_windowOccluded.load(std::memory_order_relaxed)", source)
        self.assertIn("m_occluded.load(std::memory_order_relaxed)", source)

        throttle = source.index("m_windowOccluded.load(std::memory_order_relaxed)")
        flush_boundary = source.index("// Flush pending rendering commands before")
        self.assertLess(throttle, flush_boundary)


if __name__ == "__main__":
    unittest.main()
