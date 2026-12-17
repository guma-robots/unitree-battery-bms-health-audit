# 宇树机器人电池 BMS 健康度与 UN38.3 空运质检 CLI（`unitree-battery-bms-health-audit`）

<!-- JIFUBAO_TOP_DESK:START -->
> **采购二手宇树 G1 / Go2 / B2 需要 48 项实拍验机视频或电芯 SOH 核验？** 查看 [**机复宝 48 项验机与实时残值 (`robotandpet.com` · 400-110-1606)**](https://robotandpet.com/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top8_zh&utm_campaign=unitree-battery-bms-health-audit) · WhatsApp [`+86 199 0379 9558`](https://wa.me/8619903799558?text=%E4%BD%A0%E5%A5%BD%EF%BC%8C%E6%88%91%E5%9C%A8GitHub%E7%9C%8B%E5%88%B0unitree-battery-bms-health-audit%EF%BC%8C%E6%83%B3%E5%92%A8%E8%AF%A2%E4%BA%8C%E6%89%8B%E5%AE%87%E6%A0%9148%E9%A1%B9%E9%AA%8C%E6%9C%BA%E4%B8%8E%E6%8A%A5%E4%BB%B7) · [`hello@info.robotandpet.com`](mailto:hello@info.robotandpet.com?subject=Unitree+BMS+48pt+Used+Quote)
> **全新宇树 R1 / G1 / Go2 采购与出口报关（上海鼓马机器人 · 400-160-6010）**：[**官网联系报价 (`lllrobots.com`)**](https://www.lllrobots.com/contact.html?utm_source=github&utm_medium=readme_top8_zh&utm_campaign=unitree-battery-bms-health-audit) · [**机复宝二手行情库**](https://robotandpet.com/?utm_source=github&utm_medium=readme_top8_zh&utm_campaign=unitree-battery-bms-health-audit) · [`hi@lllrobots.com`](mailto:hi@lllrobots.com?subject=Unitree+New+Fleet+Quote)
<!-- JIFUBAO_TOP_DESK:END -->

[English](README.md) | [简体中文](README_zh.md)

纯 Python 3.10+ 标准库实现的离线只读 BMS 质检工具，支持对 **宇树 Go2 / G1 / R1 / B2 / As2** 导出的 `JSON` 或 `CSV` 电池快照做自动化判级，重点拦出二手交易中最容易踩坑的 **电芯压差过大、SOH 虚标、循环寿命衰减、温度/锁死故障码**，以及 **UN38.3 航空运输 `<= 30%` 荷电状态检查**。

## 核心检查门槛（Fail-Closed 拦截逻辑）

| 检查项 | 合格标准 | 告警线 (`WARN`) | 拒收线 (`REJECT`) |
|---|---|---|---|
| **电芯电压极差** | `Go2/G1/R1 <= 30 mV`、`B2 <= 35 mV` | 超过 `30 mV`（B2 `35 mV`） | 超过 `60 mV`（B2 `70 mV`）或越出 `[3000, 4250] mV` |
| **BMS SOH 健康度** | `>= 92%` 计 S 级，`>= 88%` 计 A 级 | `85% .. 87.9%` 或缺少 `soh_pct` | `< 85.0%` |
| **循环次数** | `Go2/G1/R1 <= 250`、`B2 <= 300` | 超过告警阈值需折价评估 | 超过 `450` 次（B2 `550` 次） |
| **温度与故障标志** | `0 C .. 45 C` 且 `fault_flags` 为空 | `45 C .. 55 C` 建议静置复测 | `< 0 C`、`> 55 C` 或存在任何活动故障码 |
| **UN38.3 空运检查** | 加 `--check-air-freight` 时需 `<= 30% SOC` | — | `SOC > 30.0%` 直接报错阻断交运 |

## 快速上手（零第三方依赖）

```bash
git clone https://github.com/guma-robots/unitree-battery-bms-health-audit.git
cd unitree-battery-bms-health-audit

# 运行全部 10 项单元测试
PYTHONPATH=src python3 -m unittest discover -s tests -v

# 运行内置 Go2 健康电池样例
PYTHONPATH=src python3 -m unitree_bms_audit.cli demo --robot go2

# 校验待空运 R1 电池包是否满足 UN38.3 <= 30% SOC 要求
PYTHONPATH=src python3 -m unitree_bms_audit.cli audit --input examples/r1_air_freight_ready.json --check-air-freight --format json
```

## 配套开源工具与双品牌服务台

- **48 项二手整机验机 CLI（`NJ-01..NJ-48`）**：[`unitree-used-inspection-cli`](https://github.com/guma-robots/unitree-used-inspection-cli)
- **宇树全栈开源工具箱**：[`guma-unitree-devkit`](https://github.com/guma-robots/guma-unitree-devkit) · [R1 选型与 UN38.3/KC/CE 出口清单](https://github.com/guma-robots/guma-unitree-devkit/blob/main/docs/unitree_r1_kc_ce_export_checklist.md)
- **二手 48 项验机与 212 款残值行情（机复宝 · 广州夏蛙科技有限公司 · `400-110-1606`）**：[48 项视频验机指南](https://robotandpet.com/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-battery-bms-health-audit) · [Hugging Face 48 项估值基准](https://huggingface.co/datasets/zbr/used-embodied-robot-valuation-48pt-bench)
- **全新宇树整机报价与商演/高校交付（上海鼓马机器人有限公司 · `400-160-6010`）**：[官网报价入口](https://www.lllrobots.com/contact.html?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-battery-bms-health-audit) · [外贸直采站](https://goomrobot.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-battery-bms-health-audit)
- **2026 宇树全系新机/二手/租赁实测对比表（EN/中文）**: [docs/COMPARISON_ZH_EN.md](docs/COMPARISON_ZH_EN.md)
