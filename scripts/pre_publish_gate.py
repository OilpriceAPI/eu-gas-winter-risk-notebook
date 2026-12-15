#!/usr/bin/env python3
"""Fail-closed pre-publish release gate for OPA-EOW public repository launch."""

from __future__ import annotations

import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BASE = "https://api.oilpriceapi.com"
CHECKS = [
    (f"{BASE}/v1/demo/signals/gas-storage-regime", "application/json"),
    (f"{BASE}/v1/demo/signals/opa-eow.svg", "image/svg+xml"),
    (f"{BASE}/v1/demo/signals/brief.md", "text/markdown"),
]
REQUIRED_EU_SCENARIOS = {"base", "tight_lng", "ample_lng"}


def check_url(url: str, expected_ct: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "opa-eow-pre-publish-gate/1.1"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            if resp.status != 200:
                raise RuntimeError(f"{url} returned HTTP {resp.status}")
            ct = resp.headers.get("Content-Type", "")
            if expected_ct not in ct:
                raise RuntimeError(f"{url} unexpected Content-Type: {ct!r} (expected {expected_ct!r})")
            return resp.read()
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"{url} failed with HTTP {exc.code}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"{url} network error: {exc.reason}") from exc


def main() -> int:
    errors: list[str] = []
    json_payload: dict | None = None

    for url, ct in CHECKS:
        try:
            body = check_url(url, ct)
            if ct == "application/json":
                json_payload = json.loads(body.decode("utf-8"))
        except Exception as exc:
            errors.append(str(exc))

    if json_payload is not None:
        regions = json_payload.get("data", {}).get("regions", {})
        eu = regions.get("eu", {})
        us = regions.get("us", {})
        if eu.get("status") not in ("ok", "off_season"):
            errors.append(f"EU status is not live/off_season: {eu.get('status')!r} (reason={eu.get('reason')!r})")
        if eu.get("status") == "ok":
            if eu.get("weather_feed_tier") != "open_meteo_commercial":
                errors.append(
                    f"EU weather_feed_tier must be 'open_meteo_commercial' before public launch, got {eu.get('weather_feed_tier')!r}"
                )
            scenarios = eu.get("scenarios")
            if not isinstance(scenarios, dict) or not REQUIRED_EU_SCENARIOS.issubset(scenarios.keys()):
                errors.append(f"EU payload missing required LNG scenarios {sorted(REQUIRED_EU_SCENARIOS)}")

        if us.get("status") not in ("ok", "off_season"):
            errors.append(f"US status is not live/off_season: {us.get('status')!r} (reason={us.get('reason')!r})")
        if us.get("status") in ("ok", "off_season"):
            if abs(float(us.get("storage_capacity") or 0) - 4683.0) > 1.0:
                errors.append(f"US storage_capacity expected 4683 Bcf EIA design capacity, got {us.get('storage_capacity')!r}")
        if us.get("status") == "ok" and us.get("weather_feed_tier") != "open_meteo_commercial":
            errors.append(
                f"US weather_feed_tier must be 'open_meteo_commercial' before public launch, got {us.get('weather_feed_tier')!r}"
            )

    proc = subprocess.run([sys.executable, str(REPO_ROOT / "fetch_opa_eow.py")], capture_output=True, text=True)
    if proc.returncode != 0:
        errors.append(f"Quick Start failed (exit {proc.returncode}): {proc.stderr.strip()}")

    if errors:
        print("PRE-PUBLISH GATE FAILED — DO NOT MAKE REPO PUBLIC:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("PRE-PUBLISH GATE PASSED: all OPA-EOW endpoints, commercial weather licensing, schema checks, and Quick Start verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
