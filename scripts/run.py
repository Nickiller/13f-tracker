#!/usr/bin/env python3
"""End-to-end orchestrator for the 13F report.

Stages 1+2 (Python): fetch FMP data, build report_data.json.
Stage 3 (Claude Code, interactive): user runs /narrate-13f to write narrative.json.
Stage 4 (Python): render HTML from report_data.json + narrative.json.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import fmp_client as fmp

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run(cmd: list[str]) -> None:
    print(f"\n$ {' '.join(cmd)}")
    subprocess.run(cmd, check=True, cwd=PROJECT_ROOT)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quarter", help="e.g. 2024Q4; defaults to latest from FMP")
    ap.add_argument("--force", action="store_true", help="bypass FMP cache")
    ap.add_argument("--render-only", action="store_true", help="skip fetch+build, just render HTML")
    ap.add_argument("--skip-narrative", action="store_true", help="render with empty narrative (for template iteration)")
    args = ap.parse_args()

    api_key = fmp.load_api_key()
    quarter = args.quarter or fmp.discover_latest_quarter(api_key)
    print(f"Quarter: {quarter}")

    if not args.render_only:
        fetch_cmd = ["uv", "run", "--with", "pyyaml", "scripts/fetch_13f.py", "--quarter", quarter]
        if args.force:
            fetch_cmd.append("--force")
        run(fetch_cmd)
        run(["uv", "run", "--with", "pyyaml", "scripts/build_report.py", quarter])

        narrative_path = PROJECT_ROOT / "output" / "narrative.json"
        if not narrative_path.exists() and not args.skip_narrative:
            print()
            print("=" * 72)
            print("  Next step: in Claude Code with cwd = 13F_test, run:")
            print()
            print("      /narrate-13f")
            print()
            print("  Then re-run this script with --render-only to produce the HTML.")
            print("=" * 72)
            return

    run(["uv", "run", "--with", "jinja2", "scripts/render_html.py"])


if __name__ == "__main__":
    sys.exit(main() or 0)
