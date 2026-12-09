from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PROCEDURE = ROOT / "docs" / "NATIVE_WAYLAND_PRESENT_DIAGNOSTIC.md"


class NativeWaylandDiagnosticProcedureTests(unittest.TestCase):
    def test_future_tool_stages_both_matching_x64_diagnostic_dlls(self):
        source = PROCEDURE.read_text(encoding="utf-8")

        self.assertIn("GE-Proton11-17-SoD-NativeDiag", source)
        self.assertIn("x64/d3d11.dll", source)
        self.assertIn("x64/dxgi.dll", source)
        self.assertIn("files/lib/wine/dxvk/x86_64-windows/d3d11.dll", source)
        self.assertIn("files/lib/wine/dxvk/x86_64-windows/dxgi.dll", source)
        self.assertIn("sha256sum", source)
        self.assertIn("objdump -p", source)
        self.assertIn("file", source)
        self.assertIn("exports", source.lower())
        self.assertIn("imports", source.lower())
        self.assertIn("version", source.lower())

    def test_launch_options_enable_dxvk_file_logging(self):
        source = PROCEDURE.read_text(encoding="utf-8")

        # GE-Proton defaults DXVK_LOG_LEVEL to "none" via setdefault, which
        # suppresses every SODDIAG record and prevents log-file creation even
        # when DXVK_LOG_PATH is valid. The runbook must require an explicit
        # DXVK_LOG_LEVEL=info alongside DXVK_LOG_PATH.
        self.assertIn("DXVK_LOG_PATH=<approved-log-dir>", source)
        self.assertIn("DXVK_LOG_LEVEL=info", source)
        self.assertIn('self.env.setdefault("DXVK_LOG_LEVEL", "none")', source)

    def test_rollback_restores_selection_and_removes_only_temporary_tool(self):
        source = PROCEDURE.read_text(encoding="utf-8")

        self.assertIn("select `GE-Proton11-17-SoD-Fix`", source)
        self.assertIn("remove only", source)
        self.assertIn("GE-Proton11-17-SoD-NativeDiag", source)
        self.assertIn("both diagnostic DLLs", source)


if __name__ == "__main__":
    unittest.main()
