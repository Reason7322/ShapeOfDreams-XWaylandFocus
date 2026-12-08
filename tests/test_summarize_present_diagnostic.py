from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "summarize_present_diagnostic.py"


class SummarizePresentDiagnosticTests(unittest.TestCase):
    def test_reports_occluded_pre_acquire_flushes_from_real_log_input(self) -> None:
        """Breaks if the parser stops exposing the missing-pacing signature."""
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "shape.log"
            log.write_text(
                "info: SODDIAG d3d11-present calls=240 pre_acquire_flushes=240 "
                "ok=0 occluded=240 other=0 last_hr=142213121 target_fps=171\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(log)],
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn(
            "records=1 calls=240 flushes=240 ok=0 occluded=240 other=0",
            result.stdout,
        )
        self.assertIn(
            "interval=1 calls=240 flushes=240 ok=0 occluded=240",
            result.stdout,
        )

    def test_reports_outer_dxgi_occlusion_separately_from_inner_present_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "shape.log"
            log.write_text(
                "info: SODDIAG d3d11-present calls=171 pre_acquire_flushes=171 "
                "ok=171 occluded=0 other=0 last_hr=0 target_fps=171\n"
                "info: SODDIAG dxgi-present-return calls=171 ok=0 occluded=171 "
                "other=0 wsi_occluded=171 minimized=0 last_hr=142213121 "
                "frame_rate_option=171\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(log)],
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn(
            "dxgi-return-records=1 calls=171 ok=0 occluded=171 other=0 "
            "wsi_occluded=171 minimized=0",
            result.stdout,
        )


if __name__ == "__main__":
    unittest.main()
