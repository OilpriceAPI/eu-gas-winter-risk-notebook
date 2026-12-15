# EU-27 & US End-of-Winter Gas Storage Regime Risk (`OPA-EOW`)

[![License: MIT (Code)](https://img.shields.io/badge/Code_License-MIT-yellow.svg)](LICENSE)
[![Data License: CC-BY-4.0](https://img.shields.io/badge/Data_License-CC--BY--4.0-lightgrey.svg)](dataset-metadata.json)

![OPA-EOW Live Card](https://api.oilpriceapi.com/v1/demo/signals/opa-eow.svg)

Python client, analysis/backtest notebook, and auto-updating weekly dataset for **OilPriceAPI's live `OPA-EOW` analytical physical signal**:

- **European Union (`OPA-EOW-EU`, EU-27)**: Fuses GIE AGSI+ underground working gas storage (TWh and % full) with a 15-day **3-model commercial NWP consensus** (`ECMWF IFS 0.25°`, `ECMWF AIFS 0.25°`, and `NOAA GFS Seamless`, updated 6-hourly) across demand-weighted EU-27 heating centers (Frankfurt, Amsterdam, Paris, Milan, Warsaw — excluding non-EU UK).
- **United States Lower 48 (`OPA-EOW-US`)**: Fuses weekly EIA Lower 48 working gas storage (Bcf) with the same 15-day **3-model commercial NWP consensus** (`NOAA GFS Seamless`, `ECMWF IFS 0.25°`, `ECMWF AIFS 0.25°`, updated 6-hourly) across Chicago, New York, Dallas, Denver, and Boston.
- **Days 16 through March 31**: Beyond the 15-day NWP forecast horizon, every weather member is convolved across a calendar-month tapered withdrawal curve and **10 historical winter severity analogs (2015–16 through 2024–25)** — yielding **30 trajectory paths** per LNG scenario in 3-model commercial consensus mode (each API response reports the exact active `ensemble_model`, `ensemble_members`, and `trajectory_paths`, and automatically expands to full multi-member ensembles when an ensemble feed tier is active).
- **EU LNG Supply Sensitivity**: Publishes explicit `base`, `tight_lng` (Russian LNG ban / tight global supply stress), and `ample_lng` scenarios alongside weather uncertainty.
- **US Capacity Denominator**: US percentages divide EIA working gas (Bcf) by **4,683 Bcf working gas design capacity** (EIA *Underground Natural Gas Working Storage Capacity*, May 2026 report), placing the 30% floor at **~1,405 Bcf**. EIA demonstrated peak capacity (~4,283 Bcf; 30% ≈ 1,285 Bcf) is also surfaced in metadata.
- **Active Season**: Winter drawdown modeling runs **November 1 – March 31**; April–October returns an honest `off_season` status with current storage fill only.

## Quick Start (Zero Dependencies, No API Key Required)

```bash
python3 fetch_opa_eow.py
```

For authenticated access and higher rate limits (matching OilPriceAPI's canonical `OILPRICEAPI_KEY` environment variable):

```bash
export OILPRICEAPI_KEY="your_api_key"
python3 fetch_opa_eow.py --save-csv
```

Weekly snapshots are archived in [`data/opa_eow_history.csv`](data/opa_eow_history.csv) (CC-BY-4.0) via GitHub Actions every Monday after passing [`scripts/pre_publish_gate.py`](scripts/pre_publish_gate.py).

## Live API Endpoints

- **Keyless Public JSON (5-min cached):** `https://api.oilpriceapi.com/v1/demo/signals/gas-storage-regime`
- **Authenticated JSON:** `https://api.oilpriceapi.com/v1/signals/gas-storage-regime` (`Authorization: Token YOUR_API_KEY`)
- **SVG Chart Card:** `https://api.oilpriceapi.com/v1/demo/signals/opa-eow.svg`
- **Markdown Brief:** `https://api.oilpriceapi.com/v1/demo/signals/brief.md`
- **Web Page:** `https://www.oilpriceapi.com/signals/eu-gas-winter-risk`
- **MCP Tool:** `opa_get_gas_storage_regime` (live in npm [`oilpriceapi-mcp@3.9.0+`](https://www.npmjs.com/package/oilpriceapi-mcp), keyless stdio via `npx -y oilpriceapi-mcp`).

## Backtest & Release Gate

- **Historical Backtest:** [`opa_eow_analysis.ipynb`](opa_eow_analysis.ipynb) includes an offline-reproducible completed-winter backtest (2021–22 through 2024–25) against realized GIE AGSI+ March 31 fills with model misses shown explicitly, separate from the active 2026–27 forward projection.
- **Automated Live Verification:** Run `python3 scripts/pre_publish_gate.py` to fail-closed verify HTTP 200 on JSON/SVG/brief, commercial weather licensing (`weather_feed_tier=open_meteo_commercial`), EU LNG scenarios, US `4,683 Bcf` capacity basis, and Quick Start exit `0`.

## Licensing & Attribution

- **Code** (`fetch_opa_eow.py`, `opa_eow_analysis.ipynb`, `scripts/`): licensed under the **MIT License** ([LICENSE](LICENSE)).
- **Snapshot Datasets** (`data/*`, [dataset-metadata.json](dataset-metadata.json)): licensed under **CC-BY-4.0**.
- `OPA-EOW` is a derived analytical signal computed by OilPriceAPI (Metiri Labs LLC) from public storage filings and numerical weather forecasts. Please cite `oilpriceapi.com` when referencing.
