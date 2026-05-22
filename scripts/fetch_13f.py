#!/usr/bin/env python3
"""Pull all raw FMP JSON needed for a 13F report quarter.

For each curated fund (by CIK):
  - holdings extract
  - holder performance summary (history)
  - holder industry breakdown

For each watchlist ticker:
  - extract-analytics/holder (paginated — that endpoint can return thousands of rows)
  - symbol-positions-summary

All responses go through fmp_client's disk cache, so re-runs are cheap.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# /// script
# dependencies = ["pyyaml"]
# ///
import yaml

import fmp_client as fmp

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_funds() -> list[dict]:
    data = yaml.safe_load((PROJECT_ROOT / "config" / "funds.yaml").read_text())
    return data.get("funds", [])


def load_watchlist() -> list[str]:
    data = yaml.safe_load((PROJECT_ROOT / "config" / "watchlist.yaml").read_text())
    return [t.upper() for t in data.get("tickers", [])]


def prev_quarter(year: int, quarter: int) -> tuple[int, int]:
    return (year - 1, 4) if quarter == 1 else (year, quarter - 1)


def trailing_quarters(year: int, quarter: int, n: int) -> list[tuple[int, int]]:
    """Return [(year, q), ...] for the last n quarters, most-recent first."""
    out = [(year, quarter)]
    y, q = year, quarter
    for _ in range(n - 1):
        y, q = prev_quarter(y, q)
        out.append((y, q))
    return out


def fetch_funds(api_key: str, funds: list[dict], year: int, quarter: int, *, force: bool = False, trail_quarters: int = 4) -> None:
    qs = trailing_quarters(year, quarter, trail_quarters)
    for f in funds:
        cik = f["cik"]
        name = f.get("name", cik)
        counts = []
        for (y, q) in qs:
            b = fmp.holder_extract(api_key, cik, y, q, force=force)
            counts.append(len(b.get("response") or []) if isinstance(b.get("response"), list) else 0)
        perf = fmp.holder_performance_summary(api_key, cik, force=force)
        ind = fmp.holder_industry_breakdown(api_key, cik, year, quarter, force=force)
        n = lambda b: len(b.get("response") or []) if isinstance(b.get("response"), list) else 0
        trail_str = " ".join(f"{y}Q{q}={c}" for (y, q), c in zip(qs, counts))
        print(f"  fund {cik} {name:42s} {trail_str}  perf={n(perf):3d}  industry={n(ind):3d}")


def fetch_tickers(api_key: str, tickers: list[str], year: int, quarter: int, *, max_pages: int = 5, page_limit: int = 100, force: bool = False) -> None:
    for symbol in tickers:
        total = 0
        pages = 0
        for page in range(max_pages):
            b = fmp.extract_analytics_holder(api_key, symbol, year, quarter, page=page, limit=page_limit, force=force)
            rows = b.get("response") or []
            if not rows:
                break
            total += len(rows)
            pages += 1
            if len(rows) < page_limit:
                break
        pos = fmp.symbol_positions_summary(api_key, symbol, year, quarter, force=force)
        pos_status = (pos.get("_meta") or {}).get("status", "?")
        print(f"  ticker {symbol:6s} analytics_rows={total:4d} pages={pages}  positions={pos_status}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quarter", help="e.g. 2024Q4; defaults to latest from FMP")
    ap.add_argument("--funds-only", action="store_true")
    ap.add_argument("--tickers-only", action="store_true")
    ap.add_argument("--force", action="store_true", help="bypass cache")
    args = ap.parse_args()

    api_key = fmp.load_api_key()
    quarter_label = args.quarter or fmp.discover_latest_quarter(api_key)
    year, quarter = fmp.parse_quarter(quarter_label)
    print(f"Fetching for {quarter_label} (year={year}, quarter={quarter})")

    if not args.tickers_only:
        funds = load_funds()
        print(f"Funds: {len(funds)}")
        fetch_funds(api_key, funds, year, quarter, force=args.force)

    if not args.funds_only:
        tickers = load_watchlist()
        print(f"Watchlist: {len(tickers)} tickers")
        fetch_tickers(api_key, tickers, year, quarter, force=args.force)

    print(f"Done. Cache root: {PROJECT_ROOT / 'cache' / 'fmp'}")


if __name__ == "__main__":
    sys.exit(main() or 0)
