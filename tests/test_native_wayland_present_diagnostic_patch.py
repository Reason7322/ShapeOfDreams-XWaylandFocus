from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches" / "dxvk-v3.2-24-dxgi-present-return-diagnostic.patch"


class NativeWaylandPresentDiagnosticPatchTests(unittest.TestCase):
    def test_records_outer_result_and_independent_window_state(self):
        """The native-Wayland question is the result returned after DXGI maps WSI focus."""
        source = PATCH.read_text(encoding="utf-8")

        self.assertIn("SODDIAG dxgi-present-return", source)
        self.assertIn("RecordDiagnosticPresentReturn", source)
        self.assertIn("wsi_occluded=", source)
        self.assertIn("windowed=", source)
        self.assertIn("foreground=", source)
        self.assertIn("minimized=", source)
        self.assertIn("elapsed_ns=", source)
        self.assertIn("frame_rate_option=", source)

        self.assertIn("const bool minimized = wsi::isMinimized(m_window);", source)
        self.assertIn("const bool windowed = !!m_descFs.Windowed;", source)
        self.assertIn("const bool foreground = ::GetForegroundWindow() == m_window;", source)
        self.assertIn("const bool wsiOccluded = wsi::isOccluded(m_window);", source)
        self.assertIn("const bool occluded = !minimized && !windowed && wsiOccluded;", source)
        self.assertIn(
            "RecordDiagnosticPresentReturn(result, windowed, foreground, wsiOccluded, minimized)",
            source,
        )
        self.assertIn("DXGI_STATUS_OCCLUDED", source)

        # The normal-path return is routed through the outer DXGI recorder.
        self.assertIn("return recordAndReturn(hr);", source)

    def test_extends_the_inner_d3d11_record_with_actual_elapsed_time(self):
        source = PATCH.read_text(encoding="utf-8")

        self.assertIn("m_diagIntervalStartNs", source)
        self.assertIn('d3d11-present elapsed_ns=', source)
        self.assertIn("SODDIAG d3d11-present", source)

    def test_logging_remains_bounded_by_state_transition_or_one_second(self):
        source = PATCH.read_text(encoding="utf-8")

        self.assertIn("m_diagPresentReturnLastState", source)
        self.assertIn("now + 1000000000ll", source)
        self.assertEqual(1, source.count('"SODDIAG dxgi-present-return'))


if __name__ == "__main__":
    unittest.main()
