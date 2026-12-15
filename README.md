# EU-27 & US End-of-Winter Gas Storage Regime Risk (`OPA-EOW`)

> **Status: Pre-Launch (Private Development).** This repository is private until the `OPA-EOW` API endpoints deploy to production, commercial weather-feed licensing is confirmed, and the past-winter backtest (including 2021–22) passes `scripts/pre_publish_gate.py`.

[![License: MIT (Code)](https://img.shields.io/badge/Code_License-MIT-yellow.svg)](LICENSE)
[![Data License: CC-BY-4.0](https://img.shields.io/badge/Data_License-CC--BY--4.0-lightgrey.svg)](dataset-metadata.json)

Python client, analysis notebook, and snapshot tooling for **OilPriceAPI's `OPA-EOW` analytical physical signal**:

- **European Union (`OPA-EOW-EU`, EU-27)**: Fuses GIE AGSI+ underground working gas storage (TWh and % full) with 15-day **50-member ECMWF IFS 0.25°** temperature ensembles on full 360-hour **00Z and 12Z** cycles (06Z/18Z runs stop at 144h) across demand-weighted EU-27 heating centers (Frankfurt, Amsterdam, Paris, Milan, Warsaw — excluding non-EU UK).
- **United States Lower 48 (`OPA-EOW-US`)**: Fuses weekly EIA Lower 48 working gas storage (Bcf) with 15-day **30-member NOAA GEFS Seamless** ensembles (**0.25° days 1–10** stitched with **0.5° days 11–15**, updated 6-hourly) across Chicago, New York, Dallas, Denver, and Boston.
- **Days 16 through March 31**: Beyond the 15-day NWP weather horizon, every ensemble member is convolved across a calendar-month tapered withdrawal curve and **10 historical winter severity analogs (2015–16 through 2024–25)** — yielding 500 EU paths and 300 US paths for `P10`, `P50`, `P90`, and critical-floor breach probability.
- **EU LNG Supply Sensitivity**: Publishes explicit `base`, `tight_lng` (Russian LNG ban / tight global supply stress), and `ample_lng` scenarios alongside weather ensemble uncertainty.
- **US Capacity Denominator**: US percentages divide EIA working gas (Bcf) by **4,683 Bcf working gas design capacity** (EIA *Underground Natural Gas Working Storage Capacity*, May 2026 report), placing the 30% floor at **~1,405 Bcf**. EIA demonstrated peak capacity (~4,283 Bcf; 30% ≈ 1,285 Bcf) is also surfaced in metadata.
- **Active Season**: Winter drawdown modeling runs **November 1 – March 31**; April–October returns an honest `off_season` status with current storage fill only.

## Quick Start (Zero Dependencies, No API Key Required Once Deployed)

```bash
python3 fetch_opa_eow.py
```

For authenticated access and higher rate limits (matching OilPriceAPI's canonical `OILPRICEAPI_KEY` environment variable):

```bash
export OILPRICEAPI_KEY="your_api_key"
python3 fetch_opa_eow.py --save-csv
```

## Planned API Endpoints (Pending Production Release Train)

- **Keyless Public JSON (5-min cached):** `https://api.oilpriceapi.com/v1/demo/signals/gas-storage-regime`
- **Authenticated JSON:** `https://api.oilpriceapi.com/v1/signals/gas-storage-regime` (`Authorization: Token YOUR_API_KEY`)
- **SVG Chart Card:** `https://api.oilpriceapi.com/v1/demo/signals/opa-eow.svg`
- **Markdown Brief:** `https://api.oilpriceapi.com/v1/demo/signals/brief.md`
- **Web Page:** `https://www.oilpriceapi.com/signals/eu-gas-winter-risk`
- **MCP Tool:** `opa_get_gas_storage_regime` (live in npm [`oilpriceapi-mcp@3.9.0+`](https://www.npmjs.com/package/oilpriceapi-mcp), keyless stdio via `npx -y oilpriceapi-mcp`).

## Pre-Publish Release Gate

Before making this repository public or enabling scheduled weekly snapshots, run:

```bash
python3 scripts/pre_publish_gate.py
```

The gate fails closed unless:
1. All live JSON, SVG, and Markdown endpoints return HTTP `200` with valid content types.
2. `fetch_opa_eow.py` exits `0` against live production.
3. EU output includes `base`, `tight_lng`, and `ample_lng` scenarios and US output reports the `4,683 Bcf` design capacity denominator.
4. Past-winter backtest verification (including 2021–22, with misses documented) has been reviewed.

## Licensing & Attribution

- **Code** (`fetch_opa_eow.py`, `opa_eow_analysis.ipynb`, `scripts/`): licensed under the **MIT License** ([LICENSE](LICENSE)).
- **Snapshot Datasets** (`data/*`, [dataset-metadata.json](dataset-metadata.json)): licensed under **CC-BY-4.0**.
- `OPA-EOW` is a derived analytical signal computed by OilPriceAPI (Metiri Labs LLC) from public storage filings and numerical weather ensembles. Please cite `oilpriceapi.com` when referencing.
