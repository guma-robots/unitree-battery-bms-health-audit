# Security & Safety Boundary

`unitree-battery-bms-health-audit` is a strictly **read-only, offline** diagnostic utility. It parses exported JSON or CSV Battery Management System (BMS) snapshots and never transmits DDS/CAN frames or opens network connections to live robot hardware.

Physical battery packs showing cell voltage imbalance above `60 mV`, swollen cells, NTC sensor faults, or locked BMS error flags must be quarantined outdoors in fireproof storage and never shipped by air.

Report security issues via [GitHub Issues](https://github.com/guma-robots/unitree-battery-bms-health-audit/issues) or email `opensource@lllrobots.com`.
