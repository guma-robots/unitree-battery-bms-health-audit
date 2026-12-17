"""Deterministic fail-closed BMS health & UN38.3 freight auditor."""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


PACK_SPECS: Dict[str, Dict[str, Any]] = {
    "go2": {
        "name": "Unitree Go2 / Go2 EDU Long-Range Pack",
        "expected_cells": 8,
        "nominal_capacity_mah": 15000,
        "cell_min_mv": 3000,
        "cell_max_mv": 4250,
        "warn_delta_mv": 30,
        "reject_delta_mv": 60,
        "warn_cycles": 250,
        "reject_cycles": 450,
    },
    "g1": {
        "name": "Unitree G1 / G1 EDU Quick-Swap Pack",
        "expected_cells": 13,
        "nominal_capacity_mah": 9000,
        "cell_min_mv": 3000,
        "cell_max_mv": 4250,
        "warn_delta_mv": 30,
        "reject_delta_mv": 60,
        "warn_cycles": 250,
        "reject_cycles": 450,
    },
    "r1": {
        "name": "Unitree R1 / R1-A Pack",
        "expected_cells": 13,
        "nominal_capacity_mah": 9000,
        "cell_min_mv": 3000,
        "cell_max_mv": 4250,
        "warn_delta_mv": 30,
        "reject_delta_mv": 60,
        "warn_cycles": 250,
        "reject_cycles": 450,
    },
    "b2": {
        "name": "Unitree B2 / As2 Industrial Pack",
        "expected_cells": 14,
        "nominal_capacity_mah": 45000,
        "cell_min_mv": 3000,
        "cell_max_mv": 4250,
        "warn_delta_mv": 35,
        "reject_delta_mv": 70,
        "warn_cycles": 300,
        "reject_cycles": 550,
    },
}


@dataclass
class BmsAuditReport:
    """Structured offline BMS health evaluation result."""

    robot_model: str
    pack_label: str
    status: str  # PASS | WARN | REJECT
    grade: str  # S | A | B | REJECT
    cell_count: int
    cell_min_mv: int
    cell_max_mv: int
    cell_delta_mv: int
    soc_pct: float
    soh_pct: Optional[float]
    cycle_count: Optional[int]
    temp_min_c: float
    temp_max_c: float
    fault_flags: List[str]
    air_freight_ready: bool
    warnings: List[str]
    reject_reasons: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _normalize_robot_model(raw: Optional[str]) -> str:
    key = (raw or "g1").strip().lower()
    if key.startswith("go2"):
        return "go2"
    if key.startswith("g1"):
        return "g1"
    if key.startswith("r1"):
        return "r1"
    if key.startswith("b2") or key.startswith("as2"):
        return "b2"
    raise ValueError(f"Unsupported robot model '{raw}'. Expected one of: go2, g1, r1, b2")


def _extract_cell_voltages(payload: Dict[str, Any]) -> List[int]:
    raw_cells = payload.get("cell_voltages_mv")
    if not isinstance(raw_cells, list) or not raw_cells:
        raise ValueError("Missing non-empty 'cell_voltages_mv' array (millivolts).")
    cells: List[int] = []
    for idx, v in enumerate(raw_cells):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError(f"Invalid cell voltage at index {idx}: {v!r}")
        mv = int(round(float(v)))
        if mv <= 0:
            raise ValueError(f"Non-positive cell voltage at index {idx}: {mv}")
        cells.append(mv)
    return cells


def _extract_temps(payload: Dict[str, Any]) -> tuple[float, float]:
    temps = payload.get("temperatures_c")
    if isinstance(temps, list) and temps:
        vals = [float(x) for x in temps]
        return min(vals), max(vals)
    t_single = payload.get("temperature_c")
    if t_single is not None:
        val = float(t_single)
        return val, val
    raise ValueError("Missing 'temperatures_c' list or 'temperature_c' scalar.")


def load_bms_file(path: Path) -> Dict[str, Any]:
    """Load a BMS snapshot from JSON or single-row/key-value CSV."""
    suffix = path.suffix.lower()
    text = path.read_text(encoding="utf-8")
    if suffix == ".json":
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("JSON root must be an object containing BMS fields.")
        return data
    if suffix == ".csv":
        rows = list(csv.DictReader(text.splitlines()))
        if not rows:
            raise ValueError("CSV file contains no data rows.")
        row = rows[0]
        cells_raw = row.get("cell_voltages_mv", "")
        cells = [int(x.strip()) for x in cells_raw.split(";") if x.strip()]
        faults_raw = row.get("fault_flags", "")
        faults = [x.strip() for x in faults_raw.split(";") if x.strip()]
        temps_raw = row.get("temperatures_c", "")
        temps = [float(x.strip()) for x in temps_raw.split(";") if x.strip()]
        out: Dict[str, Any] = {
            "robot_model": row.get("robot_model", "g1"),
            "cell_voltages_mv": cells,
            "soc_pct": float(row["soc_pct"]) if row.get("soc_pct") else 0.0,
            "temperatures_c": temps,
            "fault_flags": faults,
        }
        if row.get("soh_pct"):
            out["soh_pct"] = float(row["soh_pct"])
        if row.get("cycle_count"):
            out["cycle_count"] = int(row["cycle_count"])
        return out
    raise ValueError(f"Unsupported file format '{suffix}'. Use .json or .csv.")


def audit_bms_payload(
    payload: Dict[str, Any],
    robot_override: Optional[str] = None,
    check_air_freight: bool = False,
) -> BmsAuditReport:
    """Audit a Unitree BMS payload fail-closed against NJ-01..NJ-48 battery & UN38.3 gates."""
    robot_model = _normalize_robot_model(robot_override or payload.get("robot_model"))
    spec = PACK_SPECS[robot_model]

    cells = _extract_cell_voltages(payload)
    cell_min = min(cells)
    cell_max = max(cells)
    cell_delta = cell_max - cell_min

    soc_raw = payload.get("soc_pct")
    if soc_raw is None or isinstance(soc_raw, bool):
        raise ValueError("Missing numeric 'soc_pct' (0..100).")
    soc_pct = float(soc_raw)
    if not (0.0 <= soc_pct <= 100.0):
        raise ValueError(f"Out-of-range soc_pct: {soc_pct}")

    soh_raw = payload.get("soh_pct")
    soh_pct = float(soh_raw) if soh_raw is not None else None
    if soh_pct is not None and not (0.0 <= soh_pct <= 100.0):
        raise ValueError(f"Out-of-range soh_pct: {soh_pct}")

    cyc_raw = payload.get("cycle_count")
    cycle_count = int(cyc_raw) if cyc_raw is not None else None
    if cycle_count is not None and cycle_count < 0:
        raise ValueError(f"Negative cycle_count: {cycle_count}")

    t_min, t_max = _extract_temps(payload)
    faults = [str(f).strip() for f in (payload.get("fault_flags") or []) if str(f).strip()]

    warnings: List[str] = []
    rejects: List[str] = []

    if len(cells) != spec["expected_cells"]:
        warnings.append(
            f"Observed {len(cells)} cells vs nominal {spec['expected_cells']}S for {robot_model.upper()}."
        )

    if cell_min < spec["cell_min_mv"] or cell_max > spec["cell_max_mv"]:
        rejects.append(
            f"Cell voltage out of safe window [{spec['cell_min_mv']}, {spec['cell_max_mv']}] mV "
            f"(min={cell_min} mV, max={cell_max} mV)."
        )

    if cell_delta > spec["reject_delta_mv"]:
        rejects.append(
            f"Severe cell imbalance: {cell_delta} mV > reject threshold {spec['reject_delta_mv']} mV."
        )
    elif cell_delta > spec["warn_delta_mv"]:
        warnings.append(
            f"Elevated cell imbalance: {cell_delta} mV > 30 mV target ({spec['warn_delta_mv']} mV)."
        )

    if soh_pct is None:
        warnings.append("Missing SOH telemetry ('soh_pct'); cannot certify Grade-S pre-owned pack.")
    elif soh_pct < 85.0:
        rejects.append(f"BMS SOH {soh_pct:.1f}% < 85.0% minimum floor.")
    elif soh_pct < 88.0:
        warnings.append(f"BMS SOH {soh_pct:.1f}% is below 88.0% Grade-A target (apply battery derate).")

    if cycle_count is None:
        warnings.append("Missing cycle_count; verify BMS firmware dump before final valuation.")
    elif cycle_count > spec["reject_cycles"]:
        rejects.append(f"High cycle count {cycle_count} > {spec['reject_cycles']} threshold.")
    elif cycle_count > spec["warn_cycles"]:
        warnings.append(f"Cycle count {cycle_count} > {spec['warn_cycles']} warning threshold.")

    if t_min < 0.0 or t_max > 55.0:
        rejects.append(f"Cell temperature out of safe band [0, 55] C (min={t_min:.1f} C, max={t_max:.1f} C).")
    elif t_max > 45.0:
        warnings.append(f"Warm pack temperature {t_max:.1f} C (> 45.0 C); re-check under ambient rest.")

    if faults:
        rejects.append(f"Active BMS fault flag(s): {', '.join(faults)}.")

    air_freight_ready = (soc_pct <= 30.0) and (len(rejects) == 0)
    if check_air_freight and soc_pct > 30.0:
        rejects.append(f"UN38.3 IATA DGR requires SOC <= 30.0% for air shipment (current {soc_pct:.1f}%).")

    if rejects:
        status = "REJECT"
        grade = "REJECT"
    elif warnings:
        status = "WARN"
        grade = "B" if (soh_pct is not None and soh_pct < 88.0) or cell_delta > 45 else "A"
    else:
        status = "PASS"
        grade = "S"

    return BmsAuditReport(
        robot_model=robot_model,
        pack_label=spec["name"],
        status=status,
        grade=grade,
        cell_count=len(cells),
        cell_min_mv=cell_min,
        cell_max_mv=cell_max,
        cell_delta_mv=cell_delta,
        soc_pct=round(soc_pct, 2),
        soh_pct=round(soh_pct, 2) if soh_pct is not None else None,
        cycle_count=cycle_count,
        temp_min_c=round(t_min, 2),
        temp_max_c=round(t_max, 2),
        fault_flags=faults,
        air_freight_ready=air_freight_ready,
        warnings=warnings,
        reject_reasons=rejects,
    )
