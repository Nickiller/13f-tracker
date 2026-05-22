#!/usr/bin/env python3
"""Render output/report_data.json + output/narrative.json into a single HTML file."""
from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup, escape


def md_inline(text: str | None) -> str:
    """Render a single line of restricted markdown: **bold** and *em*.

    Escapes everything else. Returns a Markup string safe to drop inline.
    """
    if not text:
        return ""
    escaped = str(escape(text))
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", escaped)
    return Markup(escaped)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def render(report_path: Path, narrative_path: Path, out_path: Path) -> Path:
    data = json.loads(report_path.read_text())
    if narrative_path.exists():
        narrative = json.loads(narrative_path.read_text())
    else:
        narrative = {"quarter_themes": "", "fund_takes": {}, "ticker_takes": {}}

    env = Environment(
        loader=FileSystemLoader(str(PROJECT_ROOT / "templates")),
        autoescape=select_autoescape(["html"]),
    )
    env.filters["md_inline"] = md_inline
    tmpl = env.get_template("report.html.j2")
    html = tmpl.render(data=data, narrative=narrative)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html)
    # Also write to repo root index.html so GitHub Pages serves the latest by
    # default at https://<user>.github.io/<repo>/ (no path needed).
    (PROJECT_ROOT / "index.html").write_text(html)
    return out_path


def default_out_path(data: dict) -> Path:
    quarter = data.get("quarter", "unknown").lower()
    stamp = date.today().strftime("%Y%m%d")
    return PROJECT_ROOT / "output" / f"13F_{quarter}_{stamp}.html"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", default=str(PROJECT_ROOT / "output" / "report_data.json"))
    ap.add_argument("--narrative", default=str(PROJECT_ROOT / "output" / "narrative.json"))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    report_path = Path(args.report)
    narrative_path = Path(args.narrative)
    data = json.loads(report_path.read_text())
    out_path = Path(args.out) if args.out else default_out_path(data)
    p = render(report_path, narrative_path, out_path)
    print(f"Wrote {p}  ({p.stat().st_size:,}B)")


if __name__ == "__main__":
    main()
