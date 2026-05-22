#!/usr/bin/env python3
"""Regenerate fund_takes, theme_takes, key_signals, and quarter_themes in
narrative.json to match the current watchlist + data. Keeps ticker_takes and
auto_ticker_takes as written by the previous script.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
narr_path = ROOT / "output" / "narrative.json"
narr = json.loads(narr_path.read_text())

quarter_themes = """1Q26 is the quarter the tech-fund book moved one layer deeper into the silicon stack. The dominant trade is foundry + semi-cap-equipment over application software: Coatue's sector breakdown shows +5.83pp into semis and −8.21pp out of pre-packaged software, Tiger Global runs +10.21pp / −11.17pp on the same axis, Light Street is +12.01pp / −10.60pp, Altimeter is +13.18pp into semis, and Whale Rock's entire new-position cohort (AEIS, MKSI, LRCX, TSEM, VIAV, WDC) is semi-cap or storage. Within the new memory/foundry watchlist, TSM is the cleanest consensus_buy (9 funds added, only Lone Pine bucked the cohort), and the memory leg shows up in SNDK (4 adders, no sellers) and a fresh MU restart from Situational Awareness, Coatue, and Duquesne.

The second story is AUM compression at the growth/AI cohort after the 2Q25 lead unwound. Coatue printed $35.9B → $40.8B → $40.0B → $29.1B (−27.3% in 1Q26 alone). Tiger ran $34.1B → $32.4B → $29.7B → $22.8B (−23.1%). Dragoneer collapsed to $3.0B (−34.5%), Himalaya $3.2B (−55.1%), Altimeter $5.7B. The vs-SP500 trajectories tell the same tale: Coatue +27.13% (2Q25) → −1.49% (1Q26); Altimeter +25.33% → −5.08%; Tiger +12.54% → −9.13%; SCGE has gone deeper red every quarter and now sits at −13.57%. The exception is Situational Awareness: AUM nearly tripled QoQ ($5.5B → $13.7B) on +23.06% vs-SP500 and a clean rotation into the foundry stack.

Third, MSFT is the loudest consensus_sell on the board (4 trims, 1 exit, only Pershing Square initiating a brand-new 15.26% position). GOOGL is a split with two distinct camps: Berkshire is building (now 6.27% of book, third straight quarter of adds), SCGE/Tiger/Whale Rock added, while Pershing Square sold down −13.11pp from its 18.6% peak. NVDA stays consensus_buy but the action is concentration not breadth — Altimeter at 28.57% (+5.89pp), Dragoneer at 21.66% (+10.89pp), SCGE at 16.03%; Coatue and Whale Rock are the contrarians sustaining multi-quarter trims.

Fourth, Berkshire's quarter is unmistakably the loudest break from pattern in years. Turnover printed 0.66 vs 0.05–0.17 over the prior three quarters, GOOGL was lifted +3.89pp to top-7 (+36.4M shares), DAL was added new (+1.01pp, +39.8M shares), AMZN was fully exited, and AXP / BAC / CVX / STZ were all trimmed. The 4Q vs-SP500 reading flipped from −10.23% in 2Q25 to +3.81% in 1Q26 — the GOOGL bet is the visible inflection."""

# ---------- FUND TAKES (bullet format, ~4 bullets each) ----------
fund_takes = {
    # Coatue
    "0001135730": (
        "- **Trend:** AUM $35.9B → $40.8B → $40.0B → $29.1B; vs-SP500 +27.13% (2Q25) → −1.49% (1Q26). The 2Q25 lead is gone and the book shrank −27.3% QoQ; turnover 0.37 with 7 adds / 16 removes.\n"
        "- **Major adds:** TSM +7.52pp (top holding 10.80%), LRCX +5.29pp (now 7.38%), GEV +4.97pp, AMAT +4.25pp, AVGO +3.55pp; new initiations in EQIX, ASML, V, QCOM, MU.\n"
        "- **Major trims/exits:** Sold out of SNOW, ADBE, AMD, ARM, MRVL, INFY; trimmed DASH −0.95pp, TSLA −0.85pp, RDDT −0.30pp, NVDA −0.49pp (4th straight quarter of NVDA cuts).\n"
        "- **Takeaway:** Thesis pivot, not a defense — out of application software, into the foundry stack and semi-cap-eq."
    ),
    # Tiger Global
    "0001167483": (
        "- **Trend:** AUM $34.1B → $22.8B (−23.1% QoQ); vs-SP500 +12.54% → −9.13%. Lowest AUM in the 4Q window; turnover 0.26 with 7/7 adds/removes.\n"
        "- **Major adds:** TSM +4.42pp (now 8.22%), NVDA +2.26pp (now 9.17%), GOOGL +2.18pp (top holding 13.40%), AMAT +1.71pp, META +1.62pp; new initiations in MELI, LITE, INTC.\n"
        "- **Major trims/exits:** MSFT −4.87pp (now 4.07%), TTWO −3.30pp, RDDT −1.50pp, APO −1.42pp, APP −1.19pp; sold out of CRCL, ESTC, VEEV.\n"
        "- **Takeaway:** Same semi-cap rotation as Coatue but kept mega-cap platforms intact — concentrating, not pivoting."
    ),
    # Whale Rock
    "0001387322": (
        "- **Trend:** AUM $7.7B (−1.0% QoQ); vs-SP500 +26.66% → +4.57% — still positive but the 2Q25 lead has flattened. Turnover 0.49, 9 adds / 8 removes.\n"
        "- **Major adds:** AEIS +4.26pp (NEW, top-10), MKSI +3.88pp (NEW), SNDK +3.52pp (top-3 at 6.56%), LRCX +2.64pp (NEW), TSEM +2.42pp (NEW); semi-cap-eq is the entire new-position cohort.\n"
        "- **Major trims/exits:** APP −3.39pp, MDB −2.51pp, CVNA −2.21pp, RBLX −1.67pp, AVGO −1.62pp; sold out of HUBS, HPE, OKTA, SMTC.\n"
        "- **Takeaway:** Cleanest single-thesis statement in the universe — Computer Storage +8.47pp, Industrial Instruments +3.88pp."
    ),
    # Lone Pine
    "0001061165": (
        "- **Trend:** AUM $12.5B (−7.8% QoQ); vs-SP500 +12.05% → −0.27% — almost flat to benchmark, the lowest dispersion of any active fund. Turnover 0.47.\n"
        "- **Major adds:** TER +4.43pp (NEW — only semi-cap name added), GLW +4.03pp (NEW), MTZ +3.93pp (NEW), USFD +2.79pp (NEW), PFGC +2.72pp (NEW); rotation is into industrials and food distribution.\n"
        "- **Major trims/exits:** KKR −4.55pp, VMC −3.22pp, TSM −3.07pp (bucking the cohort), APH −2.56pp; sold out of DASH, MSFT, AVGO, AMZN.\n"
        "- **Takeaway:** The most reluctant rotator — taking the TSM trade off and rotating into industrials/defensives instead."
    ),
    # Light Street
    "0001569049": (
        "- **Trend:** Tiny book at $0.5B (−17.8% QoQ); vs-SP500 +10.72% → −5.60%. Concentrated by design, turnover 0.46.\n"
        "- **Major adds:** MKSI +4.78pp (now 5.26%), CPNG +3.72pp (NEW), AMZN +2.40pp, IOT +2.28pp (NEW), TSM +1.84pp (back to top holding 21.34%).\n"
        "- **Major trims/exits:** TSM −5.64pp on Class B (net to +1.84pp), GOOGL −4.19pp, CHYM −3.21pp, BILL −2.89pp; sold out of AAPL, CEG, TEAM, RDDT, NFLX, CFLT.\n"
        "- **Takeaway:** Squarely in the rotation cohort — semis +12.01pp, software −10.60pp. The AAPL exit is unusual for the style."
    ),
    # Altimeter
    "0001541617": (
        "- **Trend:** AUM $5.7B (−14.4% QoQ); vs-SP500 +25.33% → −5.08%. Now 13 names from 18; turnover 0.62, only 1 new position.\n"
        "- **Major adds:** NVDA +5.89pp (28.57% — most concentrated single position in the universe), ARM +4.55pp (NEW, top-five), UBER +3.21pp, CRWV +2.66pp, TSM +2.54pp; ARM/NVDA/TSM/MSFT > 50% of book.\n"
        "- **Major trims/exits:** MSFT −1.58pp, SNOW −1.58pp, HOOD −1.10pp; sold out of Z, GOOGL, MELI, BE, SHOP, CFLT.\n"
        "- **Takeaway:** Running a 4-stock AI conviction trade with side sleeves — no longer a diversified growth book."
    ),
    # ARK
    "0001697748": (
        "- **Trend:** AUM $12.9B (−14.7% QoQ); vs-SP500 +23.79% → −5.59% — a difficult run continues. Mandate-driven, 13 adds / 29 removes.\n"
        "- **Major adds:** CRCL +1.17pp, AVGO +0.98pp (NEW), TWST +0.75pp, AMD +0.63pp, CRWV +0.61pp; the AVGO initiation is the meaningful semis tilt.\n"
        "- **Major trims/exits:** ROKU −1.42pp, DKNG −0.81pp, ABNB −0.72pp, META −0.62pp, COIN −0.59pp; sold out of QCOM, LAB, KODK.\n"
        "- **Takeaway:** Same semi-tilt as the active cohort but within mandate — incremental adds to AMD/AVGO/CRWV alongside momentum-name cuts."
    ),
    # D1
    "0001747057": (
        "- **Trend:** Only fund besides Situational Awareness that grew AUM — $10.7B → $11.2B (+5.0% QoQ); vs-SP500 +1.20% → −2.85%. Most diversified active book: turnover 0.66, 15/14 adds/removes.\n"
        "- **Major adds:** NU +3.31pp (NEW), TMO +3.17pp (NEW), SGI +3.08pp (NEW), DHR +2.69pp, TXN +2.24pp; semis weight up +5.32pp; new entries in CPNG, DASH, GOOGL, TSM.\n"
        "- **Major trims/exits:** CLH −2.68pp, CART −1.96pp, APP −1.84pp, RDDT −1.60pp, SHW −1.56pp; sold out of ENTG, BAC, CNM, SNPS.\n"
        "- **Takeaway:** Mixing fintech, healthcare instruments, and a late entry into the semis trade — most balanced book in the cohort."
    ),
    # Viking
    "0001103804": (
        "- **Trend:** AUM $35.7B (−5.1% QoQ); vs-SP500 −1.20% → −0.18% — finally flat to benchmark after four red quarters. Turnover 0.48, 18/19 adds/removes.\n"
        "- **Major adds:** AAPL +2.55pp (NEW — first AAPL position in years), FDX +1.93pp (NEW), META +1.70pp (NEW), V +1.64pp, ATI +1.36pp (NEW).\n"
        "- **Major trims/exits:** PNC −2.27pp, MSFT −1.74pp, AMZN −1.22pp, COF −1.08pp; sold out of DKNG, RIOT, AMD, LOW, BSX, DLR.\n"
        "- **Takeaway:** Out of banks and mega-cap-cloud, into a balanced industrials-plus-platforms book; AAPL initiation is the departure from form."
    ),
    # Soros
    "0001029160": (
        "- **Trend:** AUM $9.1B (+5.7% QoQ); vs-SP500 −4.38% → +4.35% — the best print in the cohort outside Berkshire/Situational Awareness. Broadest book at 263 positions, turnover 0.79.\n"
        "- **Major adds:** SPY +7.29pp (top holding 8.51%), AMZN +3.64pp, XLE +1.44pp, LIN +1.41pp (NEW), EA +1.15pp.\n"
        "- **Major trims/exits:** XOP −2.43pp, CRWV −1.05pp, SMH −0.94pp, CRM −0.85pp; trimming the semis ETF basket and energy services.\n"
        "- **Takeaway:** Wide breadth is working — energy/materials tilt with selective single-name conviction; less of a clean rotation read."
    ),
    # Dragoneer
    "0001602189": (
        "- **Trend:** AUM $3.0B (−34.5% QoQ — biggest single-quarter drawdown); vs-SP500 −12.79% (4Q25) → −10.05% (1Q26), 3y vs-SP500 −27.66%. Book shrank to 17 names; turnover 0.71.\n"
        "- **Major adds:** META +13.59pp (NEW — single biggest fund initiation in 1Q26), NVDA +10.89pp (now 21.66%), CPNG +6.42pp (now 17.52%), CVNA +4.11pp (now 13.12%); top-5 = 77% of book.\n"
        "- **Major trims/exits:** KLAR −2.69pp, CHYM −2.00pp; sold out of JAMF, NAVN, MDLN, MELI, FIG, EXE, DUOL, PDD.\n"
        "- **Takeaway:** Do-or-die concentration bet on META + NVDA + CPNG — the most aggressive single-quarter concentration in the universe."
    ),
    # Berkshire
    "0001067983": (
        "- **Trend:** AUM $263.1B (−4.0% QoQ on price); vs-SP500 −10.23% (2Q25) → +3.81% (1Q26) — the inflection name to watch. Turnover 0.66 vs 0.05–0.17 prior three quarters; 3 added / 16 removed.\n"
        "- **Major adds:** GOOGL +3.89pp / +36.4M shares (now 5.93%, third straight quarter of buying), OXY +2.57pp, KO +1.36pp, DAL +1.01pp (NEW — re-entry after COVID exit).\n"
        "- **Major trims/exits:** AXP −3.03pp, BAC −0.86pp, STZ −0.62pp, AAPL −0.61pp (share count unchanged — price-driven), CVX −0.60pp; sold out of LILA, HEI-A, FWONK, LAMR, V, POOL — fully exited AMZN.\n"
        "- **Takeaway:** Loudest break from multi-year pattern in years — reads less like Buffett and more like Greg Abel's hand becoming visible."
    ),
    # Situational Awareness
    "0002045724": (
        "- **Trend:** AUM $2.1B → $4.1B → $5.5B → $13.7B (+147.9% QoQ — tripled this quarter); vs-SP500 +12.07% → +23.06% (1Q26). Best performer in the cohort. Now 42 positions from 9 a year ago.\n"
        "- **Major adds:** SMH +14.94pp (NEW top holding), NVDA +11.47pp (NEW second), ORCL +7.84pp (NEW), AVGO +7.36pp (NEW), AMD +7.09pp (NEW), MU +7.40pp (NEW), TSM +6.56pp (NEW); the entire top cohort is semis.\n"
        "- **Major trims/exits:** INTC −12.31pp (now 1.16% — completes the multi-quarter unwind from 21%), CRWV −16.86pp, CORZ −4.75pp; sold out of CIFR, COHR, EQT, HUT.\n"
        "- **Takeaway:** Cleanest semi-stack expression in the report — and the only fund posting AUM growth and outperformance simultaneously."
    ),
    # Duquesne
    "0001536411": (
        "- **Trend:** AUM $3.4B (−24.9% QoQ); vs-SP500 +10.36% → +2.73% — still positive but down hard from prior peak. Highest activity in the cohort: 26 adds / 23 removes.\n"
        "- **Major adds:** NTRA +5.34pp (top holding 18.12%), YPF +3.94pp, EWZ +2.29pp, STM +2.23pp, AVGO +1.80pp (NEW); new initiations in SNDK, COHR, LITE, ARM, INTC — broad semis sampling.\n"
        "- **Major trims/exits:** AMZN −3.51pp / −2.56pp (across share classes), CPNG −2.06pp, MELI −1.97pp, TEVA −1.96pp; sold out of AEVA, DOCU, RH, DAL, PM.\n"
        "- **Takeaway:** Sprinkling small starter positions across the watchlist semis — not yet a concentrated thesis but the breadth is the signal."
    ),
    # Pershing Square
    "0001336528": (
        "- **Trend:** AUM $13.7B (−11.7% QoQ); vs-SP500 +0.98% → −4.67% — sharpest single-quarter underperformance reversal in the cohort. Still only 11 names, turnover 0.18.\n"
        "- **Major adds:** MSFT +15.26pp (NEW — the only large MSFT initiation in the universe, alone against 4 trims and 1 exit), AMZN +3.11pp (now 17.39%), QSR +2.15pp.\n"
        "- **Major trims/exits:** GOOG −11.80pp (collapsed the Class C position alongside GOOGL −1.30pp — Pershing's near-total Google exit was the biggest single-fund unwind in 1Q26), HHH −0.99pp; sold out of HLT.\n"
        "- **Takeaway:** Rotation from Google into MSFT + AMZN — a contrarian play against the rest of the active cohort which is doing the opposite."
    ),
    # Himalaya
    "0001709323": (
        "- **Trend:** AUM $3.2B (−55.1% QoQ — sharpest AUM cut in the cohort); vs-SP500 +12.33% → −2.45%. Tight book: 14 names; the firm filed adds across Class A/C share counts.\n"
        "- **Major adds:** GOOGL +11.69pp (now 22.83% — top holding), GOOG +11.19pp, PDD +7.39pp, BRK-B +7.12pp, EWBC +4.89pp; new entries in TME, SPGI, HRB, MCO, MSCI.\n"
        "- **Major trims/exits:** BAC −3.47pp; nothing sold out.\n"
        "- **Takeaway:** China-tilted concentrated book that doubled down on GOOGL+PDD — biggest GOOGL position in the universe by weight."
    ),
    # H&H International
    "0001759760": (
        "- **Trend:** AUM $11.5B → $14.7B → $17.5B → $20.0B (+14.4% QoQ — among the fastest-growing in the cohort); vs-SP500 −18.02% → +0.16% — recovered hard from 2Q25 low.\n"
        "- **Major adds:** TSLA +6.33pp (NEW top-5), NVDA +4.35pp (now 12.05%), PDD +2.61pp, GOOG +1.99pp, BRK-B +1.29pp; new initiations in TSLA, UNH, CRCL, PLTR, SNPS, CRWD.\n"
        "- **Major trims/exits:** AAPL −13.58pp (slow-motion unwind of the 62% position from 2Q25 — now 36.74%), TSM −1.87pp, MSFT −0.49pp; sold out of ASML, CRWV, BABA.\n"
        "- **Takeaway:** AAPL still dominates the book but its weight is fading; the new TSLA position and NVDA add-on are the active calls."
    ),
    # Baupost
    "0001061768": (
        "- **Trend:** AUM $5.1B (−3.1% QoQ); vs-SP500 −5.29% → +1.76% — finally positive after three negative quarters. Turnover 0.55, 6/6 adds/removes.\n"
        "- **Major adds:** AON +4.85pp (NEW), V +4.14pp (NEW), TFX +3.73pp (NEW), AMZN +3.42pp (built from zero to 12.71% over two quarters), FERG +1.78pp.\n"
        "- **Major trims/exits:** WTW −3.38pp, EXP −1.33pp, LBTYK −1.30pp, ELV −1.13pp; sold out of FI, TBN, FIS.\n"
        "- **Takeaway:** Value-style book — the AMZN build is the most consequential single-name read, anti-consensus to the active growth cohort's trimming."
    ),
    # SCGE
    "0001537530": (
        "- **Trend:** AUM $4.8B → $5.1B → $4.4B → $3.3B (−24.8% QoQ); vs-SP500 +13.21% → −13.57% — has gone deeper red every quarter, now worst print in the cohort. Lowest turnover (0.10), only 1/1 adds/removes.\n"
        "- **Major adds:** NTSK +2.82pp (NEW), GOOGL +2.54pp (now 13.97%), NVDA +1.91pp (now 16.03% top holding), AVGO +1.71pp, SNDK +1.21pp (NEW).\n"
        "- **Major trims/exits:** SNOW −1.54pp, Z −1.52pp, KLAR −1.38pp, DASH −0.97pp, MSFT −0.83pp; sold out of CVNA.\n"
        "- **Takeaway:** Heaviest semis tilt of any active book — NVDA + GOOGL + AVGO + ASML at the top, but the −13.57% vs-SP500 says the call hasn't paid yet."
    ),
}

# ---------- THEME TAKES (short bullets) ----------
theme_takes = {
    "Semiconductors": (
        "- **Direction:** +98.51pp net across 15 funds — biggest single-industry signal in the report (43 adds vs 14 reduces, 19 new positions).\n"
        "- **Lead names:** TSM consensus_buy (+18.5pp, 9 adders), NVDA consensus_buy (+36.5pp), AVGO consensus_buy (+11.8pp), LRCX clean +9.3pp.\n"
        "- **Behind:** INTC is the only red name (−13.2pp net) — entirely Situational Awareness's multi-quarter unwind, masking two new starter positions.\n"
        "- **Takeaway:** The whole curated cohort is leaning into the foundry + equipment stack; semi-cap-eq is the highest-conviction sub-trade."
    ),
    "Internet Content & Information": (
        "- **Direction:** +7.33pp net but 17 adds vs 21 reduces — looks bullish at the index level, mixed under the hood.\n"
        "- **Lead names:** META consensus_buy (+18.8pp, 5 adders incl. Dragoneer's NEW +13.59pp), GOOGL mixed (Berkshire/Himalaya/Tiger adding vs Pershing collapsing the position).\n"
        "- **Behind:** RDDT, DASH, APP all consensus_sell — application-internet names being trimmed across the board.\n"
        "- **Takeaway:** The mega-platforms (META, GOOGL) are still getting fresh money but the second-tier internet trade is rolling off."
    ),
    "Specialty Retail": (
        "- **Direction:** +5.33pp net with 15/15 adds/reduces — mixed signal masking a 4-way story.\n"
        "- **Lead names:** AMZN +8.2pp (Pershing's new top holding, Baupost's NEW 12.7%, Tiger added), CPNG +4.5pp (Dragoneer concentrated to 17.5%), PDD +5.5pp (Himalaya/H&H), MELI −11.1pp (Dragoneer fully exited).\n"
        "- **Takeaway:** AMZN is the rotation winner; MELI is the casualty; CPNG and PDD are concentrated bets, not broad consensus."
    ),
    "Software - Infrastructure": (
        "- **Direction:** −21.24pp net across 15 funds (10 adds vs 17 reduces) — software de-grossing is loudest at the infrastructure layer.\n"
        "- **Lead names:** MSFT consensus_sell but +1.6pp net thanks to Pershing's +15.26pp initiation; SNOW, CFLT consensus_sell with multi-fund exits.\n"
        "- **Behind:** CRWV mixed but volatile (Situational unwinding while Altimeter builds).\n"
        "- **Takeaway:** Every active growth manager except Pershing cut software exposure — the cleanest negative read on the board."
    ),
    "Hardware, Equipment & Parts": (
        "- **Direction:** +18.10pp net across 7 funds — the semi-cap-equipment expression of the broader semis rotation.\n"
        "- **Lead names:** SNDK consensus_buy (+6.2pp, Whale Rock & Situational at top), MKSI consensus_buy (+8.7pp, Light Street & Whale Rock NEW), GLW (Lone Pine NEW).\n"
        "- **Behind:** COHR consensus_sell (−1.6pp) — Whale Rock's only structural hold here.\n"
        "- **Takeaway:** Pure semi-cap-eq names — small, concentrated, mostly Whale Rock's playbook expressed across multiple tickers."
    ),
    "Consumer Electronics": (
        "- **Direction:** −11.74pp net — almost entirely H&H's multi-quarter unwind of its mega AAPL position.\n"
        "- **Lead names:** AAPL mixed (Viking's NEW +2.55pp is the bullish reading; H&H trim −13.58pp dominates).\n"
        "- **Takeaway:** Berkshire's AAPL share count is unchanged for 4 straight quarters — the only structural holder; everyone else is trading."
    ),
    "Renewable Utilities": (
        "- **Direction:** +4.96pp net across 3 funds.\n"
        "- **Lead names:** GEV consensus_buy (+6.5pp — Coatue's #2 holding at 7.73%); CEG mixed (−1.6pp).\n"
        "- **Takeaway:** GEV alongside semi-cap-eq is Coatue's other concentrated bet — AI-infrastructure adjacency play."
    ),
    "Communication Equipment": (
        "- **Direction:** −7.87pp net, dominated by Situational Awareness's 8.68pp LITE exit.\n"
        "- **Lead names:** LITE mixed — 3 new starter positions (Tiger, Light Street, Duquesne) against Situational's full unwind.\n"
        "- **Takeaway:** No real consensus; the optical/comms exposure is being rotated, not de-risked."
    ),
    "Software - Application": (
        "- **Direction:** −0.47pp net but 2 adds vs 8 reduces, with 6 outright exits — the broad application-software de-risking.\n"
        "- **Lead names:** UBER +3.0pp (Altimeter's top-3 hold built further); FIG, NAVN, SHOP consensus_sell with multi-fund cuts.\n"
        "- **Takeaway:** Every active fund except a couple of UBER holders trimmed application software. Tighter capitulation than the infrastructure layer."
    ),
}

# ---------- KEY SIGNALS (8-10 TL;DR cards) ----------
key_signals = [
    {
        "headline": "Memory + foundry is the trade — 4 watchlist names show clean cross-fund accumulation",
        "tone": "buy",
        "magnitude": "TSM +18.5pp · NVDA +36.5pp · SNDK +6.2pp · MU restart · 11 of 15 funds touched semis",
        "detail": "TSM is the cleanest cross-fund add (9 funds, only Lone Pine bucked). SNDK has 4 adders and zero sellers; MU is a clean 1Q26 initiation theme — Situational Awareness, Coatue, Duquesne, Soros all opened. NVDA stays consensus_buy but the action is concentration (Altimeter 28.57%, Dragoneer 21.66%) rather than breadth.",
        "refs": [
            {"label": "Semis theme", "kind": "theme", "href": "#theme-semiconductors"},
            {"label": "TSM", "kind": "ticker", "href": "#auto-TSM"},
            {"label": "SNDK", "kind": "ticker", "href": "#auto-SNDK"},
            {"label": "MU", "kind": "ticker", "href": "#auto-MU"},
            {"label": "NVDA", "kind": "ticker", "href": "#auto-NVDA"}
        ]
    },
    {
        "headline": "Semi-cap-equipment is the second-derivative play — and it's a Whale Rock story",
        "tone": "buy",
        "magnitude": "LRCX +9.3pp · MKSI +8.7pp · ASML +7.9pp · Whale Rock NEW in 5 of these names",
        "detail": "Whale Rock's entire new-position cohort is semi-cap or storage: AEIS, MKSI, LRCX, TSEM, VIAV, WDC. Coatue lifted LRCX +5.29pp to top-three. Lone Pine, Coatue, and Situational Awareness all initiated ASML.",
        "refs": [
            {"label": "LRCX", "kind": "ticker", "href": "#auto-LRCX"},
            {"label": "MKSI", "kind": "ticker", "href": "#auto-MKSI"},
            {"label": "ASML", "kind": "ticker", "href": "#auto-ASML"},
            {"label": "Whale Rock", "kind": "fund", "href": "#fund-0001387322"}
        ]
    },
    {
        "headline": "MSFT is the cleanest sell on the board — Pershing alone against the universe",
        "tone": "sell",
        "magnitude": "0 active adds (ex-Pershing's NEW 15.26%) · 4 trims · 1 exit (Lone Pine)",
        "detail": "Tiger −4.87pp, Coatue −3.10pp, Viking −1.74pp, Altimeter −1.58pp, Lone Pine EXIT (was 4.38%). Pershing Square initiated a brand-new 15.26% position — the only large initiation, and it's countercurrent to the entire active cohort.",
        "refs": [
            {"label": "MSFT", "kind": "ticker", "href": "#auto-MSFT"},
            {"label": "Software-Infra", "kind": "theme", "href": "#theme-software-infrastructure"},
            {"label": "Pershing Square", "kind": "fund", "href": "#fund-0001336528"}
        ]
    },
    {
        "headline": "Berkshire's GOOGL build is the loudest signal of the quarter",
        "tone": "buy",
        "magnitude": "+3.89pp (+36.4M shares) — third straight quarter of buying · Turnover 0.66 vs 0.05–0.17 prior",
        "detail": "Berkshire added GOOGL for the third quarter in a row (now 5.93% / top-7), initiated DAL as a new position (+1.01pp), and fully exited AMZN. Turnover printed 0.66 — multi-year high. vs-SP500 swung from −10.23% (2Q25) to +3.81% (1Q26).",
        "refs": [
            {"label": "Berkshire", "kind": "fund", "href": "#fund-0001067983"},
            {"label": "GOOGL", "kind": "ticker", "href": "#auto-GOOGL"}
        ]
    },
    {
        "headline": "Pershing Square's near-exit from Google is the contra-trade",
        "tone": "sell",
        "magnitude": "GOOG −11.80pp · GOOGL −1.30pp · MSFT +15.26pp NEW",
        "detail": "Pershing collapsed its 18.6% Google position in one quarter and put the proceeds into a brand-new 15.26% MSFT initiation. This is the cleanest concentrated contrarian rotation in the report — and it's the exact opposite of Berkshire's call.",
        "refs": [
            {"label": "Pershing Square", "kind": "fund", "href": "#fund-0001336528"},
            {"label": "GOOGL", "kind": "ticker", "href": "#auto-GOOGL"},
            {"label": "MSFT", "kind": "ticker", "href": "#auto-MSFT"}
        ]
    },
    {
        "headline": "Situational Awareness is the only fund growing AUM and outperforming",
        "tone": "buy",
        "magnitude": "$5.5B → $13.7B (+147.9% QoQ) · vs-SP500 +23.06% · all-new top cohort is semis",
        "detail": "Tripled AUM in a quarter on +23.06% vs-SP500. Built brand-new top positions in SMH, NVDA, ORCL, AVGO, AMD, MU, TSM — a pure semis/AI-stack book. Simultaneously finished unwinding INTC from 21% to 1%. Cleanest expression of the cross-fund thesis.",
        "refs": [
            {"label": "Situational Awareness", "kind": "fund", "href": "#fund-0002045724"},
            {"label": "Semis theme", "kind": "theme", "href": "#theme-semiconductors"}
        ]
    },
    {
        "headline": "Software is being de-grossed in two layers",
        "tone": "sell",
        "magnitude": "Software-Infra −21.24pp · Software-App 2 adds vs 8 reduces · 6 outright exits",
        "detail": "Software-Infrastructure printed −21.24pp net (MSFT, SNOW, CFLT all consensus_sell). Software-Application is worse on breadth — 8 reduces vs 2 adds, including 6 outright exits (FIG, ESTC, NAVN, APP, SHOP). Every active growth manager except Lone Pine cut software in 1Q26.",
        "refs": [
            {"label": "Software-Infra", "kind": "theme", "href": "#theme-software-infrastructure"},
            {"label": "Software-App", "kind": "theme", "href": "#theme-software-application"},
            {"label": "MSFT", "kind": "ticker", "href": "#auto-MSFT"}
        ]
    },
    {
        "headline": "AUM compression hit the growth cohort hard",
        "tone": "mixed",
        "magnitude": "Coatue −27.3% · Tiger −23.1% · Dragoneer −34.5% · Himalaya −55.1% · Altimeter −14.4%",
        "detail": "The 2Q25 lead has fully unwound. Coatue, Tiger, Dragoneer, Altimeter all printed double-digit AUM drops in 1Q26 alone. SCGE's vs-SP500 went deeper red every quarter from +13.21% to −13.57%. Only D1, Soros, Situational Awareness, and H&H grew AUM this quarter.",
        "refs": [
            {"label": "Coatue", "kind": "fund", "href": "#fund-0001135730"},
            {"label": "Tiger Global", "kind": "fund", "href": "#fund-0001167483"},
            {"label": "Dragoneer", "kind": "fund", "href": "#fund-0001602189"}
        ]
    },
    {
        "headline": "NVDA conviction is concentrating, not broadening",
        "tone": "buy",
        "magnitude": "Altimeter 28.57% · Dragoneer 21.66% · SCGE 16.03% · H&H 12.05% · 7 added / 1 trimmed",
        "detail": "The cohort doubling down on NVDA is taking it to extremes: Altimeter to 28.57% (+5.89pp), Dragoneer to 21.66% (+10.89pp), SCGE to 16.03% (+1.91pp), H&H to 12.05% (+4.35pp), Situational Awareness opened at 11.47% NEW. Coatue is the lone reducer (4th straight quarter of trimming) — Whale Rock cut hard too (now only 2.34% from 7.87% peak).",
        "refs": [
            {"label": "NVDA", "kind": "ticker", "href": "#auto-NVDA"},
            {"label": "Altimeter", "kind": "fund", "href": "#fund-0001541617"},
            {"label": "Dragoneer", "kind": "fund", "href": "#fund-0001602189"}
        ]
    },
    {
        "headline": "Lone Pine is rotating out of the cohort thesis — not into it",
        "tone": "mixed",
        "magnitude": "TSM −3.07pp · AVGO EXIT · MSFT EXIT · AMZN EXIT · DASH EXIT · semis sector −7.47pp",
        "detail": "Where every other active growth manager is leaning into the foundry/equipment stack, Lone Pine sold down TSM, exited AVGO/MSFT/AMZN/DASH, and rotated +12pp into industrials (MTZ, USFD, PFGC NEW), TER (only semi-cap initiation), and GLW. Lone Pine is the most reluctant rotator — and almost flat to benchmark (−0.27%) as a result.",
        "refs": [
            {"label": "Lone Pine", "kind": "fund", "href": "#fund-0001061165"},
            {"label": "TSM", "kind": "ticker", "href": "#auto-TSM"}
        ]
    }
]

narr["quarter_themes"] = quarter_themes
narr["fund_takes"] = fund_takes
narr["theme_takes"] = theme_takes
narr["key_signals"] = key_signals

narr_path.write_text(json.dumps(narr, indent=2, ensure_ascii=False))
print(f"Wrote {len(fund_takes)} fund_takes · {len(theme_takes)} theme_takes · {len(key_signals)} key_signals · quarter_themes")
