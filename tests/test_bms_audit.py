"""Unit tests for unitree_bms_audit (zero external dependencies)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unitree_bms_audit.auditor import audit_bms_payload, load_bms_file  # noqa: E402
from unitree_bms_audit.cli import main as cli_main  # noqa: E402


EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "examples"


class TestUnitreeBmsAudit(unittest.TestCase):
    def test_healthy_go2_grade_s(self) -> None:
        payload = load_bms_file(EXAMPLES_DIR / "go2_healthy_bms.json")
        rep = audit_bms_payload(payload)
        self.assertEqual(rep.status, "PASS")
        self.assertEqual(rep.grade, "S")
        self.assertEqual(rep.cell_delta_mv, 6)
        self.assertFalse(rep.air_freight_ready)

    def test_g1_cell_imbalance_warn(self) -> None:
        payload = load_bms_file(EXAMPLES_DIR / "g1_cell_imbalance_warn.json")
        rep = audit_bms_payload(payload)
        self.assertEqual(rep.status, "WARN")
        self.assertEqual(rep.grade, "A")
        self.assertEqual(rep.cell_delta_mv, 43)

    def test_r1_un383_air_freight_pass(self) -> None:
        payload = load_bms_file(EXAMPLES_DIR / "r1_air_freight_ready.json")
        rep = audit_bms_payload(payload, check_air_freight=True)
        self.assertEqual(rep.status, "PASS")
        self.assertTrue(rep.air_freight_ready)

    def test_high_soc_rejected_under_air_freight_flag(self) -> None:
        payload = load_bms_file(EXAMPLES_DIR / "go2_healthy_bms.json")
        rep = audit_bms_payload(payload, check_air_freight=True)
        self.assertEqual(rep.status, "REJECT")
        self.assertTrue(any("UN38.3" in r for r in rep.reject_reasons))

    def test_severe_cell_delta_and_low_soh_rejected(self) -> None:
        rep = audit_bms_payload(
            {
                "robot_model": "g1",
                "cell_voltages_mv": [3700] * 12 + [3820],
                "soc_pct": 25.0,
                "soh_pct": 81.5,
                "cycle_count": 500,
                "temperatures_c": [25.0, 26.0],
                "fault_flags": [],
            }
        )
        self.assertEqual(rep.status, "REJECT")
        self.assertEqual(rep.grade, "REJECT")
        self.assertGreaterEqual(len(rep.reject_reasons), 3)

    def test_active_bms_fault_and_thermal_reject(self) -> None:
        rep = audit_bms_payload(
            {
                "robot_model": "b2",
                "cell_voltages_mv": [3900] * 14,
                "soc_pct": 28.0,
                "soh_pct": 94.0,
                "cycle_count": 40,
                "temperatures_c": [25.0, 58.2],
                "fault_flags": ["OVERTEMP_LOCK"],
            }
        )
        self.assertEqual(rep.status, "REJECT")
        self.assertFalse(rep.air_freight_ready)

    def test_csv_input_supported(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bms.csv"
            p.write_text(
                "robot_model,cell_voltages_mv,soc_pct,soh_pct,cycle_count,temperatures_c,fault_flags\n"
                "r1,3740;3742;3741;3743;3740;3744;3741;3742;3743;3742;3741;3740;3743,28.0,96.0,15,23.5;24.1,\n",
                encoding="utf-8",
            )
            payload = load_bms_file(p)
            rep = audit_bms_payload(payload, check_air_freight=True)
            self.assertEqual(rep.status, "PASS")
            self.assertEqual(rep.cell_count, 13)

    def test_missing_cells_raises_fail_closed(self) -> None:
        with self.assertRaises(ValueError):
            audit_bms_payload({"robot_model": "g1", "soc_pct": 50.0, "temperatures_c": [25.0]})

    def test_cli_strict_warn_returns_nonzero(self) -> None:
        rc = cli_main(["audit", "--input", str(EXAMPLES_DIR / "g1_cell_imbalance_warn.json"), "--strict"])
        self.assertEqual(rc, 1)

    def test_cli_json_output_to_file(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_p = Path(td) / "report.json"
            rc = cli_main(
                [
                    "audit",
                    "--input",
                    str(EXAMPLES_DIR / "r1_air_freight_ready.json"),
                    "--check-air-freight",
                    "--format",
                    "json",
                    "--out",
                    str(out_p),
                ]
            )
            self.assertEqual(rc, 0)
            parsed = json.loads(out_p.read_text(encoding="utf-8"))
            self.assertEqual(parsed["status"], "PASS")
            self.assertTrue(parsed["air_freight_ready"])


if __name__ == "__main__":
    unittest.main()
