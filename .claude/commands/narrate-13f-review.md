---
description: Audit the draft 13F narrative against the underlying data
---

Read `output/report_data.json` and `output/narrative.json`. For each prose claim in `narrative.json`, verify it against `report_data.json`. Flag any claim that:

(a) cites a number not in the JSON,
(b) misattributes a position to the wrong fund,
(c) labels a move as consensus/contrarian when the per-ticker `consensus_label` disagrees,
(d) names a ticker or fund not in the input,
(e) describes a position as "new" or "sold out" when the `is_new` / `is_sold_out` flags say otherwise.

Write your findings to `output/narrative_review.json` matching this schema:

```json
{
  "issues": [
    { "location": "fund_takes['0001067983']", "claim": "...", "problem": "...", "suggested_fix": "..." }
  ],
  "verdict": "pass"
}
```

`verdict` is `"pass"` if no issues; `"revise"` otherwise. Set `suggested_fix` for each issue with corrected wording that would make the claim defensible from the data.

Do not modify `narrative.json` yourself — the user decides whether to apply fixes.
