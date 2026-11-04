# Claims ledger

Generated 2026-11-04 from the repo's own README.

| Claim | Tag | Evidence |
|---|---|---|
| Runs one company through Trellis/ValuationLab/CreditRiskLab/Bridgework and cross-examines the answers (credit read, 3-method valuation, cross-spine tie-out, verdict, manifest+replay) | Demonstrated | README, `docs/DECISIONS.md` |
| Cross-spine tie-out: 14/15 CreditRiskLab training-panel companies verify field-by-field between Trellis and CreditRiskLab's independent EDGAR ingestion; Revlon is a documented scope difference | Demonstrated | `docs/DECISIONS.md` |
| Validated live on J&J (PD 0.86%, cushion 97.0%, verdict Supports) and Community Health Systems (PD 7.26%, Altman Z'' 0.28, cushion 3.7%, verdict Supports); both robust to nearby thresholds; offline replay reproduces exactly | Demonstrated | `docs/reports/JNJ.md`, `docs/reports/CYH.md` |
| Installed clean from pinned upstream tags (not copied code) | Demonstrated — architectural claim | `pip install -e .` pulling pinned tags |
| Every number traceable/reproducible (manifest with package versions, commits, parameters, dated prices, sha256 hashes of cached EDGAR data) | Demonstrated | manifest.json structure described in README |

## Action
No overclaim found. This is the most cross-checked repo in the portfolio (independent dual-ingestion tie-out) — worth flagging as a strength for the Quantitative Analyst / Data Engineer target roles in the P0-14 hub.
