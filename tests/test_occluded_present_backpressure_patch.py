from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches" / "dxvk-v3.2-24-d3d11-occluded-present-backpressure.patch"


class OccludedPresentBackpressurePatchTests(unittest.TestCase):
    def test_waits_before_flush_only_after_an_unavailable_surface(self):
        """Breaks if the fix throttles after submission or affects normal presents."""
        source = PATCH.read_text(encoding="utf-8")

        self.assertIn("m_occluded.load", source)
        self.assertIn("immediateContext->ExecuteFlush", source)
        self.assertIn("if (status == VK_NOT_READY)", source)
        self.assertIn("m_occluded.store(false", source)

        throttle = source.index("m_occluded.load")
        flush = source.index("immediateContext->ExecuteFlush")
        unavailable = source.index("if (status == VK_NOT_READY)")
        success = source.index("m_occluded.store(false")

        self.assertLess(throttle, flush)
        self.assertIn("m_presenter->checkSwapChainStatus() == VK_NOT_READY", source)
        self.assertIn("std::this_thread::sleep_for", source)
        self.assertNotIn("Sleep::sleep", source)
        self.assertLess(unavailable, success)
        self.assertIn("m_occluded.store(true", source[unavailable:success])


if __name__ == "__main__":
    unittest.main()
