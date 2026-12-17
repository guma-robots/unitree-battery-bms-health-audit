"""Command-line interface for unitree-battery-bms-health-audit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from .auditor import BmsAuditReport, audit_bms_payload, load_bms_file


DEMO_PAYLOADS = {
    "go2": {
        "robot_model": "go2",
        "cell_voltages_mv": [3912, 3915, 3910, 3914, 3911, 3916, 3913, 3912],
        "soc_pct": 64.0,
        "soh_pct": 95.5,
        "cycle_count": 48,
        "temperatures_c": [27.4, 28.1],
        "fault_flags": [],
    },
    "g1": {
        "robot_model": "g1",
        "cell_voltages_mv": [3840] * 12 + [3882],
        "soc_pct": 55.0,
        "soh_pct": 89.0,
        "cycle_count": 195,
        "temperatures_c": [29.0, 31.2],
        "fault_flags": [],
    },
    "r1": {
        "robot_model": "r1",
        "cell_voltages_mv": [3742, 3745, 3743, 3744, 3741, 3746, 3743, 3742, 3744, 3745, 3743, 3742, 3744],
        "soc_pct": 26.5,
        "soh_pct": 97.2,
        "cycle_count": 12,
        "temperatures_c": [24.0, 24.8],
        "fault_flags": [],
    },
    "b2": {
        "robot_model": "b2",
        "cell_voltages_mv": [3920] * 14,
        "soc_pct": 68.0,
        "soh_pct": 94.0,
        "cycle_count": 72,
        "temperatures_c": [26.1, 27.5],
        "fault_flags": [],
    },
}


def format_text_report(report: BmsAuditReport) -> str:
    lines = [
        f"Unitree BMS Health Audit [{report.status} | Grade {report.grade}]",
        f"  Pack        : {report.pack_label} ({report.cell_count}S)",
        f"  Cells       : min={report.cell_min_mv} mV, max={report.cell_max_mv} mV, delta={report.cell_delta_mv} mV",
        f"  SOC / SOH   : {report.soc_pct:.1f}% / {f'{report.soh_pct:.1f}%' if report.soh_pct is not None else 'N/A'}",
        f"  Cycles      : {report.cycle_count if report.cycle_count is not None else 'N/A'}",
        f"  Temp Range  : {report.temp_min_c:.1f} C .. {report.temp_max_c:.1f} C",
        f"  UN38.3 Air  : {'READY (<=30% SOC)' if report.air_freight_ready else 'NOT_READY'}",
    ]
    for w in report.warnings:
        lines.append(f"  [WARN] {w}")
    for r in report.reject_reasons:
        lines.append(f"  [REJECT] {r}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="unitree-bms-audit",
        description="Read-only offline BMS cell-imbalance, SOH, cycle & UN38.3 air-freight auditor for Unitree packs.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_audit = sub.add_parser("audit", help="Audit a JSON or CSV BMS telemetry file.")
    p_audit.add_argument("--input", required=True, type=Path, help="Path to JSON or CSV BMS snapshot.")
    p_audit.add_argument("--robot", default=None, help="Override robot model (go2, g1, r1, b2).")
    p_audit.add_argument("--check-air-freight", action="store_true", help="Enforce UN38.3 <= 30% SOC check.")
    p_audit.add_argument("--strict", action="store_true", help="Exit 1 on WARN as well as REJECT.")
    p_audit.add_argument("--format", choices=("text", "json"), default="text", help="Output format.")
    p_audit.add_argument("--out", type=Path, default=None, help="Optional output file path.")

    p_demo = sub.add_parser("demo", help="Run audit on built-in synthetic fixture.")
    p_demo.add_argument("--robot", choices=tuple(DEMO_PAYLOADS), default="go2", help="Built-in demo profile.")
    p_demo.add_argument("--check-air-freight", action="store_true", help="Enforce UN38.3 <= 30% SOC check.")
    p_demo.add_argument("--strict", action="store_true", help="Exit 1 on WARN as well as REJECT.")
    p_demo.add_argument("--format", choices=("text", "json"), default="text", help="Output format.")

    args = parser.parse_args(argv)

    try:
        if args.cmd == "audit":
            payload = load_bms_file(args.input)
            report = audit_bms_payload(
                payload,
                robot_override=args.robot,
                check_air_freight=args.check_air_freight,
            )
        else:
            report = audit_bms_payload(
                DEMO_PAYLOADS[args.robot],
                robot_override=args.robot,
                check_air_freight=args.check_air_freight,
            )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    rendered = (
        json.dumps(report.to_dict(), indent=2, ensure_ascii=False)
        if args.format == "json"
        else format_text_report(report)
    )
    print(rendered)
    if getattr(args, "out", None):
        args.out.write_text(rendered + "\n", encoding="utf-8")

    if report.status == "REJECT":
        return 1
    if args.strict and report.status != "PASS":
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
