#!/usr/bin/env python3
"""Fetch live OilPriceAPI OPA-EOW End-of-Winter Gas Storage Regime Risk (stdlib only)."""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import urllib.request
from pathlib import Path

PUBLIC_URL = "https://api.oilpriceapi.com/v1/demo/signals/gas-storage-regime"
AUTH_URL = "https://api.oilpriceapi.com/v1/signals/gas-storage-regime"


def fetch_eow(api_key: str | None = None) -> dict:
    url = AUTH_URL if api_key else PUBLIC_URL
    headers = {
        "Accept": "application/json",
        "User-Agent": "opa-eu-gas-winter-risk-notebook/1.0",
    }
    if api_key:
        headers["Authorization"] = f"Token {api_key}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def print_table(payload: dict) -> None:
    regions = payload.get("data", {}).get("regions", {})
    print("\nOilPriceAPI OPA-EOW — End-of-Winter Gas Storage Regime Risk")
    print("=" * 78)
    print(f"{'Code':<13} {'Status':<11} {'Fill':>7} {'P10':>7} {'P50':>7} {'P90':>7} {'Breach%':>9} {'Shift':>8}")
    print("-" * 78)
    for key in ("eu", "us"):
        r = regions.get(key, {})
        code = r.get("index_code", f"OPA-EOW-{key.upper()}")
        status = r.get("status", "unavailable")
        if status != "ok":
            print(f"{code:<13} {status:<11} {'—':>7} {'—':>7} {'—':>7} {'—':>7} {'—':>9} {'—':>8}")
            continue
        shift = r.get("prob_shift_pp")
        shift_str = f"{shift:+.1f}pp" if isinstance(shift, (int, float)) else "—"
        print(
            f"{code:<13} {status:<11} "
            f"{r.get('current_storage_pct', 0):6.1f}% "
            f"{r.get('projected_eow_p10', 0):6.1f}% "
            f"{r.get('projected_eow_p50', 0):6.1f}% "
            f"{r.get('projected_eow_p90', 0):6.1f}% "
            f"{r.get('prob_below_critical_pct', 0):8.1f}% "
            f"{shift_str:>8}"
        )
    print("-" * 78)
    print("Dashboard: https://www.oilpriceapi.com/signals/eu-gas-winter-risk\n")


def save_snapshots(payload: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "opa_eow_latest.json").write_text(json.dumps(payload, indent=2) + "\n")
    csv_path = out_dir / "opa_eow_history.csv"
    fieldnames = [
        "collected_at",
        "index_code",
        "region",
        "status",
        "current_storage_pct",
        "projected_eow_p10",
        "projected_eow_p50",
        "projected_eow_p90",
        "prob_below_critical_pct",
        "prob_shift_pp",
        "regime_shift_flag",
        "end_of_winter_date",
    ]
    write_header = not csv_path.exists()
    regions = payload.get("data", {}).get("regions", {})
    with csv_path.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        for key, r in regions.items():
            writer.writerow({k: r.get(k) for k in fieldnames})


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch live OPA-EOW gas storage regime risk.")
    parser.add_argument("--save-csv", action="store_true", help="Write JSON and append CSV under data/")
    args = parser.parse_args()

    payload = fetch_eow(os.environ.get("OILPRICE_API_KEY"))
    print_table(payload)
    if args.save_csv:
        save_snapshots(payload, Path("data"))
        print("Saved snapshots to data/opa_eow_latest.json and data/opa_eow_history.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
