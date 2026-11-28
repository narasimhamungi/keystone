"""Build the one-page overview (docs/overview.pdf, docs/overview.png).

Every figure is read from the two committed sample reports, docs/reports/JNJ.md and
docs/reports/CYH.md, which are rendered from their run manifests. Re-running them needs
SEC EDGAR; replaying them needs the cached EDGAR data in each run's output folder.
"""

from __future__ import annotations

import re
from pathlib import Path

from _page import BAD, BLUE, GOOD, INK2, M, ORANGE, Page

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "docs" / "reports"
REPO_URL = "github.com/narasimhamungi/equity-credit-crosscheck"
NAMES = {"JNJ": "Johnson & Johnson", "CYH": "Community Health Systems"}


def parse(ticker: str) -> dict:
    t = (REPORTS / f"{ticker}.md").read_text(encoding="utf-8")
    pd_, mult, base = re.search(r"PD ([\d.]+)% = ([\d.]+)x the ([\d.]+)% base rate", t).groups()
    cushion, cut = re.search(r"equity is ([\d.]+)% of enterprise value; stressed below (\d+)%", t).groups()
    elevated = float(re.search(r"elevated above ([\d.]+)x", t).group(1))
    sens = [(float(b), float(v)) for b, v in re.findall(r"base rate (\d)%: ([\d.]+)%", t)]
    z, zone = re.search(r"Altman Z'' ([\d.]+) \((\w+)\)", t).groups()
    methods = re.findall(r"^\| (DCF|Trading comps|Precedent transactions) \| .*? \| ruled out: .*?\(([^()]*\([^()]*\)|[^()]*)\) \|$",
                         t, re.M)
    tie = re.findall(r"^\| (\w+) \| (yes|no) \| (match|missing_both|mismatch\w*|missing\w*) \|", t, re.M)
    return {"pd": float(pd_), "mult": float(mult), "base": float(base), "cushion": float(cushion),
            "cut": float(cut), "elevated": elevated, "sens": sens, "z": float(z), "zone": zone,
            "verdict": re.search(r"^\*\*(\w+)\*\*", t, re.M).group(1),
            "robust": "Robust: unchanged" in t, "methods": methods, "tie": tie,
            "price": float(re.search(r"Market price \$([\d.]+)", t).group(1)),
            "asof": re.search(r"Run as of ([\d-]+)", t).group(1)}


def main() -> None:
    r = {k: parse(k) for k in NAMES}
    p = Page("Does equity pricing agree with credit risk?",
             "Runs one company through four separately built tools (SEC statements and forecast, a three-method "
             "valuation, a default-probability model and a variance attribution) and checks whether their answers "
             "agree. Every run writes a manifest and replays offline to the same numbers.")
    y = p.flow(["SEC EDGAR,\ntwo ingestions", "Field-by-field\ndata tie-out", "Credit read:\nPD, Altman Z''",
                "Valuation:\n3 methods + tests", "Verdict: credit\nvs market", "Manifest +\noffline replay"],
               p.y0 + 2)
    val_inputs = [(k, sum(1 for f, feeds, st in v["tie"] if feeds == "yes" and st == "match"),
                   sum(1 for f, feeds, st in v["tie"] if feeds == "yes" and st.startswith("mismatch")))
                  for k, v in r.items()]
    y = p.tiles([(f"{r['JNJ']['pd']:.2f}% / {r['CYH']['pd']:.2f}%", "PD, J&J / Community Health"),
                 (f"{r['JNJ']['cushion']:.1f}% / {r['CYH']['cushion']:.1f}%", "equity share of enterprise\nvalue"),
                 (f"{sum(m for _, _, m in val_inputs)}", "valuation inputs that differ\nbetween the two ingestions"),
                 (f"{sum(v['robust'] for v in r.values())} of {len(r)}", "verdicts unchanged across\nnearby thresholds")],
                y + 5)

    ax = p.chart(M, y + 12, 84, 56, "Credit vs market: where each company sits", grid=None)
    j = r["JNJ"]
    ax.axvspan(j["elevated"], 5, color="#fde2d6", lw=0)
    ax.axhspan(0, j["cut"], color="#fde2d6", lw=0, alpha=0.8)
    ax.axvline(j["elevated"], color=INK2, lw=0.8, ls="--")
    ax.axhline(j["cut"], color=INK2, lw=0.8, ls="--")
    short = {"JNJ": "Johnson & Johnson", "CYH": "Community Health"}
    for k, col, dx, dy, ha in (("JNJ", BLUE, 0.15, -5, "left"), ("CYH", ORANGE, 0, 45, "center")):
        ax.scatter(r[k]["mult"], r[k]["cushion"], s=40, color=col, zorder=3)
        ax.text(r[k]["mult"] + dx, r[k]["cushion"] + dy, f"{short[k]}\nPD {r[k]['mult']:.1f}x base\n"
                f"equity {r[k]['cushion']:.1f}% of EV", fontsize=6, va="top", ha=ha)
    ax.text(4.9, 99, "credit elevated", ha="right", va="top", fontsize=6, color=INK2)
    ax.text(0.1, 2, f"market stressed\n(equity < {j['cut']:.0f}% of EV)", ha="left", va="bottom", fontsize=6,
            color=INK2)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 110)
    ax.set_xlabel("PD as a multiple of the base default rate", fontsize=6.3)
    ax.set_ylabel("equity, % of enterprise value", fontsize=6.3)

    ax2 = p.chart(M + 106, y + 12, 76, 56, "PD by assumed population default rate, %")
    xs = [b for b, _ in r["JNJ"]["sens"]]
    w = 0.32
    for off, (k, col) in zip((-w / 2, w / 2), (("JNJ", BLUE), ("CYH", ORANGE))):
        vals = [v for _, v in r[k]["sens"]]
        bars = ax2.bar([x + off for x in xs], vals, w, color=col, label=NAMES[k])
        for b_, v in zip(bars, vals):
            ax2.text(b_.get_x() + b_.get_width() / 2, v + 0.2, f"{v:.2f}", ha="center", fontsize=5.8)
    ax2.set_xticks(xs, [f"{x:.0f}% base rate" for x in xs], fontsize=6.2)
    ax2.legend(frameon=False, fontsize=6, loc="upper left")
    ax2.set_ylim(0, max(v for _, v in r["CYH"]["sens"]) * 1.3)

    y2 = y + 12 + 56 + 12
    p.heading("Why no valuation method anchors either company", M, y2)
    rows = []
    for (mj, why_j), (mc, why_c) in zip(r["JNJ"]["methods"], r["CYH"]["methods"]):
        rows.append([mj, why_j.replace("(threshold", "(limit").replace("terminal value", "TV"),
                     why_c.replace("(threshold", "(limit").replace("terminal value", "TV")])
    y2 = p.table(M, y2 + 5, [("Method", 0, "l"), ("Johnson & Johnson", 40, "l"), ("Community Health Systems", 110, "l")],
                 rows, row_h=5.2, size=6.4)

    tie_rows = []
    for k, v in r.items():
        feeds = [s for _, f, s in v["tie"] if f == "yes"]
        tie_rows.append([NAMES[k], f"{sum(s == 'match' for s in feeds)} of {len(feeds)} match",
                         f"{sum(s == 'missing_both' for s in feeds)} untagged in both", f"Z'' {v['z']:.2f} ({v['zone']})",
                         f"price ${v['price']:,.2f}"])
    p.heading("Data tie-out on valuation inputs (Trellis vs CreditRiskLab)", M, y2 + 4)
    y3 = p.table(M, y2 + 9, [("Company", 0, "l"), ("Valuation inputs", 48, "l"), ("Not tagged", 86, "l"),
                             ("Altman", 124, "l"), ("Market", 156, "l")], tie_rows, row_h=5.2, size=6.4)
    y3 = p.bullets([
        "Both verdicts are SUPPORTS: J&J shows no stress on either signal, Community Health shows stress on both, "
        "and neither verdict moves for cushion thresholds of 15-35% or PD multiples of 1.5-3x.",
        "Community Health exercises cases J&J cannot: an interest tag without which the cost of debt silently falls "
        "to zero, a mean tax rate pushed to 329% by loss years, and a single precedent deal that would otherwise "
        "pass as an anchor. Each is fixed at its source in the upstream repo.",
        "The credit model is small (15 issuers, 10 defaults), so its PD is shown with a domain screen and a base-rate "
        "range rather than as a validated forecast.",
    ], y3 + 3, width=128, size=7)
    p.footer(f"Figures read from docs/reports/JNJ.md and docs/reports/CYH.md (runs of {r['JNJ']['asof']}, rendered "
             "from their manifests; market prices are dated snapshots). Built by scripts/build_overview.py. "
             f"{REPO_URL}", y3)
    p.save(ROOT / "docs")


if __name__ == "__main__":
    main()
