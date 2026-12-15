# EU & US End-of-Winter Gas Storage Regime Risk (`OPA-EOW`)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/OilpriceAPI/eu-gas-winter-risk-notebook/blob/main/opa_eow_analysis.ipynb)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![Live OPA-EOW Signal](https://api.oilpriceapi.com/v1/demo/signals/opa-eow.svg)

Open-source Python script, Jupyter/Colab notebook, and weekly auto-updating dataset tracking **OilPriceAPI's `OPA-EOW` proprietary physical signal**:
- **European Union (`OPA-EOW-EU`)**: Fuses GIE AGSI+ underground gas storage fill/TWh with 15-day **50-member ECMWF IFS 0.25°** temperature ensembles across core NW/Central European heating demand centers.
- **United States Lower 48 (`OPA-EOW-US`)**: Fuses EIA Lower 48 working gas storage with 15-day **30-member NOAA GEFS 0.25°** temperature ensembles across core Midwest/Northeast heating centers.
- **Outputs**: March 31 End-of-Winter storage percentiles (`P10`, `P50`, `P90`), probability of breaching critical storage floors (`< 20%` EU / `< 30%` US), 15-day HDD ensemble spread, and probabilistic **Regime Shift Alerts (`>= 15pp`)**.

Live interactive page: [https://www.oilpriceapi.com/signals/eu-gas-winter-risk](https://www.oilpriceapi.com/signals/eu-gas-winter-risk)

## Quick Start (Zero Dependencies, No API Key Required)

```bash
python3 fetch_opa_eow.py
```

For higher rate limits, custom region queries, and automated integration alongside Dutch TTF (`DUTCH_TTF_EUR`), Henry Hub (`NATURAL_GAS_USD`), and EU carbon (`EU_CARBON_EUR`), set `OILPRICE_API_KEY`:

```bash
export OILPRICE_API_KEY="your_api_key"
python3 fetch_opa_eow.py --save-csv
```

## Direct JSON & Markdown Endpoints

- **Keyless Public JSON (5-min cached):** `https://api.oilpriceapi.com/v1/demo/signals/gas-storage-regime`
- **Authenticated JSON:** `https://api.oilpriceapi.com/v1/signals/gas-storage-regime` (`Authorization: Token YOUR_API_KEY`)
- **Live Embeddable SVG Card:** `https://api.oilpriceapi.com/v1/demo/signals/opa-eow.svg`
- **LLM/Agent Markdown Brief:** `https://api.oilpriceapi.com/v1/demo/signals/brief.md`
- **MCP Tool (Claude / Cursor / ChatGPT):** `opa_get_gas_storage_regime` via `npx -y oilpriceapi-mcp` or `https://mcp.oilpriceapi.com/mcp`

## Embed This Live Chart

```markdown
![OPA-EOW Gas Storage Risk](https://api.oilpriceapi.com/v1/demo/signals/opa-eow.svg)
```

## Attribution

`OPA-EOW` is a derived analytical signal computed by OilPriceAPI from public weather ensembles and public storage filings. Please cite `oilpriceapi.com` when referencing or embedding this index.
