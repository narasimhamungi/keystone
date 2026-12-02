# Does equity pricing agree with credit risk?

[![CI](https://github.com/narasimhamungi/equity-credit-crosscheck/actions/workflows/ci.yml/badge.svg)](https://github.com/narasimhamungi/equity-credit-crosscheck/actions/workflows/ci.yml)

Runs one company through four separately built tools and checks whether their answers agree: [sec-three-statement-model](https://github.com/narasimhamungi/sec-three-statement-model) (SEC XBRL statements and forecast), [dcf-comps-valuation](https://github.com/narasimhamungi/dcf-comps-valuation) (DCF, trading comps, precedent transactions), [corporate-default-model](https://github.com/narasimhamungi/corporate-default-model) (default probability) and [variance-attribution](https://github.com/narasimhamungi/variance-attribution) (Shapley attribution of what moved a valuation). Every number in a run can be traced to a manifest and replayed offline. The Python package and CLI are `keystone`.

[![One-page overview](docs/overview.png)](docs/overview.pdf)

## Results on two very different companies

Live runs of the packaged pipeline, installed clean from the pinned upstream tags:

| | Johnson & Johnson | Community Health Systems |
|---|---|---|
| Shape | Mega-cap, healthy, multi-segment | Small-cap, distressed, single-segment hospital operator |
| Credit | PD 0.86% (0.4x base rate) | PD 7.26% (3.6x base rate), Altman Z'' 0.28 |
| Equity cushion | 97.0% of enterprise value | 3.7% of enterprise value |
| Verdict | **Supports**: neither signals stress | **Supports**: both signal stress |
| Robust to nearby thresholds | Yes | Yes |
| Offline replay | Reproduced exactly | Reproduced exactly |

Sample reports: [`docs/reports/JNJ.md`](docs/reports/JNJ.md), [`docs/reports/CYH.md`](docs/reports/CYH.md).

CYH exercises cases a J&J run cannot: a 2024 XBRL interest tag without which the cost of debt silently falls to zero, a tax rate that a plain mean over loss years pushes to 329%, a single precedent deal that would otherwise be accepted as a valuation anchor. Each is handled at its source in the upstream repos, at the pinned tags; validation includes a clean install from those tags, which is why CreditRiskLab v0.2.1 ships its model configuration inside the package.

## What a run produces

- **A credit read** from CreditRiskLab's own EDGAR ingestion: a domain screen (does this company resemble the training population at all?), a PD, and Altman Z''.
- **A valuation** from three methods, each with its range, caveats, and a measured reason if it is ruled out. No method is averaged into another; if none passes every check, the run says so rather than picking one.
- **A cross-spine data tie-out.** Trellis and CreditRiskLab ingest EDGAR independently. Keystone checks that they agree, field by field, on every input the valuation uses. Across CreditRiskLab's 15-company training panel, 14 of 15 companies verify; the 15th (Revlon) is a documented scope difference in an interest measure Trellis deliberately doesn't accept. The five upstream ingestion fixes this check depends on are listed in [`docs/DECISIONS.md`](docs/DECISIONS.md).
- **A verdict:** do credit and market pricing agree? Credit is *elevated* when the PD exceeds 2x the population default rate. The market is *stressed* when equity is under 25% of enterprise value, a cushion an ordinary recession-sized fall in enterprise value would erase. Every verdict reports whether it survives nearby thresholds (cushion 15-35%, PD multiple 1.5-3x).
- **A Markdown report and a manifest.** The manifest records package versions and commits, every parameter and dated market price, and sha256 hashes of cached EDGAR data. The report is rendered only from the manifest, and every run can be replayed offline, exactly.

## Run it

```bash
pip install -e .                                   # pulls the four upstream repos at pinned tags
python -m keystone run CYH                         # live run -> keystone_out/CYH/{manifest.json, cache/, report.md}
python -m keystone replay keystone_out/CYH/manifest.json      # offline; must reproduce exactly
python -m keystone report keystone_out/CYH/manifest.json      # re-render the report
python -m keystone compare old/manifest.json new/manifest.json # Bridgework: why did the DCF price move?
python scripts/build_overview.py                   # rebuild docs/overview.pdf from docs/reports/
```

A live run needs `CREDITRISKLAB_SEC_UA` and `TRELLIS_USER_AGENT` set (e.g. in `.env`) to a descriptive user agent with a contact address, as SEC requires. Tests run fully offline: `pip install -e .[dev] && pytest`.

## Scope and limits

- **US SEC filers, non-financial companies only.** Banks and insurers are declined: debt is raw material for them, not leverage, and the ratio set CreditRiskLab is trained on does not apply.
- **Adding a company means curating its inputs**, peers, CAPM inputs, sourced precedent deals and dated market data, in `keystone/subjects.py`. That is analyst judgement, not something Keystone generates.
- **The credit model is small** (15 issuers, 10 defaults). Its PD is reported with a domain screen and sensitivity range, not as a validated forecast.
- **The 2.0x spread gate is weak at small peer counts.** Max/min spread widens with sample size by construction; at four peers with pharma's dispersion, ValuationLab measured pure sampling exceeding 2.0x about 68% of the time. Both sample subjects sit under the 5-peer minimum (J&J 4, CYH 3), so comps are ruled out either way, but J&J's report prints the spread reason (3.0x), which should be read as "too few peers to judge", not as proof the peers are non-comparable. The same statistic gates precedents (J&J: 2.6x across deals).
- **Market data is cited, dated snapshots**, recorded in every manifest, not a live feed: results must be traceable to the prices used and reproducible.
- **Out of the automated core by design:** sum-of-the-parts, market-implied residuals, catalysts, deal analysis and investment ratings. Each needs hand-sourced, per-company research.

Every design decision, and the upstream fixes Keystone depends on, is logged in [`docs/DECISIONS.md`](docs/DECISIONS.md).
