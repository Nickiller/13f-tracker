#!/usr/bin/env python3
"""Thin FMP wrapper for 13F endpoints with SHA-hashed disk cache.

Modeled on wiki-earnings-review/scripts/fetch_fmp.py — same {_meta, response}
bundle shape, same cache_hit/status/fetched_at metadata.
"""
from __future__ import annotations

import hashlib
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parent
DEFAULT_CONFIG = WORKSPACE_ROOT / "wiki-earnings-review" / "config.local.json"
FMP_BASE = "https://financialmodelingprep.com/stable"


def utcnow_iso() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def load_api_key(config_path: Path | None = None) -> str:
    path = config_path or DEFAULT_CONFIG
    cfg = json.loads(path.read_text())
    key = cfg.get("fmp_api_key")
    if not key:
        raise RuntimeError(f"fmp_api_key missing from {path}")
    return key


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def _cache_path(group: str, dataset: str, token: str) -> Path:
    return PROJECT_ROOT / "cache" / "fmp" / slugify(group) / slugify(dataset) / f"{token}.json"


def _token_for(query: dict[str, Any] | None, explicit: str | None) -> str:
    if explicit:
        return slugify(explicit)
    payload = json.dumps(query or {}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def _classify(bundle: dict[str, Any]) -> str:
    if (bundle.get("_meta") or {}).get("error"):
        return "error"
    resp = bundle.get("response")
    if isinstance(resp, list):
        return "ok" if resp else "empty"
    if isinstance(resp, dict):
        return "ok" if resp else "empty"
    return "empty"


def _http_get_json(url: str, *, timeout: int = 30) -> Any:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch(
    api_key: str,
    group: str,
    dataset: str,
    endpoint: str,
    *,
    query: dict[str, Any] | None = None,
    token: str | None = None,
    force: bool = False,
) -> dict[str, Any]:
    """Fetch one endpoint with disk cache.

    `group` is the cache root subdir (e.g. CIK or symbol). `dataset` names the
    endpoint family (e.g. "extract", "holder-perf"). `token` is the per-query
    cache key — defaults to a hash of the query dict.
    """
    cache_token = _token_for(query, token)
    path = _cache_path(group, dataset, cache_token)
    if path.exists() and not force:
        try:
            cached = json.loads(path.read_text())
            status = _classify(cached)
            if status in {"ok", "empty"}:
                cached.setdefault("_meta", {})
                cached["_meta"]["cache_hit"] = True
                cached["_meta"]["status"] = status
                return cached
        except Exception:
            pass

    full_query = dict(query or {})
    full_query["apikey"] = api_key
    url = f"{FMP_BASE}{endpoint}?{urllib.parse.urlencode(full_query)}"
    meta: dict[str, Any] = {
        "group": group,
        "dataset": dataset,
        "query": {k: v for k, v in (query or {}).items()},
        "endpoint": endpoint,
        "fetched_at": utcnow_iso(),
        "cache_hit": False,
        "cache_path": str(path),
    }
    try:
        response = _http_get_json(url)
        bundle = {"_meta": meta, "response": response}
    except urllib.error.HTTPError as exc:
        meta["error"] = f"HTTP {exc.code}: {exc.reason}"
        bundle = {"_meta": meta, "response": []}
    except Exception as exc:
        meta["error"] = str(exc)
        bundle = {"_meta": meta, "response": []}

    bundle["_meta"]["status"] = _classify(bundle)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(bundle, indent=2, ensure_ascii=False))
    return bundle


# ---------- Endpoint wrappers ----------

def latest_filings(api_key: str, *, page: int = 0, limit: int = 200, force: bool = False) -> dict[str, Any]:
    return fetch(
        api_key, "_global", "latest", "/institutional-ownership/latest",
        query={"page": page, "limit": limit},
        token=f"p{page}_l{limit}",
        force=force,
    )


def discover_latest_quarter(api_key: str, *, force: bool = False) -> str:
    """Discover the most recent reported quarter from the `latest` feed.

    Returns a label like '2024Q4'.
    """
    bundle = latest_filings(api_key, page=0, limit=50, force=force)
    rows = bundle.get("response") or []
    dates = [r.get("date") for r in rows if r.get("date")]
    if not dates:
        raise RuntimeError("Could not discover latest quarter from FMP")
    latest = max(dates)
    dt = datetime.strptime(latest, "%Y-%m-%d").date()
    q = (dt.month - 1) // 3 + 1
    return f"{dt.year}Q{q}"


def parse_quarter(label: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d{4})Q([1-4])", label.upper().strip())
    if not m:
        raise ValueError(f"Bad quarter label: {label}")
    return int(m.group(1)), int(m.group(2))


def holder_extract(api_key: str, cik: str, year: int, quarter: int, *, force: bool = False) -> dict[str, Any]:
    return fetch(
        api_key, cik, "extract", "/institutional-ownership/extract",
        query={"cik": cik, "year": year, "quarter": quarter},
        token=f"{year}Q{quarter}",
        force=force,
    )


def holder_performance_summary(api_key: str, cik: str, *, force: bool = False) -> dict[str, Any]:
    return fetch(
        api_key, cik, "holder-perf", "/institutional-ownership/holder-performance-summary",
        query={"cik": cik},
        token="all",
        force=force,
    )


def holder_industry_breakdown(api_key: str, cik: str, year: int, quarter: int, *, force: bool = False) -> dict[str, Any]:
    return fetch(
        api_key, cik, "holder-industry", "/institutional-ownership/holder-industry-breakdown",
        query={"cik": cik, "year": year, "quarter": quarter},
        token=f"{year}Q{quarter}",
        force=force,
    )


def extract_analytics_holder(
    api_key: str,
    symbol: str,
    year: int,
    quarter: int,
    *,
    page: int = 0,
    limit: int = 100,
    force: bool = False,
) -> dict[str, Any]:
    return fetch(
        api_key, symbol, "extract-analytics", "/institutional-ownership/extract-analytics/holder",
        query={"symbol": symbol, "year": year, "quarter": quarter, "page": page, "limit": limit},
        token=f"{year}Q{quarter}_p{page}_l{limit}",
        force=force,
    )


def profile(api_key: str, symbol: str, *, force: bool = False) -> dict[str, Any]:
    return fetch(
        api_key, symbol, "profile", "/profile",
        query={"symbol": symbol},
        token="profile",
        force=force,
    )


def symbol_positions_summary(api_key: str, symbol: str, year: int, quarter: int, *, force: bool = False) -> dict[str, Any]:
    return fetch(
        api_key, symbol, "positions-summary", "/institutional-ownership/symbol-positions-summary",
        query={"symbol": symbol, "year": year, "quarter": quarter},
        token=f"{year}Q{quarter}",
        force=force,
    )
