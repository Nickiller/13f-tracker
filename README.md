# 13F Tech-Fund Movement Tracker

Pulls 13F filings via Financial Modeling Prep, aggregates fund-level moves and per-ticker leaderboards for a curated set of tech-tilted institutional managers, and renders a single-file HTML report. The prose-narration step runs inside Claude Code (slash command), not via the Anthropic API.

## Setup

API key is reused from `../wiki-earnings-review/config.local.json` (`fmp_api_key`). No additional setup required.

## Usage

```bash
# Stage 1+2: fetch + aggregate (Python only)
uv run scripts/run.py --quarter 2024Q4

# Stage 3: narrate (interactive Claude Code)
# In Claude Code, with cwd = 13F_test:
/narrate-13f

# Stage 4: render HTML
uv run scripts/run.py --render-only --quarter 2024Q4
```

Auto-discover latest quarter: omit `--quarter`.

Dev iteration on the HTML template without LLM narrative:
```bash
uv run scripts/run.py --quarter 2024Q4 --skip-narrative
```

## Files

- `config/funds.yaml` — curated CIKs (edit to add/remove funds)
- `config/watchlist.yaml` — tech tickers driving the per-stock leaderboards
- `scripts/fmp_client.py` — FMP HTTP wrapper + disk cache
- `scripts/fetch_13f.py` — pull all raw JSON for a quarter
- `scripts/build_report.py` — pure-Python aggregation → `output/report_data.json`
- `scripts/render_html.py` — Jinja2 template → `output/13F_<quarter>_<YYYYMMDD>.html`
- `scripts/run.py` — orchestrator
- `.claude/commands/narrate-13f.md` — slash command that writes `output/narrative.json`
- `.claude/commands/narrate-13f-review.md` — slash command that audits the narrative
- `cache/fmp/` — SHA-hashed JSON cache (safe to delete to force re-fetch)
- `output/` — generated reports

## Code-vs-LLM split

Code owns all data work: fetching, pagination, retries, ranking, breadth math, consensus tagging. The LLM (Claude Code session) only writes prose — three sections: quarter themes, per-fund commentary, per-ticker commentary. See `.claude/commands/narrate-13f.md` for the verbatim prompt and hard rules (no inventing numbers, no re-deriving rankings).
