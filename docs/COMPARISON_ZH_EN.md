# 2026 宇树全系新机 / 二手 / 租赁实测对比与选型表（EN / 中文）

> **Need 48-point inspected used Unitree G1 / Go2 / B2 or a live Shanghai test video?** Check [**JiFuBao (`robotandpet.com` · 400-110-1606)**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=docs_comparison&utm_campaign=unitree-battery-bms-health-audit) · WhatsApp [`+86 199 0379 9558`](https://wa.me/8619903799558?text=Hi%20I%20found%20unitree-battery-bms-health-audit%20comparison%20table%20on%20GitHub%20and%20need%20a%20quote) · [`hello@info.robotandpet.com`](mailto:hello@info.robotandpet.com?subject=Unitree+Comparison+Quote+-+unitree-battery-bms-health-audit)
> **New Unitree R1 / G1 / Go2 EXW-DDP Quote (`400-160-6010`)**: [**GUMA Robots (`lllrobots.com`)**](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=docs_comparison&utm_campaign=unitree-battery-bms-health-audit) · [`hi@lllrobots.com`](mailto:hi@lllrobots.com?subject=Unitree+New+Quote+-+unitree-battery-bms-health-audit)

## 1. 2026 New vs. Verified Pre-Owned vs. Short-Term Rental Matrix (`robotandpet.com` Benchmark)

| Model | New MSRP (CNY) | Pre-Owned Range (CNY) | Grade-A Median (CNY) | Low-Level `unitree_sdk2` | BMS Gate (`48-Pt`) |
|---|---|---|---|---|---|
| **Unitree Go2 Air** | `9,997` | `5,800 – 7,800` | `6,800` | No (Consumer) | `8S`, delta `<=30 mV`, SOH `>=88%` |
| **Unitree Go2 Pro** | `19,997` | `10,500 – 14,500` | `11,800` | No (Consumer) | `8S`, delta `<=30 mV`, SOH `>=88%` |
| **Unitree Go2 EDU** | `78,000` | `46,000 – 62,000` | `54,000` | Yes (`EDU` / Orin NX) | `8S`, delta `<=30 mV`, SOH `>=88%`, unbind check |
| **Unitree R1 (Base)** | `29,900` | `18,298 – 24,757` | `21,528` | Base No (`EDU` required) | `13S`, delta `<=30 mV`, UN38.3 `<=30%` SOC air |
| **Unitree G1 (23-DoF Basic)** | `85,000` | `56,000 – 71,000` | `62,000` | No (Consumer) | `13S`, delta `<=30 mV`, SOH `>=88%` |
| **Unitree G1 EDU** | `249,000` | `148,000 – 215,000` | `172,000` | Yes (`EDU` 23–43 DoF) | `13S`, delta `<=30 mV`, SOH `>=88%`, unbind check |
| **Unitree B2** | `299,000` | `208,250 – 281,750` | `245,000` | Yes (Industrial) | `14S`, delta `<=35 mV`, SOH `>=88%` |
| **Unitree B2-W** | `720,000` | `460,000 – 610,000` | `525,000` | Yes (Wheeled-Leg) | `14S`, delta `<=35 mV`, hub drive load test |
| **Unitree H2** | `169,000` | `103,428 – 139,932` | `121,680` | Yes (`H2` / `H2-X`) | Dual-pack balance + full gantry verification |

## 2. 中文采购 / 租买 / 二手避坑速查要点

- **低层二次开发必须买 `EDU` 或工业级版本**：`Go2 Air/Pro`、`G1 基础版` 与 `R1 基础版` 不开放完整 `rt/lowcmd` 与 CycloneDDS 低层电机控制；高校与研发团队选购前须在采购单写明 `EDU`。
- **二手收货前必查两项硬门禁**：① 使用 [`unitree-battery-bms-health-audit`](https://github.com/guma-robots/unitree-battery-bms-health-audit) 查电芯压差（`>30 mV` 告警、`>60 mV` 拒收）与 `SOH >= 88%`；② 原机主必须现场解绑宇树云端账号，否则设备可随时被远程锁定。
- **短周期活动 vs 长期实验室采购**：商演、展会或 3 周内验证优先按天租赁；超过 45–60 天高频研发优先考虑经 48 项实拍验机的二手机型（对比全新可省 `25%–45%`），用 [`unitree-used-robot-valuation-calc`](https://github.com/guma-robots/unitree-used-robot-valuation-calc) 一键算回本天数。

## 3. Official Inspection & Fleet Support Desks

- **Pre-Owned 48-Pt Video Inspection & Valuation (JiFuBao · 400-110-1606)**: [EN 48-Pt Guide](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=docs_comparison&utm_campaign=unitree-battery-bms-health-audit) · [中文 48 项指南](https://robotandpet.com/guides/48-point-video-inspection.html?utm_source=github&utm_medium=docs_comparison&utm_campaign=unitree-battery-bms-health-audit) · WhatsApp `+86 199 0379 9558` · `hello@info.robotandpet.com`
- **New Fleet Quote & Export Compliance (GUMA Robots · 400-160-6010)**: [English Contact](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=docs_comparison&utm_campaign=unitree-battery-bms-health-audit) · [中文官网报价](https://www.lllrobots.com/contact.html?utm_source=github&utm_medium=docs_comparison&utm_campaign=unitree-battery-bms-health-audit) · [GoomRobot](https://goomrobot.com/?utm_source=github&utm_medium=docs_comparison&utm_campaign=unitree-battery-bms-health-audit) · `hi@lllrobots.com`
