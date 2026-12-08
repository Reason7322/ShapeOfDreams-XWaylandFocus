from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "summarize_present_diagnostic.py"


class SummarizePresentDiagnosticTests(unittest.TestCase):
    def test_merges_separate_d3d11_and_dxgi_log_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            d3d11_log = Path(directory) / "d3d11.log"
            dxgi_log = Path(directory) / "dxgi.log"
            d3d11_log.write_text(
                "info: SODDIAG d3d11-present elapsed_ns=1000000000 calls=171 "
                "pre_acquire_flushes=171 ok=171 occluded=0 other=0 "
                "last_hr=0 target_fps=171\n",
                encoding="utf-8",
            )
            dxgi_log.write_text(
                "info: SODDIAG dxgi-present-return elapsed_ns=1000000000 calls=171 "
                "ok=0 occluded=171 other=0 windowed=0 foreground=0 "
                "wsi_occluded=171 minimized=0 last_windowed=0 last_foreground=0 "
                "last_wsi_occluded=1 last_minimized=0 last_hr=142213121 "
                "frame_rate_option=171\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(d3d11_log), str(dxgi_log)],
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("records=1 calls=171", result.stdout)
        self.assertIn("dxgi-return-records=1 calls=171", result.stdout)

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

    def test_calculates_inner_rates_from_actual_elapsed_interval(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "shape.log"
            log.write_text(
                "info: SODDIAG d3d11-present elapsed_ns=2000000000 calls=342 "
                "pre_acquire_flushes=340 ok=342 occluded=0 other=0 "
                "last_hr=0 target_fps=171\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(log)],
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("elapsed_s=2.000000 call_rate_hz=171.000", result.stdout)
        self.assertIn("flush_rate_hz=170.000", result.stdout)

    def test_exposes_failed_171_fps_pacing_from_measured_interval(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "shape.log"
            log.write_text(
                "info: SODDIAG d3d11-present elapsed_ns=1000000000 calls=342 "
                "pre_acquire_flushes=342 ok=342 occluded=0 other=0 "
                "last_hr=0 target_fps=171\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(log)],
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("call_rate_hz=342.000", result.stdout)
        self.assertIn("target_fps=171", result.stdout)

    def test_reports_outer_dxgi_occlusion_separately_from_inner_present_success(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "shape.log"
            log.write_text(
                "info: SODDIAG d3d11-present elapsed_ns=1000000000 calls=171 pre_acquire_flushes=171 "
                "ok=171 occluded=0 other=0 last_hr=0 target_fps=171\n"
                "info: SODDIAG dxgi-present-return elapsed_ns=1000000000 calls=171 "
                "ok=0 occluded=171 other=0 windowed=0 foreground=0 "
                "wsi_occluded=171 minimized=0 last_windowed=0 last_foreground=0 "
                "last_wsi_occluded=1 last_minimized=0 last_hr=142213121 frame_rate_option=171\n",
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
            "windowed=0 foreground=0 wsi_occluded=171 minimized=0",
            result.stdout,
        )
        self.assertIn("call_rate_hz=171.000", result.stdout)

    def test_distinguishes_window_modes_focus_occlusion_and_transitions(self) -> None:
        records = [
            # foreground success
            (171, 171, 0, 0, 171, 0, 0, 0, 0, 1, 0, 0),
            # non-foreground fullscreen: inner success, outer occluded
            (171, 0, 171, 0, 0, 0, 171, 0, 0, 0, 1, 0),
            # non-foreground borderless/windowed success
            (171, 171, 0, 0, 171, 0, 171, 0, 1, 0, 1, 0),
            # minimized/unavailable outer state
            (20, 0, 20, 0, 20, 0, 20, 20, 1, 0, 1, 1),
        ]
        lines = []
        for calls, ok, occ, other, windowed, foreground, wsi, minimized, lw, lf, lwo, lm in records:
            lines.append(
                "info: SODDIAG dxgi-present-return elapsed_ns=1000000000 "
                f"calls={calls} ok={ok} occluded={occ} other={other} "
                f"windowed={windowed} foreground={foreground} "
                f"wsi_occluded={wsi} minimized={minimized} "
                f"last_windowed={lw} last_foreground={lf} "
                f"last_wsi_occluded={lwo} last_minimized={lm} "
                "last_hr=0 frame_rate_option=171"
            )

        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "shape.log"
            log.write_text("\n".join(lines) + "\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(log)],
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("last_windowed=0 last_foreground=1", result.stdout)
        self.assertIn("last_windowed=0 last_foreground=0 last_wsi_occluded=1", result.stdout)
        self.assertIn("last_windowed=1 last_foreground=0", result.stdout)
        self.assertIn("last_minimized=1", result.stdout)


if __name__ == "__main__":
    unittest.main()
