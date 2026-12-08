from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches" / "dxvk-v3.2-24-dxgi-present-return-diagnostic.patch"


class NativeWaylandPresentDiagnosticPatchTests(unittest.TestCase):
    def test_records_the_outer_dxgi_result_and_wsi_state(self):
        """The native-Wayland question is the result returned after DXGI maps WSI focus."""
        source = PATCH.read_text(encoding="utf-8")

        self.assertIn("SODDIAG dxgi-present-return", source)
        self.assertIn("RecordDiagnosticPresentReturn", source)
        self.assertIn("wsi_occluded=", source)
        self.assertIn("minimized=", source)
        self.assertIn("frame_rate_option=", source)

        self.assertIn("const bool minimized = wsi::isMinimized(m_window);", source)
        self.assertIn("const bool occluded = !minimized && !m_descFs.Windowed", source)
        self.assertIn("RecordDiagnosticPresentReturn(result, occluded, minimized)", source)
        self.assertIn("DXGI_STATUS_OCCLUDED", source)

        # The normal-path return is routed through the outer DXGI recorder.
        self.assertIn("return recordAndReturn(hr);", source)


if __name__ == "__main__":
    unittest.main()
