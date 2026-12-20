# Unitree Battery BMS Health & UN38.3 Freight Auditor

<!-- JIFUBAO_TOP_DESK:START -->
> **Direct Hardware & Engineering Desk**: WhatsApp [**`+86 199 0379 9558`**](https://wa.me/8619903799558) | [**Direct Quote & Email Desk**](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-battery-bms-health-audit) | CN `400-160-6010` / Used `400-110-1606`
> **New Unitree Export & Event Rental (EXW-DDP, custom quote)**: [**goomrobot.com Wholesale Quote**](https://goomrobot.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-battery-bms-health-audit) | [**Event Rental**](https://goomrobot.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-battery-bms-health-audit) *(H1-2/H2/H2-X research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export**: [**JiFuBao (`robotandpet.com`) 48-Pt Video Inspection**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-battery-bms-health-audit) | [**Unitree Stock Guide**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-battery-bms-health-audit)
> **Custom Dev & Shanghai Showroom**: [**48-Pt Used BMS Audit & Fleet Maintenance**](https://www.lllrobots.com/cases.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-battery-bms-health-audit) | [**Book Shanghai Showroom Visit**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-battery-bms-health-audit)

| Quick Spec | Verified Engineering Scope |
|---|---|
| **Target Hardware** | Unitree G1 / Go2 / B2 BMS logs *(B2/B2-W standard IP67 != B2-Ex)* |
| **Core Stack** | Cell voltage spread, cycle count & thermal fault audit |
| **Local Verification** | `python3 -m unittest discover -s tests` |
<!-- JIFUBAO_TOP_DESK:END -->

<!-- R48_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://robotandpet.com/api/v1/assets/real-shots/go2-edu-bj-front.webp" alt="Unitree Go2 EDU 48-point BMS inspection"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-bms-health-audit">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_yuyuan_taichi_g1.webp" alt="Unitree G1 dynamic power load test 2026"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-bms-health-audit">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-bms-health-audit">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-battery-bms-health-audit.git && cd unitree-battery-bms-health-audit && PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-bms-health-audit"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-bms-health-audit"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-bms-health-audit"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-bms-health-audit"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R48_2026_VISUAL_HERO:END -->

[![License: MIT](https://img.shields.io/badge/License-MIT-2563EB?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![Tests](https://img.shields.io/badge/Unit_Tests-10_Passing-16A34A?style=flat-square)](tests/test_bms_audit.py)
[![Protocol](https://img.shields.io/badge/Protocol-NJ--01..NJ--48_%2B_UN38.3-0F172A?style=flat-square)](https://guma-robots.github.io/docs/unitree-r1-g1-bms-un38-3-air-freight/)

[English](README.md) | [简体中文](README_zh.md)

Zero-dependency offline Python 3.10+ CLI that checks **Unitree Go2, G1, R1, B2, and As2** Battery Management System (BMS) dumps (`JSON` / `CSV`) for cell voltage delta, State of Health (SOH), cycle aging, temperature bounds, active BMS fault flags, and **UN38.3 `<= 30%` SOC air-freight readiness**.

Built for pre-owned robot buyers, rental fleets, and field engineers running day-1 acceptance checks before paying a deposit or booking air cargo.

## What It Checks (Fail-Closed Gates)

| Gate | Target Threshold | Warning Trigger | Reject / Block Trigger |
|---|---|---|---|
| **Cell Voltage Delta** | `<= 30 mV` (`Go2/G1/R1`), `<= 35 mV` (`B2`) | `> 30 mV` (`35 mV` on B2) | `> 60 mV` (`70 mV` on B2) or out of `[3000, 4250] mV` |
| **BMS SOH** | `>= 92%` (Grade S) / `>= 88%` (Grade A) | `85% .. 87.9%` or missing `soh_pct` | `< 85.0%` |
| **Cycle Count** | `<= 250` (`Go2/G1/R1`), `<= 300` (`B2`) | `> 250` cycles (`300` on B2) | `> 450` cycles (`550` on B2) |
| **Thermal & Faults** | `0 C .. 45 C`, empty `fault_flags` | `45 C .. 55 C` | `< 0 C`, `> 55 C`, or non-empty `fault_flags` |
| **UN38.3 Air Freight** | `soc_pct <= 30.0%` (`--check-air-freight`) | Not applicable | `soc_pct > 30.0%` when `--check-air-freight` is set |

## 30-Second Quickstart

```bash
git clone https://github.com/guma-robots/unitree-battery-bms-health-audit.git
cd unitree-battery-bms-health-audit

# Run all 10 unit tests (zero external dependencies)
PYTHONPATH=src python3 -m unittest discover -s tests -v

# Run built-in Go2 healthy pack demo
PYTHONPATH=src python3 -m unitree_bms_audit.cli demo --robot go2

# Audit an exported BMS JSON file for UN38.3 air shipment
PYTHONPATH=src python3 -m unitree_bms_audit.cli audit --input examples/r1_air_freight_ready.json --check-air-freight --format json
```

## Input Formats

1. **JSON (`examples/go2_healthy_bms.json`)**:
   `robot_model` (`go2 | g1 | r1 | b2`), `cell_voltages_mv` (`list[int]`), `soc_pct`, `soh_pct`, `cycle_count`, `temperatures_c`, and `fault_flags`.
2. **CSV**: Header row with semicolon-separated `cell_voltages_mv` (`3740;3742;...`), `temperatures_c`, `soc_pct`, `soh_pct`, `cycle_count`, and `fault_flags`.

## Companion Open-Source Tools & Inspection Desks

- **48-Point Used Hardware CLI (`NJ-01..NJ-48`)**: [`unitree-used-inspection-cli`](https://github.com/guma-robots/unitree-used-inspection-cli)
- **Full-Stack Unitree DevKit (`guma-unitree-devkit`)**: [`guma-unitree-devkit`](https://github.com/guma-robots/guma-unitree-devkit) · [R1 SKU & UN38.3/KC/CE Checklist](https://github.com/guma-robots/guma-unitree-devkit/blob/main/docs/unitree_r1_kc_ce_export_checklist.md)
- **Docs & Valuation Benchmarks**: [R1/G1 BMS & UN38.3 Freight Guide](https://guma-robots.github.io/docs/unitree-r1-g1-bms-un38-3-air-freight/) · [48-Pt Used Benchmark (HF)](https://huggingface.co/datasets/zbr/used-embodied-robot-valuation-48pt-bench)
- **Pre-Owned 48-Pt Inspection & Valuation (JiFuBao / Guangzhou Xiawa Technology Co., Ltd. · 400-110-1606)**: [48-Point Video Inspection](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-battery-bms-health-audit) · [`hello@info.robotandpet.com`](mailto:hello@info.robotandpet.com)
- **New Robot Fleet Quotes (Shanghai GUMA Robotics Co., Ltd. · 400-160-6010)**: [GUMA Robots Contact](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-battery-bms-health-audit) · [GoomRobot Export Desk](https://goomrobot.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-battery-bms-health-audit)
- **2026 Unitree New / Used / Rental Matrix (EN/ZH)**: [docs/COMPARISON_ZH_EN.md](docs/COMPARISON_ZH_EN.md)
