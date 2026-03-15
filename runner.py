#!/usr/bin/env python3
"""Adapt GeoLift summary JSON into Meridian marketing_input JSON."""

from __future__ import annotations

import argparse
import json

import polars as pl


DEFAULT_RESPONSE_CURVE = [0.5, 1.0, 1.5]


def _load_json(path: str) -> dict:
    if path == "-":
        return json.load(__import__("sys").stdin)
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _safe_float(value: object, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _safe_int(value: object, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _derive_response_curve(percent_lift: float) -> list[float]:
    # Keep the Meridian demo stable while still reflecting the GeoLift signal.
    lift = max(min(percent_lift, 1.0), -0.5)
    low = max(0.25, round(1.0 - max(lift, 0.0), 2))
    high = min(2.0, round(1.0 + max(lift, 0.1), 2))
    values = sorted({round(low, 2), 1.0, round(high, 2)})
    return values or DEFAULT_RESPONSE_CURVE


def adapt(geolift_summary: dict) -> dict:
    treatment = geolift_summary.get("treatment", {})
    results = geolift_summary.get("results", {})
    config = geolift_summary.get("config", {})
    donor_weights = geolift_summary.get("donor_weights", [])

    donor_frame = pl.DataFrame(
        donor_weights if isinstance(donor_weights, list) and donor_weights else [{"location": "unknown", "weight": 0.0}]
    )
    top_donor = donor_frame.sort("weight", descending=True).row(0, named=True)

    start = _safe_int(treatment.get("treatment_start_time"), 1)
    end = _safe_int(treatment.get("treatment_end_time"), start)
    duration = max(1, end - start + 1)
    percent_lift = _safe_float(results.get("percent_lift"), _safe_float(config.get("lift_pct"), 0.12))

    seed = abs(int(round(percent_lift * 10_000))) + duration + _safe_int(config.get("seed"), 7)

    return {
        "sampling": {
            "n_chains": 1,
            "n_adapt": 25,
            "n_burnin": 25,
            "n_keep": 25,
            "seed": seed,
        },
        "model_spec": {
            "max_lag": max(2, min(8, duration // 2)),
            "knots": max(4, min(8, duration)),
        },
        "response_curve": {
            "spend_multipliers": _derive_response_curve(percent_lift),
        },
        "adapter_context": {
            "source_model": geolift_summary.get("model", "geolift"),
            "source_data": geolift_summary.get("data_source", "unknown"),
            "treatment_window": {
                "start": start,
                "end": end,
                "duration": duration,
            },
            "geolift_results": {
                "percent_lift": percent_lift,
                "incremental_outcome": _safe_float(results.get("incremental_outcome")),
                "p_value": _safe_float(results.get("p_value"), 1.0),
            },
            "top_donor": top_donor,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert GeoLift output into Meridian marketing_input JSON.")
    parser.add_argument("input", nargs="?", default="-", help="Path to GeoLift summary JSON, or '-' for stdin.")
    args = parser.parse_args()

    result = adapt(_load_json(args.input))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
