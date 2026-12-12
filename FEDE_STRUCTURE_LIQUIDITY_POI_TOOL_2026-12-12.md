# Fede structural workspace (section 396)
Reusable local closed-minute inventory. CSV columns: timestamp, open, high, low, close. Explicit start and cut (timezone offsets required); start anchors all completed 1/5/15/30/60/240-minute buckets. No claim of exchange-native higher-timeframe alignment. Maximum 1500 contiguous minutes; missing bars fail. Example:
```powershell
.\.venv\Scripts\python.exe fede_structure_liquidity_poi_tool.py --csv PATH --start 2026-08-17T07:30:00-04:00 --cut 2026-08-17T09:33:00-04:00 --output LOCAL_NEW.json
```
Use reference IDs from the inventory with both --liquidity-id and --poi-id to compare availability, contact, penetration and reclaim clocks. Existing output paths cannot be overwritten. Same completed minute cannot establish intrabar event order. Pivot widths 1 and 2 are engineering alternatives. Wick thresholds, strict close and intersection/reclaim are separate observations; no BOS/MSS/CHoCH or source-selected POI label is inferred. The from_observer adapter binds geometry to the existing M1 record, config, payload and exact completed prefix without changing the observer or V2 rules. No native 30-second evidence inferred, no prior-session inventory supplied by this module. Detailed data stay local. Seven new tests include historical M1 observer binding using artificial 30-second subdivisions solely to preserve minute OHLC.

Validation: 36/36 focused tests passed (7 new), in two suites. Initial test command named a nonexistent test module; corrected to the actual Day28 and source-version test modules. No detector regression observed.
