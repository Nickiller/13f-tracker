#!/usr/bin/env python3
"""One-off: rewrite ticker_takes + auto_ticker_takes in narrative.json
with concise bullet-driven copy per user request.

Format per ticker (bullet lines that the template renders as a real <ul>):
  - **Trend:** <4Q direction>
  - **Major adds:** <funds with sizing>
  - **Major trims/exits:** <funds>
  - <optional context bullet>
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
narr_path = ROOT / "output" / "narrative.json"
narr = json.loads(narr_path.read_text())

# ---- Watchlist (12) ----
ticker_takes = {
    "MU": (
        "- **Trend:** Fresh 1Q26 buy theme — 4 of 5 holders are brand-new initiations this quarter; no curated fund held a meaningful position before 1Q26.\n"
        "- **Major adds:** Situational Awareness re-initiated big at 7.40% (+7.40pp after a one-quarter exit); Duquesne, Coatue, and Soros each opened starter positions (<0.25%).\n"
        "- **Major trims/exits:** Vanguard fully exited (was 0.41%) — index-level rebalance, not active.\n"
        "- **Takeaway:** Memory exposure restart, narrow but high-conviction at Situational Awareness."
    ),
    "SNDK": (
        "- **Trend:** Clean 2Q build — Whale Rock and Situational Awareness initiated in 4Q25 and added again in 1Q26; SCGE and Duquesne joined this quarter.\n"
        "- **Major adds:** Situational Awareness 8.14% (+3.60pp on top of 4.22pp last Q); Whale Rock 6.56% (+3.52pp); SCGE +1.21pp (new); Duquesne re-initiated at +0.72pp.\n"
        "- **Major trims/exits:** Soros exited a small 0.30% position in 3Q25 and never returned.\n"
        "- **Takeaway:** The cleanest two-quarter momentum trade in the watchlist — concentrated, growing weight."
    ),
    "LITE": (
        "- **Trend:** 1Q26 toe-dip — three small new positions opened this quarter; previous 8.7% position at Situational Awareness fully exited last quarter.\n"
        "- **Major adds:** Tiger Global +0.42pp (new); Light Street +0.38pp (new); Duquesne +0.14pp (new).\n"
        "- **Major trims/exits:** Situational Awareness EXIT (was 8.68% in 4Q25 — biggest single-name capitulation in the watchlist this quarter).\n"
        "- **Takeaway:** No real consensus yet — Situational Awareness's exit dominates the net Δw despite three new buyers."
    ),
    "COHR": (
        "- **Trend:** Whipsaw — Whale Rock built from 1.25% → 3.00% over 4 quarters (with a Q3 dip); Duquesne and Situational Awareness rotated in/out.\n"
        "- **Major adds:** Whale Rock 3.00% (steady core build); Duquesne re-opened at +0.28pp.\n"
        "- **Major trims/exits:** Situational Awareness exited (was 1.61%); Duquesne previously exited a 2.54% position in 3Q25.\n"
        "- **Takeaway:** Only Whale Rock has a structural view; everyone else is trading the name."
    ),
    "NVDA": (
        "- **Trend:** The dominant consensus_buy in the watchlist — 7 funds added, 1 trimmed; concentration accelerating, not breadth.\n"
        "- **Major adds:** Dragoneer 21.66% (+10.89pp), Situational Awareness 11.47% (new), Altimeter 28.57% (+5.89pp — most concentrated in universe), H&H 12.05% (+4.35pp), SCGE 16.03% (+1.91pp), Tiger 9.17% (+2.26pp).\n"
        "- **Major trims/exits:** Coatue −0.49pp to 3.83% (4th straight quarter of trimming — thesis migration to TSM/LRCX); Light Street −0.87pp; Whale Rock cut −0.52pp on top of −4.13pp last Q (now only 2.34%).\n"
        "- **Takeaway:** Top conviction stack is doubling down; Coatue & Whale Rock are the contrarian voices."
    ),
    "AVGO": (
        "- **Trend:** Broad-based consensus_buy — 7 funds added, 2 trimmed; 3 brand-new initiations this quarter.\n"
        "- **Major adds:** Situational Awareness 7.36% (new), Duquesne 1.80% (new), Tiger +1.51pp, SCGE +1.71pp, D1 +1.54pp, Coatue +1.09pp, Light Street +1.02pp, ARK 0.98% (new).\n"
        "- **Major trims/exits:** Whale Rock cut −1.62pp (now 2.94%, down from 6.34% in 2Q25 — multi-quarter trim); Lone Pine exited (was 4.40% in 4Q25).\n"
        "- **Takeaway:** Higher-quality, less-crowded alternative to NVDA — Whale Rock's rotation is the only red flag."
    ),
    "TSM": (
        "- **Trend:** The cleanest cross-fund AI-infrastructure trade — 9 added, 2 trimmed; weight migrated up sharply across multiple funds.\n"
        "- **Major adds:** Light Street 21.34% (+8.75pp — back to top), Situational Awareness 6.56% (new), Tiger +4.42pp to 8.22%, Coatue +4.24pp to 10.80% (top holding), Altimeter +2.54pp to 8.10%, Soros +2.09pp, Whale Rock +1.27pp, D1 0.99% (new).\n"
        "- **Major trims/exits:** Lone Pine −3.07pp to 3.74% (bucking the cohort hard); H&H trimmed −1.87pp.\n"
        "- **Takeaway:** Foundry-stack consensus is locked in; Lone Pine is the only meaningful contrarian."
    ),
    "GOOGL": (
        "- **Trend:** Mixed despite strong net adds — 9 added vs 4 reduced; the headline is Berkshire's continued accumulation and Pershing's near-total liquidation.\n"
        "- **Major adds:** Berkshire +4.28pp to 6.27% (third quarter of buying — the loudest tech entry from Omaha in years), SCGE 13.97% (+2.54pp), Tiger +2.18pp to 13.40%, H&H +1.99pp, Whale Rock +1.51pp, D1 1.20% (new), Himalaya 44.83% (steady mega-position).\n"
        "- **Major trims/exits:** Pershing Square −13.11pp (near-exit from a 15% position over two quarters), Light Street −4.19pp, Coatue −1.56pp, Altimeter EXIT, Duquesne EXIT, Vanguard EXIT.\n"
        "- **Takeaway:** Two-track story — Berkshire/SCGE/Tiger doubling down vs. Pershing taking profit. Berkshire's signal travels."
    ),
    "MSFT": (
        "- **Trend:** Consensus_sell — 2 added (one new), 6 reduced; the most coordinated mega-cap unwind on the board.\n"
        "- **Major adds:** Pershing Square 15.26% (NEW — single biggest initiation in the watchlist this quarter); Whale Rock +0.26pp (token re-entry).\n"
        "- **Major trims/exits:** Tiger −4.87pp to 4.07% (50%+ trim on weight basis), Coatue −3.10pp to 3.21%, Viking −1.74pp, Altimeter −1.58pp, Lone Pine EXIT (was 4.38%), Duquesne previously exited 2.46% in 3Q25.\n"
        "- **Takeaway:** Every active growth fund except Pershing is selling MSFT into 1Q26 — software de-grossing is loudest at the top."
    ),
    "INTC": (
        "- **Trend:** Dominated by Situational Awareness's multi-quarter unwind from 21.4% → 1.2%; two starter positions opened this quarter.\n"
        "- **Major adds:** Duquesne 0.54% (new), Tiger 0.32% (new) — toe-dips, not conviction.\n"
        "- **Major trims/exits:** Situational Awareness −12.31pp to 1.16% (after −4.95pp in 3Q25 and −2.87pp in 4Q25 — full unwind of a top-3 position); Vanguard exited.\n"
        "- **Takeaway:** Net −13.15pp Δw is entirely the Situational Awareness story; no curated fund is actively underwriting INTC."
    ),
    "ARM": (
        "- **Trend:** Choppy — Altimeter exited at 4Q25 then re-initiated in 1Q26 as a fresh top-five bet; otherwise small positioning.\n"
        "- **Major adds:** Altimeter 4.55% (NEW — replaces what they exited last quarter, now sits alongside NVDA/META as top AI bet), Whale Rock 0.88% (new), Duquesne re-opened at 0.48%.\n"
        "- **Major trims/exits:** Coatue EXIT (was 0.63% — finished a 4-quarter trim from 2.1% in 2Q25).\n"
        "- **Takeaway:** Altimeter is the only one taking ARM seriously; net Δw flatters what is really one fund's conviction call."
    ),
    "AMD": (
        "- **Trend:** Split — 4 added (incl. 2 new) vs 2 reduced; the curated growth funds are differentiating between NVDA and AMD.\n"
        "- **Major adds:** Situational Awareness 7.23% (NEW), Light Street +1.11pp to 8.34% (top-five hold), ARK +0.63pp to 4.34% (mandate add), Whale Rock 0.18% (new).\n"
        "- **Major trims/exits:** Viking EXIT (was 2.13% — full unwind after +0.97pp build in 3Q25), Coatue EXIT (was 0.66%), Vanguard exited.\n"
        "- **Takeaway:** AMD no longer riding NVDA's coattails — Light Street and Situational Awareness are the only meaningful underwriters."
    ),
}

# ---- Auto-detected (16) ----
auto_ticker_takes = {
    "AMZN": (
        "- **Trend:** Mixed — 8 added, 6 reduced; the active book is taking AMZN down even as new entrants (Baupost, Pershing) initiate large.\n"
        "- **Major adds:** Baupost 12.71% (NEW in 4Q25, +3.42pp this Q — built to top-three in two quarters), Pershing 17.39% (+3.11pp on top of +5.55pp last Q — top holding), Tiger +1.34pp to 9.13%, Light Street +2.40pp.\n"
        "- **Major trims/exits:** Lone Pine EXIT (was 4.09%), Berkshire EXIT, Soros −2.67pp, Duquesne −2.79pp, Viking −1.22pp, Vanguard EXIT.\n"
        "- **Takeaway:** Two completely different views — value/special-sit funds initiating at scale vs. growth funds trimming. Berkshire's exit is notable."
    ),
    "META": (
        "- **Trend:** Headline consensus_buy with 5 adds and 2 new — but the bigger story is that 2025Q2 holders (Tiger, SCGE) have spent 3 quarters trimming.\n"
        "- **Major adds:** Dragoneer 13.59% (NEW — biggest single-fund initiation in 1Q26), Pershing Square 11.10% (built last Q at 11.37pp, held this Q), Altimeter +1.32pp to 19.61% (top-three position), Tiger +1.62pp, Viking 1.70% (new).\n"
        "- **Major trims/exits:** Tiger came down −9.92pp in 3Q25 alone, SCGE −8.28pp in 4Q25; Lone Pine and Light Street fully exited earlier; D1 exited 1Q26.\n"
        "- **Takeaway:** Active growth managers have de-risked META over the year; new conviction comes from special-sit/concentrated names (Dragoneer, Pershing)."
    ),
    "MELI": (
        "- **Trend:** Consensus_sell on net — 4 exits in 1Q26 including Dragoneer's full 7.04pp unwind; only D1 and Tiger initiating.\n"
        "- **Major adds:** D1 5.78% (steadily building since 3Q25), Tiger 1.02% (new).\n"
        "- **Major trims/exits:** Dragoneer EXIT (was 7.04%), Whale Rock EXIT, Altimeter EXIT, Duquesne −1.97pp to ~0%.\n"
        "- **Takeaway:** Crowd is leaving — D1 is the lone structural holder."
    ),
    "CPNG": (
        "- **Trend:** Concentrated conviction at Dragoneer, with Light Street and D1 newly piling in; Altimeter exited.\n"
        "- **Major adds:** Dragoneer +6.42pp to 17.52% (top-three after 4 quarters of accumulation), Light Street 3.72% (new), D1 1.95% (new), Tiger +0.77pp.\n"
        "- **Major trims/exits:** Altimeter EXIT (was 5.55%), Duquesne −2.06pp to 1.50%, Whale Rock previously exited.\n"
        "- **Takeaway:** Dragoneer running it as a top-three bet; new initiations balance Altimeter's exit. Concentrated, not crowded."
    ),
    "AAPL": (
        "- **Trend:** Mixed but tilting negative — H&H's mega-position is unwinding (−25.8pp over 3 quarters); Berkshire's share count is unchanged for 4 straight quarters.\n"
        "- **Major adds:** Viking 2.55% (NEW — first AAPL position in years), Whale Rock 0.32% (new).\n"
        "- **Major trims/exits:** H&H 36.74% (−13.58pp this Q alone, from 62.49% in 2Q25 — slow-motion unwind), Light Street EXIT, Vanguard EXIT.\n"
        "- **Takeaway:** Berkshire is managing AAPL by price not by trade; the most interesting tape is Viking's first-time entry."
    ),
    "CRWV": (
        "- **Trend:** Boom-and-bust — Situational Awareness ran it to 25.9% in one quarter then unwound to 5.1%; Altimeter re-entered after exiting; Coatue fully exited.\n"
        "- **Major adds:** Altimeter 6.11% (re-initiated in 4Q25 +3.45pp, added +2.66pp this Q), Soros +1.36pp to 2.79%, ARK +0.61pp to 1.49%, Viking 0.30% (new).\n"
        "- **Major trims/exits:** Situational Awareness −16.86pp to 5.05% (huge unwind), Coatue previously exited 8.07% over 2 quarters.\n"
        "- **Takeaway:** Most volatile per-fund trail in the report — only Altimeter is building structurally."
    ),
    "ASML": (
        "- **Trend:** Aggregate sectionf semis bullishness — Coatue initiated, Situational Awareness initiated, Lone Pine rebuilt; SCGE quietly went to 5.5%.\n"
        "- **Major adds:** Lone Pine 6.93% (+2.14pp on top of +4.76pp re-entry last Q), SCGE 5.52% (built from zero in 3 quarters), Situational Awareness 3.66% (new), Coatue 2.26% (NEW), Light Street +0.90pp, D1 0.08% (new toehold).\n"
        "- **Major trims/exits:** H&H EXIT (small 0.06% position).\n"
        "- **Takeaway:** Equipment-stack thesis is showing up at the top tier — every active fund is initiating or adding."
    ),
    "RDDT": (
        "- **Trend:** Consensus_sell — every prior holder cut; the only new buyers (Viking, Soros) are toe-dips under 1%.\n"
        "- **Major adds:** Viking 0.96% (new), Soros 0.04% (new — token).\n"
        "- **Major trims/exits:** Coatue −1.90pp to 1.33% (sold from 3.32% peak), D1 −1.60pp to 2.86%, Tiger −1.50pp to 1.52%, Light Street EXIT (4Q25 entry fully unwound), ARK previously exited.\n"
        "- **Takeaway:** Active book has voted with their feet — RDDT trade is over for now."
    ),
    "DASH": (
        "- **Trend:** Consensus_sell — Lone Pine fully exited the +4.21pp position they initiated just last quarter; Coatue cut hard.\n"
        "- **Major adds:** D1 1.92% (new); SCGE held the top position at 7.27% (−0.97pp trim).\n"
        "- **Major trims/exits:** Lone Pine EXIT (in-and-out in two quarters), Coatue −2.19pp to 0.32%, Duquesne EXIT, Vanguard EXIT.\n"
        "- **Takeaway:** SCGE is the lone structural holder; everyone else is rotating out."
    ),
    "APP": (
        "- **Trend:** Consensus_sell — every active holder cut in 1Q26 after collectively chasing it through 3Q25.\n"
        "- **Major adds:** Lone Pine +0.78pp to 4.65% (only adder — contrarian add into a sell cycle).\n"
        "- **Major trims/exits:** Whale Rock −3.39pp to 3.63%, Coatue −1.92pp to 1.77%, D1 −1.84pp to 2.39%, Tiger −1.19pp to 1.71%, Viking previously exited, Duquesne previously exited.\n"
        "- **Takeaway:** Textbook momentum reversal — funds added through 3Q25, started trimming in 4Q25, accelerated exit in 1Q26."
    ),
    "PDD": (
        "- **Trend:** Mixed at the headline but Himalaya/H&H run it as a structural China-tech core; Dragoneer fully exited.\n"
        "- **Major adds:** H&H 10.06% (+2.61pp to top-three position), Himalaya 14.65% (steady mega-position).\n"
        "- **Major trims/exits:** Dragoneer EXIT (was 4.54% — finished a 4-quarter trim from 7.6%), Altimeter previously exited.\n"
        "- **Takeaway:** China-tilted funds (Himalaya, H&H) own it; growth funds have left."
    ),
    "SNOW": (
        "- **Trend:** Consensus_sell — every holder trimmed, two fully exited; only one new small position opened.\n"
        "- **Major adds:** H&H 0.01% (token new).\n"
        "- **Major trims/exits:** Altimeter −1.58pp to 5.09% (fourth straight quarter of cuts), SCGE −1.54pp to 2.43%, Coatue EXIT (was 1.36%), Light Street previously exited, Soros and Vanguard fully exiting.\n"
        "- **Takeaway:** Cleanest software de-grossing trade outside MSFT — Altimeter's persistence is the only thing holding aggregate weight up."
    ),
    "LRCX": (
        "- **Trend:** Clean consensus_buy — 3 of 3 added, including Whale Rock's brand-new top-cohort position.\n"
        "- **Major adds:** Coatue 7.38% (+3.19pp — now top-three Coatue position), Whale Rock 2.64% (NEW), Tiger +1.40pp to 3.60%.\n"
        "- **Major trims/exits:** Vanguard EXIT (small).\n"
        "- **Takeaway:** Semi-cap equipment trade at the top of the conviction stack — three active growth funds, zero detractors."
    ),
    "CFLT": (
        "- **Trend:** Universal exit — every active holder closed the position in 1Q26.\n"
        "- **Major adds:** None.\n"
        "- **Major trims/exits:** Light Street EXIT (was 4.24%), Altimeter EXIT (was 3.15% — from 5.6% in 2Q25), Soros EXIT (was 1.23%).\n"
        "- **Takeaway:** Cleanest single-quarter capitulation in the report — no active fund left holding."
    ),
    "MKSI": (
        "- **Trend:** Brand-new high-conviction adds at Light Street and Whale Rock — no prior curated holders.\n"
        "- **Major adds:** Light Street 5.26% (+4.78pp on top of last Q's small initiation), Whale Rock 3.88% (NEW).\n"
        "- **Major trims/exits:** None of note (Vanguard token).\n"
        "- **Takeaway:** Pure semi-cap-equipment expression — small ticker, very concentrated conviction at two funds."
    ),
    "TSEM": (
        "- **Trend:** Mixed — Whale Rock initiated; Situational Awareness fully exited.\n"
        "- **Major adds:** Whale Rock 2.42% (NEW — part of its full semi-cap rotation).\n"
        "- **Major trims/exits:** Situational Awareness EXIT (was 1.54% — entered 3Q25, exited 1Q26).\n"
        "- **Takeaway:** Two-fund signal in opposite directions — Whale Rock's commit reads more durable than Situational's flip."
    ),
}

narr["ticker_takes"] = ticker_takes
narr["auto_ticker_takes"] = auto_ticker_takes

narr_path.write_text(json.dumps(narr, indent=2, ensure_ascii=False))
print(f"Wrote {len(ticker_takes)} ticker_takes + {len(auto_ticker_takes)} auto_ticker_takes to {narr_path}")
