#!/usr/bin/env python3
"""Aggregate cached FMP JSON into output/report_data.json.

All ranking, breadth, consensus tagging, and sector rotation happens here in
deterministic code. The LLM narration step never sees raw FMP rows.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import yaml

import fmp_client as fmp

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_funds() -> list[dict]:
    return yaml.safe_load((PROJECT_ROOT / "config" / "funds.yaml").read_text())["funds"]


def load_watchlist() -> list[str]:
    return [t.upper() for t in yaml.safe_load((PROJECT_ROOT / "config" / "watchlist.yaml").read_text())["tickers"]]


def load_tech_industries() -> set[str]:
    path = PROJECT_ROOT / "config" / "tech_sectors.yaml"
    if not path.exists():
        return set()  # no filter applied
    return set(yaml.safe_load(path.read_text()).get("tech_industries", []))


def load_cached(cik_or_symbol: str, dataset: str, token: str) -> dict | None:
    path = PROJECT_ROOT / "cache" / "fmp" / fmp.slugify(cik_or_symbol) / fmp.slugify(dataset) / f"{fmp.slugify(token)}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text())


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


def safe_pct(numerator: float | None, denominator: float | None) -> float | None:
    if numerator is None or denominator is None or denominator == 0:
        return None
    return (numerator / denominator) * 100.0


def _date_to_quarter_label(d: str | None) -> str | None:
    if not d:
        return None
    try:
        y, m, _ = d.split("-")
        return f"{y}Q{(int(m) - 1) // 3 + 1}"
    except Exception:
        return None


def fund_summary(fund_cfg: dict, year: int, quarter: int) -> dict | None:
    cik = fund_cfg["cik"]
    label_q = f"{year}Q{quarter}"
    py, pq = prev_quarter(year, quarter)
    label_pq = f"{py}Q{pq}"

    ext = load_cached(cik, "extract", label_q) or {}
    ext_prev = load_cached(cik, "extract", label_pq) or {}
    perf = load_cached(cik, "holder-perf", "all") or {}
    ind = load_cached(cik, "holder-industry", label_q) or {}

    holdings = ext.get("response") or []
    prev_holdings = ext_prev.get("response") or []
    perf_rows = perf.get("response") or []
    industry_rows = ind.get("response") or []

    if not holdings:
        return None

    total_value = sum(h.get("value") or 0 for h in holdings)
    prev_total = sum(h.get("value") or 0 for h in prev_holdings)
    prev_by_symbol = {h.get("symbol"): h for h in prev_holdings if h.get("symbol")}

    enriched = []
    for h in holdings:
        symbol = h.get("symbol")
        if not symbol:
            continue
        value = h.get("value") or 0
        shares = h.get("shares") or 0
        prev = prev_by_symbol.get(symbol) or {}
        prev_shares = prev.get("shares") or 0
        prev_value = prev.get("value") or 0
        weight = (value / total_value * 100) if total_value else 0
        prev_weight = (prev_value / prev_total * 100) if prev_total else 0
        enriched.append({
            "symbol": symbol,
            "name": h.get("nameOfIssuer"),
            "shares": shares,
            "prev_shares": prev_shares,
            "value": value,
            "prev_value": prev_value,
            "weight": round(weight, 3),
            "prev_weight": round(prev_weight, 3),
            "weight_chg": round(weight - prev_weight, 3),
            "shares_chg": shares - prev_shares,
            "shares_chg_pct": round(safe_pct(shares - prev_shares, prev_shares), 2) if prev_shares else None,
            "is_new": prev_shares == 0 and shares > 0,
            "is_sold_out": False,  # filled in from prev_holdings below
            "put_call": h.get("putCallShare") or "",
        })
    # sold-out positions: present last quarter, gone this quarter
    current_symbols = {e["symbol"] for e in enriched}
    sold_outs = []
    for ph in prev_holdings:
        sym = ph.get("symbol")
        if sym and sym not in current_symbols:
            sold_outs.append({
                "symbol": sym,
                "name": ph.get("nameOfIssuer"),
                "shares": 0,
                "prev_shares": ph.get("shares") or 0,
                "value": 0,
                "prev_value": ph.get("value") or 0,
                "weight": 0.0,
                "prev_weight": round((ph.get("value") or 0) / prev_total * 100, 3) if prev_total else 0,
                "weight_chg": round(-((ph.get("value") or 0) / prev_total * 100), 3) if prev_total else 0,
                "shares_chg": -(ph.get("shares") or 0),
                "shares_chg_pct": -100.0,
                "is_new": False,
                "is_sold_out": True,
                "put_call": ph.get("putCallShare") or "",
            })

    top_holdings = sorted(enriched, key=lambda x: -x["weight"])[:10]
    biggest_buys = [e for e in enriched if e["weight_chg"] > 0]
    biggest_buys.sort(key=lambda x: -x["weight_chg"])
    biggest_buys = biggest_buys[:5]
    biggest_sells = [e for e in enriched if e["weight_chg"] < 0]
    biggest_sells.sort(key=lambda x: x["weight_chg"])
    biggest_sells = biggest_sells[:5]
    new_positions = [e for e in enriched if e["is_new"]]
    new_positions.sort(key=lambda x: -x["weight"])

    # Fund-level performance row for this quarter
    target_date = f"{year}-{quarter*3:02d}-" + ("31" if quarter in (1,4) else ("30" if quarter==2 else "30"))
    # FMP uses YYYY-MM-DD with month-end; quarter-end months are 3, 6, 9, 12
    quarter_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[quarter]
    target_date = f"{year}-{quarter_end}"
    perf_row = next((p for p in perf_rows if p.get("date") == target_date), None)
    if perf_row is None and perf_rows:
        perf_row = max(perf_rows, key=lambda p: p.get("date", ""))

    # Last 4 quarters of fund-level metrics (most recent first → reversed at end)
    perf_trail = sorted(perf_rows, key=lambda p: p.get("date", ""), reverse=True)[:4]
    perf_trail = list(reversed([
        {
            "date": p.get("date"),
            "quarter_label": _date_to_quarter_label(p.get("date")),
            "aum": p.get("marketValue"),
            "aum_qoq_pct": p.get("changeInMarketValuePercentage"),
            "portfolio_size": p.get("portfolioSize"),
            "securities_added": p.get("securitiesAdded"),
            "securities_removed": p.get("securitiesRemoved"),
            "turnover": p.get("turnover"),
            "perf_pct": p.get("performancePercentage"),
            "perf_vs_sp500_pct": p.get("performanceRelativeToSP500Percentage"),
        }
        for p in perf_trail
    ]))

    # Sector shifts: sort by abs change-in-weight
    sector_shifts = []
    for s in industry_rows:
        sector_shifts.append({
            "industry": s.get("industryTitle"),
            "weight": s.get("weight"),
            "prev_weight": s.get("lastWeight"),
            "weight_chg": s.get("changeInWeight"),
            "weight_chg_pct": s.get("changeInWeightPercentage"),
        })
    sector_shifts.sort(key=lambda x: -abs(x.get("weight_chg") or 0))

    return {
        "cik": cik,
        "name": (perf_row or {}).get("investorName") or fund_cfg.get("name") or cik,
        "config_name": fund_cfg.get("name"),
        "quarter": label_q,
        "aum": total_value,
        "prev_aum": prev_total,
        "qoq_aum_pct": round(safe_pct(total_value - prev_total, prev_total) or 0, 2),
        "portfolio_size": len(holdings),
        "prev_portfolio_size": len(prev_holdings),
        "securities_added": (perf_row or {}).get("securitiesAdded"),
        "securities_removed": (perf_row or {}).get("securitiesRemoved"),
        "turnover": (perf_row or {}).get("turnover"),
        "avg_holding_period_q": (perf_row or {}).get("averageHoldingPeriod"),
        "performance_pct": (perf_row or {}).get("performancePercentage"),
        "performance_vs_sp500_pct": (perf_row or {}).get("performanceRelativeToSP500Percentage"),
        "performance_1y_vs_sp500_pct": (perf_row or {}).get("performance1yearRelativeToSP500Percentage"),
        "performance_3y_vs_sp500_pct": (perf_row or {}).get("performance3yearRelativeToSP500Percentage"),
        "perf_trail": perf_trail,
        "top_holdings": top_holdings,
        "biggest_buys": biggest_buys,
        "biggest_sells": biggest_sells,
        "new_positions": new_positions[:10],
        "sold_out": sold_outs[:10],
        "sector_shifts": sector_shifts[:10],
    }


def gather_ticker_analytics(symbol: str, year: int, quarter: int, max_pages: int = 5) -> list[dict]:
    label = f"{year}Q{quarter}"
    rows: list[dict] = []
    for page in range(max_pages):
        token = f"{label}_p{page}_l100"
        b = load_cached(symbol, "extract-analytics", token)
        if not b:
            break
        chunk = b.get("response") or []
        if not chunk:
            break
        rows.extend(chunk)
        if len(chunk) < 100:
            break
    return rows


def ticker_summary(symbol: str, year: int, quarter: int, curated_ciks: set[str]) -> dict | None:
    label_q = f"{year}Q{quarter}"
    analytics = gather_ticker_analytics(symbol, year, quarter)
    pos = load_cached(symbol, "positions-summary", label_q) or {}
    pos_rows = pos.get("response") or []
    pos_row = pos_rows[0] if pos_rows else {}

    if not analytics:
        return None

    # Top buyers/sellers from analytics (sorted by absolute shares change)
    movers = [
        {
            "cik": r.get("cik"),
            "investor": r.get("investorName"),
            "shares": r.get("sharesNumber"),
            "prev_shares": r.get("lastSharesNumber"),
            "shares_chg": r.get("changeInSharesNumber"),
            "shares_chg_pct": r.get("changeInSharesNumberPercentage"),
            "weight": r.get("weight"),
            "weight_chg": r.get("changeInWeight"),
            "market_value": r.get("marketValue"),
            "is_new": r.get("isNew"),
            "is_sold_out": r.get("isSoldOut"),
            "holding_period_q": r.get("holdingPeriod"),
            "avg_price_paid": r.get("avgPricePaid"),
        }
        for r in analytics if r.get("changeInSharesNumber") is not None
    ]
    buyers = sorted([m for m in movers if (m["shares_chg"] or 0) > 0], key=lambda x: -(x["shares_chg"] or 0))[:10]
    sellers = sorted([m for m in movers if (m["shares_chg"] or 0) < 0], key=lambda x: (x["shares_chg"] or 0))[:10]

    # In-universe initiators/exiters: curated funds that flipped is_new or is_sold_out
    in_universe = [r for r in analytics if (r.get("cik") or "").lstrip("0").lstrip() in {c.lstrip("0") for c in curated_ciks} or r.get("cik") in curated_ciks]
    in_universe_initiators = [
        {"cik": r["cik"], "investor": r["investorName"], "shares": r.get("sharesNumber"), "market_value": r.get("marketValue"), "weight": r.get("weight")}
        for r in in_universe if r.get("isNew")
    ]
    in_universe_exiters = [
        {"cik": r["cik"], "investor": r["investorName"], "prev_shares": r.get("lastSharesNumber"), "prev_market_value": r.get("lastMarketValue")}
        for r in in_universe if r.get("isSoldOut")
    ]
    in_universe_moves = [
        {
            "cik": r["cik"], "investor": r["investorName"],
            "shares_chg": r.get("changeInSharesNumber"),
            "shares_chg_pct": r.get("changeInSharesNumberPercentage"),
            "weight": r.get("weight"),
            "weight_chg": r.get("changeInWeight"),
            "is_new": r.get("isNew"),
            "is_sold_out": r.get("isSoldOut"),
        }
        for r in in_universe
    ]

    # Curated breadth + consensus_label
    added = sum(1 for r in in_universe if (r.get("changeInSharesNumber") or 0) > 0 or r.get("isNew"))
    reduced = sum(1 for r in in_universe if (r.get("changeInSharesNumber") or 0) < 0 or r.get("isSoldOut"))
    universe_movers = added + reduced
    if universe_movers == 0:
        consensus_label = "no_change"
    elif added / universe_movers >= 0.7:
        consensus_label = "consensus_buy"
    elif reduced / universe_movers >= 0.7:
        consensus_label = "consensus_sell"
    else:
        consensus_label = "mixed"

    return {
        "symbol": symbol,
        "quarter": label_q,
        "agg": {
            "investors_holding": pos_row.get("investorsHolding"),
            "investors_holding_qoq": pos_row.get("investorsHoldingChange"),
            "new_positions": pos_row.get("newPositions"),
            "closed_positions": pos_row.get("closedPositions"),
            "increased_positions": pos_row.get("increasedPositions"),
            "reduced_positions": pos_row.get("reducedPositions"),
            "total_invested": pos_row.get("totalInvested"),
            "total_invested_chg": pos_row.get("totalInvestedChange"),
            "ownership_percent": pos_row.get("ownershipPercent"),
            "ownership_percent_chg": pos_row.get("ownershipPercentChange"),
            "put_call_ratio": pos_row.get("putCallRatio"),
            "put_call_ratio_chg": pos_row.get("putCallRatioChange"),
        },
        "top_buyers": buyers,
        "top_sellers": sellers,
        "curated_universe": {
            "added_count": added,
            "reduced_count": reduced,
            "initiators": in_universe_initiators,
            "exiters": in_universe_exiters,
            "moves": in_universe_moves,
        },
        "consensus_label": consensus_label,
    }


# Industry overrides — FMP's classification doesn't always match how we read
# these names. Keyed by ticker; value wins over FMP /profile.
INDUSTRY_OVERRIDES: dict[str, str] = {
    "APP": "Internet Content & Information",  # AppLovin: mobile ad-tech, not classic SaaS
    "SNOW": "Software - Infrastructure",       # Snowflake: data platform, infra-tier
}

# Symbol aliases — collapse share classes / equivalents into one bucket for the
# cross-fund aggregation. The key is normalized to the value before counting.
SYMBOL_ALIASES: dict[str, str] = {
    "GOOG": "GOOGL",  # Alphabet Class C → Class A (treat as one company)
}


def lookup_industry_via_profile(symbol: str, api_key: str) -> str | None:
    """Pull sector/industry from FMP /profile. Cached on disk via fmp_client."""
    if symbol in INDUSTRY_OVERRIDES:
        return INDUSTRY_OVERRIDES[symbol]
    try:
        b = fmp.profile(api_key, symbol)
        rows = b.get("response") or []
        if rows:
            row = rows[0]
            ind = row.get("industry") or row.get("sector")
            return ind
    except Exception:
        pass
    return None


def build_cross_fund_signals(funds_out: list[dict], watchlist: list[str], api_key: str | None = None) -> dict:
    """Aggregate per-symbol activity across all curated funds.

    Surfaces symbols where 2+ funds took meaningful action (top holding /
    biggest buy / biggest sell / new / sold-out). Groups by industry to form
    cross-fund themes. Excludes symbols already in the watchlist from the
    auto-ticker list.
    """
    watchlist_set = {s.upper() for s in watchlist}
    industry_lookup: dict[str, str] = {}
    # All industry data is sourced from FMP /profile (cached). Consistent
    # category labels across watchlist + auto-tickers (avoids SIC vs GICS mix).

    by_symbol: dict[str, dict] = {}

    def slot(sym: str, name: str | None) -> dict:
        sym = (sym or "").upper()
        sym = SYMBOL_ALIASES.get(sym, sym)
        if not sym:
            return {}
        d = by_symbol.setdefault(sym, {
            "symbol": sym, "name": name or sym,
            "actions": [],
        })
        if name and (not d.get("name") or d["name"] == sym):
            d["name"] = name
        return d

    for f in funds_out:
        fname = f["name"]
        fcik = f["cik"]

        def push(holding: dict, role: str) -> None:
            sym = holding.get("symbol")
            if not sym:
                return
            entry = slot(sym, holding.get("name"))
            entry["actions"].append({
                "fund_cik": fcik,
                "fund_name": fname,
                "role": role,
                "weight": holding.get("weight"),
                "weight_chg": holding.get("weight_chg"),
                "shares_chg": holding.get("shares_chg"),
                "is_new": holding.get("is_new"),
                "is_sold_out": holding.get("is_sold_out"),
            })

        for h in f.get("top_holdings", [])[:10]:
            push(h, "top_holding")
        for h in f.get("biggest_buys", []):
            push(h, "biggest_buy")
        for h in f.get("biggest_sells", []):
            push(h, "biggest_sell")
        for h in f.get("new_positions", []):
            push(h, "new_position")
        for h in f.get("sold_out", []):
            push(h, "sold_out")

    # Score each symbol; deduplicate per fund (one role per fund counts once).
    auto_rows: list[dict] = []
    for sym, payload in by_symbol.items():
        # Per-fund consolidation
        per_fund: dict[str, dict] = {}
        for a in payload["actions"]:
            cik = a["fund_cik"]
            entry = per_fund.setdefault(cik, {
                "fund_cik": cik,
                "fund_name": a["fund_name"],
                "weight": a.get("weight"),
                "weight_chg": a.get("weight_chg"),
                "shares_chg": a.get("shares_chg"),
                "is_new": False,
                "is_sold_out": False,
                "roles": set(),
            })
            entry["roles"].add(a["role"])
            if a.get("is_new"):
                entry["is_new"] = True
            if a.get("is_sold_out"):
                entry["is_sold_out"] = True
            # Prefer non-null weight info
            if entry.get("weight") is None and a.get("weight") is not None:
                entry["weight"] = a["weight"]
            if entry.get("weight_chg") is None and a.get("weight_chg") is not None:
                entry["weight_chg"] = a["weight_chg"]

        # Skip symbols with <2 fund actions overall (signal threshold).
        # Watchlist names always pass — they're curated and must surface.
        if len(per_fund) < 2 and sym not in watchlist_set:
            continue

        adds = [e for e in per_fund.values() if (e.get("weight_chg") or 0) > 0 or e.get("is_new")]
        reduces = [e for e in per_fund.values() if (e.get("weight_chg") or 0) < 0 or e.get("is_sold_out")]
        new_initiators = [e for e in per_fund.values() if e["is_new"]]
        exiters = [e for e in per_fund.values() if e["is_sold_out"]]

        net_weight_chg = sum(e.get("weight_chg") or 0 for e in per_fund.values())
        total_abs_weight = sum(abs(e.get("weight_chg") or 0) for e in per_fund.values())

        # Signal strength: # of distinct funds + 0.5*(new+exit specials) + magnitude bump
        signal = len(per_fund) + 0.5 * (len(new_initiators) + len(exiters)) + min(total_abs_weight / 5.0, 5)

        # Direction tag (matches per-ticker consensus_label semantics)
        movers = len(adds) + len(reduces)
        if movers == 0:
            label = "no_change"
        elif len(adds) / movers >= 0.7:
            label = "consensus_buy"
        elif len(reduces) / movers >= 0.7:
            label = "consensus_sell"
        else:
            label = "mixed"

        industry = industry_lookup.get(sym)
        if not industry and api_key:
            industry = lookup_industry_via_profile(sym, api_key)
            if industry:
                industry_lookup[sym] = industry
        auto_rows.append({
            "symbol": sym,
            "name": payload["name"],
            "industry": industry,
            "in_watchlist": sym in watchlist_set,
            "fund_count": len(per_fund),
            "added_count": len(adds),
            "reduced_count": len(reduces),
            "new_count": len(new_initiators),
            "exit_count": len(exiters),
            "net_weight_chg": round(net_weight_chg, 2),
            "total_abs_weight": round(total_abs_weight, 2),
            "consensus_label": label,
            "signal_strength": round(signal, 2),
            "funds": [
                {
                    "fund_cik": e["fund_cik"],
                    "fund_name": e["fund_name"],
                    "weight": round(e["weight"], 2) if e.get("weight") is not None else None,
                    "weight_chg": round(e["weight_chg"], 2) if e.get("weight_chg") is not None else None,
                    "shares_chg": e.get("shares_chg"),
                    "is_new": e["is_new"],
                    "is_sold_out": e["is_sold_out"],
                    "roles": sorted(list(e["roles"])),
                }
                for e in sorted(per_fund.values(), key=lambda x: -(abs(x.get("weight_chg") or 0)))
            ],
        })

    # Cluster into themes by industry
    themes_by_industry: dict[str, dict] = {}
    for row in auto_rows:
        ind = row.get("industry") or "UNCATEGORIZED"
        bucket = themes_by_industry.setdefault(ind, {
            "industry": ind,
            "tickers": [],
            "fund_count_distinct": set(),
            "added_count": 0,
            "reduced_count": 0,
            "new_count": 0,
            "exit_count": 0,
            "net_weight_chg": 0.0,
            "total_abs_weight": 0.0,
        })
        bucket["tickers"].append({
            "symbol": row["symbol"],
            "name": row["name"],
            "in_watchlist": row["in_watchlist"],
            "fund_count": row["fund_count"],
            "added_count": row["added_count"],
            "reduced_count": row["reduced_count"],
            "consensus_label": row["consensus_label"],
            "net_weight_chg": row["net_weight_chg"],
            "signal_strength": row["signal_strength"],
        })
        for f in row["funds"]:
            bucket["fund_count_distinct"].add(f["fund_cik"])
        bucket["added_count"] += row["added_count"]
        bucket["reduced_count"] += row["reduced_count"]
        bucket["new_count"] += row["new_count"]
        bucket["exit_count"] += row["exit_count"]
        bucket["net_weight_chg"] += row["net_weight_chg"]
        bucket["total_abs_weight"] += row["total_abs_weight"]

    themes_out = []
    for ind, b in themes_by_industry.items():
        # Filter out trivial themes (single ticker or single fund)
        if len(b["tickers"]) < 2 and len(b["fund_count_distinct"]) < 2:
            continue
        themes_out.append({
            "industry": b["industry"],
            "tickers": sorted(b["tickers"], key=lambda x: -x["signal_strength"]),
            "fund_count": len(b["fund_count_distinct"]),
            "added_count": b["added_count"],
            "reduced_count": b["reduced_count"],
            "new_count": b["new_count"],
            "exit_count": b["exit_count"],
            "net_weight_chg": round(b["net_weight_chg"], 2),
            "total_abs_weight": round(b["total_abs_weight"], 2),
        })
    themes_out.sort(key=lambda t: -t["total_abs_weight"])

    # Cross-fund tickers list — top by signal_strength, watchlist names included.
    auto_tickers = list(auto_rows)
    auto_tickers.sort(key=lambda r: -r["signal_strength"])
    auto_tickers = auto_tickers[:40]

    # Tech filter — if a tech allowlist is configured, drop non-tech entries.
    # Watchlist names are exempt: they're curated and always surface.
    tech_industries = load_tech_industries()
    if tech_industries:
        themes_out = [t for t in themes_out if t["industry"] in tech_industries]
        auto_tickers = [t for t in auto_tickers if t["in_watchlist"] or (t.get("industry") or "") in tech_industries]

    # Group auto-tickers by industry, ordered by total signal_strength in the bucket.
    auto_by_industry: dict[str, list[dict]] = {}
    for t in auto_tickers:
        ind = t.get("industry") or "Uncategorized"
        auto_by_industry.setdefault(ind, []).append(t)
    auto_groups = [
        {
            "industry": ind,
            "tickers": tickers,
            "total_signal": sum(t["signal_strength"] for t in tickers),
            "net_weight_chg": round(sum(t["net_weight_chg"] for t in tickers), 2),
        }
        for ind, tickers in auto_by_industry.items()
    ]
    auto_groups.sort(key=lambda g: -g["total_signal"])

    return {
        "auto_tickers": auto_tickers,
        "auto_groups": auto_groups,
        "themes": themes_out[:12],
    }


def build_4q_trail(funds_cfg: list[dict], symbols: list[str], year: int, quarter: int) -> dict[str, list[dict]]:
    """Per ticker → list of curated-fund 4Q trails.

    For each input symbol, return the per-fund (shares, weight, weight_chg)
    trajectory across the last 4 quarters. Only includes curated funds that
    held the position in at least one of those quarters. Quarters where the
    fund did not hold the ticker are recorded with shares=0/weight=0 so the
    trail stays aligned across funds.

    Output shape:
      { "NVDA": [ {fund_cik, fund_name, latest_weight, quarters: [...]}, ... ] }
    Trail in `quarters` is oldest → newest (4 entries).
    """
    target_syms = {s.upper() for s in symbols}
    quarters_old_to_new = list(reversed(trailing_quarters(year, quarter, 4)))

    fund_q_holdings: dict[str, dict[tuple[int, int], dict]] = {}
    for fc in funds_cfg:
        cik = fc["cik"]
        per_q: dict[tuple[int, int], dict] = {}
        for (y, q) in quarters_old_to_new:
            ext = load_cached(cik, "extract", f"{y}Q{q}") or {}
            rows = ext.get("response") or []
            total = sum(r.get("value") or 0 for r in rows)
            by_sym: dict[str, dict] = {}
            for r in rows:
                sym = (r.get("symbol") or "").upper()
                if not sym:
                    continue
                sym = SYMBOL_ALIASES.get(sym, sym)
                existing = by_sym.get(sym)
                if existing:
                    existing["shares"] = (existing.get("shares") or 0) + (r.get("shares") or 0)
                    existing["value"] = (existing.get("value") or 0) + (r.get("value") or 0)
                else:
                    by_sym[sym] = {
                        "shares": r.get("shares") or 0,
                        "value": r.get("value") or 0,
                    }
            per_q[(y, q)] = {"total": total, "by_symbol": by_sym}
        fund_q_holdings[cik] = per_q

    result: dict[str, list[dict]] = {}
    fund_name_by_cik = {fc["cik"]: fc.get("name", fc["cik"]) for fc in funds_cfg}

    for symbol in target_syms:
        trails = []
        for fc in funds_cfg:
            cik = fc["cik"]
            per_q = fund_q_holdings.get(cik, {})
            trail_qs = []
            prev_weight = None
            prev_shares = 0
            ever_held = False
            for (y, q) in quarters_old_to_new:
                snap = per_q.get((y, q)) or {"total": 0, "by_symbol": {}}
                row = snap["by_symbol"].get(symbol)
                shares = (row or {}).get("shares") or 0
                value = (row or {}).get("value") or 0
                total = snap["total"]
                weight = (value / total * 100) if total else 0.0
                if shares > 0:
                    ever_held = True
                weight_chg = None if prev_weight is None else weight - prev_weight
                shares_chg = None if prev_weight is None else shares - prev_shares
                trail_qs.append({
                    "quarter_label": f"{y}Q{q}",
                    "shares": shares,
                    "value": value,
                    "weight": round(weight, 3),
                    "weight_chg": round(weight_chg, 3) if weight_chg is not None else None,
                    "shares_chg": shares_chg,
                    "is_new": (prev_weight is not None and prev_shares == 0 and shares > 0),
                    "is_sold_out": (prev_weight is not None and prev_shares > 0 and shares == 0),
                })
                prev_weight = weight
                prev_shares = shares
            if not ever_held:
                continue
            trails.append({
                "fund_cik": cik,
                "fund_name": fund_name_by_cik.get(cik, cik),
                "quarters": trail_qs,
                "latest_weight": trail_qs[-1]["weight"],
                "latest_shares": trail_qs[-1]["shares"],
            })
        trails.sort(key=lambda t: (-t["latest_weight"], -t["latest_shares"]))
        if trails:
            result[symbol] = trails
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("quarter", help="e.g. 2024Q4")
    ap.add_argument("--out", default=str(PROJECT_ROOT / "output" / "report_data.json"))
    args = ap.parse_args()

    year, q = fmp.parse_quarter(args.quarter)
    funds_cfg = load_funds()
    watchlist = load_watchlist()
    curated_ciks = {f["cik"] for f in funds_cfg}

    funds_out = []
    for fc in funds_cfg:
        s = fund_summary(fc, year, q)
        if s is not None:
            funds_out.append(s)
        else:
            print(f"  skip fund {fc['cik']} ({fc.get('name')}) — no holdings cached", file=sys.stderr)

    tickers_out = []
    for sym in watchlist:
        s = ticker_summary(sym, year, q, curated_ciks)
        if s is not None:
            tickers_out.append(s)
        else:
            print(f"  skip ticker {sym} — no analytics cached", file=sys.stderr)

    cross = build_cross_fund_signals(funds_out, watchlist, api_key=fmp.load_api_key())
    # Compute 4Q trails for watchlist + every auto-detected ticker, so each
    # card can show the per-fund weight trajectory across 2025Q2 → 2026Q1.
    trail_symbols = list({s.upper() for s in watchlist} | {t["symbol"] for t in cross["auto_tickers"]})
    all_4q = build_4q_trail(funds_cfg, trail_symbols, year, q)
    watchlist_4q = {s.upper(): all_4q[s.upper()] for s in watchlist if s.upper() in all_4q}

    # Ensure every watchlist ticker has a card in auto_tickers/auto_groups —
    # even if no curated fund flagged it as a top-10 / top-5 move. Synthesize
    # the per-fund snapshot from the 4Q trail (most recent quarter + Δw vs prior).
    api_key_for_industry = None
    try:
        api_key_for_industry = fmp.load_api_key()
    except Exception:
        pass
    existing_syms = {t["symbol"] for t in cross["auto_tickers"]}
    skipped_ciks = {fc["cik"] for fc in funds_cfg} - {f["cik"] for f in funds_out}
    for sym in {s.upper() for s in watchlist}:
        if sym in existing_syms:
            continue
        trails = all_4q.get(sym) or []
        if not trails:
            continue
        funds_view = []
        adds = reduced = new_init = exits = 0
        net_w = 0.0
        total_abs_w = 0.0
        for tr in trails:
            if tr["fund_cik"] in skipped_ciks:
                continue  # fund had no current-quarter data (e.g. Vanguard 2026Q1)
            last_q = tr["quarters"][-1]
            prev_q = tr["quarters"][-2] if len(tr["quarters"]) >= 2 else {"shares": 0, "weight": 0}
            if last_q["shares"] == 0 and prev_q["shares"] == 0:
                continue  # fund never held it in current or prior quarter
            wchg = last_q.get("weight_chg") or 0
            schg = last_q["shares"] - (prev_q.get("shares") or 0)
            funds_view.append({
                "fund_cik": tr["fund_cik"],
                "fund_name": tr["fund_name"],
                "weight": round(last_q["weight"], 2),
                "weight_chg": round(wchg, 2),
                "shares_chg": schg,
                "is_new": last_q.get("is_new", False),
                "is_sold_out": last_q.get("is_sold_out", False),
                "roles": [],
            })
            if wchg > 0 or last_q.get("is_new"):
                adds += 1
            elif wchg < 0 or last_q.get("is_sold_out"):
                reduced += 1
            if last_q.get("is_new"):
                new_init += 1
            if last_q.get("is_sold_out"):
                exits += 1
            net_w += wchg
            total_abs_w += abs(wchg)
        if not funds_view:
            continue
        movers = adds + reduced
        if movers == 0:
            label = "no_change"
        elif adds / movers >= 0.7:
            label = "consensus_buy"
        elif reduced / movers >= 0.7:
            label = "consensus_sell"
        else:
            label = "mixed"
        industry = lookup_industry_via_profile(sym, api_key_for_industry) if api_key_for_industry else None
        company_name = sym
        if api_key_for_industry:
            try:
                prof = fmp.profile(api_key_for_industry, sym)
                rows = prof.get("response") or []
                if rows:
                    company_name = rows[0].get("companyName") or rows[0].get("name") or sym
            except Exception:
                pass
        row = {
            "symbol": sym,
            "name": company_name,
            "industry": industry,
            "in_watchlist": True,
            "fund_count": len(funds_view),
            "added_count": adds,
            "reduced_count": reduced,
            "new_count": new_init,
            "exit_count": exits,
            "net_weight_chg": round(net_w, 2),
            "total_abs_weight": round(total_abs_w, 2),
            "consensus_label": label,
            "signal_strength": 0.0,
            "funds": sorted(funds_view, key=lambda x: -abs(x.get("weight_chg") or 0)),
        }
        cross["auto_tickers"].append(row)
        # Slot into auto_groups (find matching industry or create one)
        target = next((g for g in cross["auto_groups"] if g["industry"] == (industry or "Uncategorized")), None)
        if target is None:
            target = {
                "industry": industry or "Uncategorized",
                "tickers": [],
                "total_signal": 0,
                "net_weight_chg": 0.0,
            }
            cross["auto_groups"].append(target)
        target["tickers"].append(row)
        target["net_weight_chg"] = round(target["net_weight_chg"] + row["net_weight_chg"], 2)

    # Split watchlist vs non-watchlist for the two distinct sections.
    watchlist_set = {s.upper() for s in watchlist}
    watchlist_tickers = [t for t in cross["auto_tickers"] if t["symbol"] in watchlist_set]
    # Preserve the order from config/watchlist.yaml
    config_order = {s.upper(): i for i, s in enumerate(watchlist)}
    watchlist_tickers.sort(key=lambda t: config_order.get(t["symbol"], 999))
    non_watchlist_tickers = [t for t in cross["auto_tickers"] if t["symbol"] not in watchlist_set]

    # Filter auto_groups to non-watchlist tickers only; drop empty groups.
    non_watchlist_groups = []
    for g in cross["auto_groups"]:
        tickers = [t for t in g["tickers"] if t["symbol"] not in watchlist_set]
        if not tickers:
            continue
        non_watchlist_groups.append({
            **g,
            "tickers": tickers,
            "net_weight_chg": round(sum(t.get("net_weight_chg") or 0 for t in tickers), 2),
        })

    # 4Q trails for non-watchlist auto tickers.
    auto_4q = {sym: all_4q[sym] for sym in {t["symbol"] for t in non_watchlist_tickers} if sym in all_4q}

    report = {
        "quarter": args.quarter.upper(),
        "generated_at": datetime.utcnow().replace(microsecond=0).isoformat() + "Z",
        "funds": funds_out,
        "watchlist": tickers_out,
        "watchlist_4q": watchlist_4q,
        "watchlist_tickers": watchlist_tickers,
        "auto_tickers": non_watchlist_tickers,
        "auto_groups": non_watchlist_groups,
        "auto_4q": auto_4q,
        "themes": cross["themes"],
        "universe_size": len(funds_cfg),
    }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"Wrote {out_path}  funds={len(funds_out)}  watchlist={len(tickers_out)}  size={out_path.stat().st_size:,}B")


if __name__ == "__main__":
    main()
