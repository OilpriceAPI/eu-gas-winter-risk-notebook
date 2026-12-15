#!/usr/bin/env python3
"""Fetch OilPriceAPI OPA-EOW End-of-Winter Gas Storage Regime Risk (stdlib only)."""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

PUBLIC_URL = "https://api.oilpriceapi.com/v1/demo/signals/gas-storage-regime"
AUTH_URL = "https://api.oilpriceapi.com/v1/signals/gas-storage-regime"


def resolve_api_key() -> str | None:
    """Prefer canonical OILPRICEAPI_KEY; fall back to legacy OILPRICE_API_KEY."""
    return os.environ.get("OILPRICEAPI_KEY") or os.environ.get("OILPRICE_API_KEY")


def fetch_eow(api_key: str | None = None, base_url: str | None = None) -> dict:
    if base_url:
        path = "/v1/signals/gas-storage-regime" if api_key else "/v1/demo/signals/gas-storage-regime"
        url = f"{base_url.rstrip('/')}{path}"
    else:
        url = AUTH_URL if api_key else PUBLIC_URL

    headers = {
        "Accept": "application/json",
        "User-Agent": "opa-eu-gas-winter-risk-notebook/1.1",
    }
    if api_key:
        headers["Authorization"] = f"Token {api_key}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(
            f"HTTP {exc.code} from {url}. The OPA-EOW endpoint may not be deployed yet or credentials may be invalid.\nResponse: {body}"
        ) from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error contacting {url}: {exc.reason}") from exc


def _fmt_pct(val: object, width: int = 7) -> str:
    return f"{val:{width - 1}.1f}%" if isinstance(val, (int, float)) else f"{'—':>{width}}"


def print_table(payload: dict) -> None:
    regions = payload.get("data", {}).get("regions", {})
    print("\nOilPriceAPI OPA-EOW — End-of-Winter Gas Storage Regime Risk")
    print("=" * 84)
    print(f"{'Code':<13} {'Status':<12} {'Fill':>7} {'P10':>7} {'P50':>7} {'P90':>7} {'Breach%':>9} {'Shift':>8}")
    print("-" * 84)
    for key in ("eu", "us"):
        r = regions.get(key, {})
        code = r.get("index_code", f"OPA-EOW-{key.upper()}")
        status = r.get("status", "unavailable")
        if status == "off_season":
            print(f"{code:<13} {'off_season':<12} {_fmt_pct(r.get('current_storage_pct'))} {'—':>7} {'—':>7} {'—':>7} {'—':>9} {'—':>8}")
            continue
        if status != "ok":
            print(f"{code:<13} {status:<12} {'—':>7} {'—':>7} {'—':>7} {'—':>7} {'—':>9} {'—':>8}")
            continue
        shift = r.get("prob_shift_pp")
        shift_str = f"{shift:+.1f}pp" if isinstance(shift, (int, float)) else "—"
        print(
            f"{code:<13} {status:<12} "
            f"{_fmt_pct(r.get('current_storage_pct'))} "
            f"{_fmt_pct(r.get('projected_eow_p10'))} "
            f"{_fmt_pct(r.get('projected_eow_p50'))} "
            f"{_fmt_pct(r.get('projected_eow_p90'))} "
            f"{_fmt_pct(r.get('prob_below_critical_pct'), 9)} "
            f"{shift_str:>8}"
        )
    print("-" * 84)
    eu = regions.get("eu", {})
    if eu.get("status") == "ok" and isinstance(eu.get("scenarios"), dict):
        print("EU-27 LNG Supply Sensitivity (March 31):")
        for sc in eu["scenarios"].values():
            print(
                f"  - {sc.get('label', 'scenario'):<36} "
                f"P50={sc.get('projected_eow_p50')}% | P(<20%)={sc.get('prob_below_critical_pct')}%"
            )
    us = regions.get("us", {})
    if us.get("capacity_basis"):
        print(f"US Denominator: {us['capacity_basis']}")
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
        "current_storage_volume",
        "storage_capacity",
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
        for _key, r in regions.items():
            writer.writerow({k: r.get(k) for k in fieldnames})


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch OPA-EOW gas storage regime risk.")
    parser.add_argument("--save-csv", action="store_true", help="Write JSON and append CSV under data/")
    parser.add_argument("--base-url", default=None, help="Override API base URL for staging/local verification")
    args = parser.parse_args()

    try:
        payload = fetch_eow(resolve_api_key(), base_url=args.base_url)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print_table(payload)
    if args.save_csv:
        save_snapshots(payload, Path("data"))
        print("Saved snapshots to data/opa_eow_latest.json and data/opa_eow_history.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
