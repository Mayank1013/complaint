# Complaint Predictor (HDFC Life · demo)

Interactive single-page demo that shows how complaints for a **new product** could be projected from complaint patterns across **all existing products**.

> **All data is synthetic and illustrative.** Nothing here is an actual HDFC Life finding. Projections show association, not causation.

## What it shows

- **Observed mode** – Sanchay Par Advantage (existing product): overview, Drivers (one factor at a time → segments → mix check → where to start), risk analysis, five-function mitigation cascade, evidence cuts.
- **Projected mode** – upload an F&U draft (simulated) in **＋ New Analysis**, and the same pages run on a projection for *Guaranteed Income Plus (draft)*. Rates carry ranges, and Evidence gains a **Portfolio analogues** tab (six existing products pooled).
- The sidebar switcher moves between the two at any time.
- Exports (PDF / Excel / CSV) download from the browser.

## Run it

It is one static file. Open `index.html` in a browser (needs internet for the CDN libraries: React, Tailwind, htm, jsPDF, SheetJS).

To host it: GitHub → Settings → Pages → deploy from branch `main`, folder `/ (root)`.

## Repo layout

| Path | What |
| --- | --- |
| `index.html` | The whole app (React + htm + Tailwind via CDN). Data is embedded in the script. |
| `tools/` | Python generators for the synthetic data (numpy). |
| `tests/` | jsdom smoke tests: `cd tests && npm install && npm test`. |

## Regenerating the synthetic data

Run in `tools/`, in this order:

```
python3 gen_observed.py    # joint tables for the observed product  -> joint.json
python3 gen_projected.py   # joint tables for the draft product     -> joint2.json
python3 gen_portfolio.py   # portfolio, extra cuts, analogue pools  -> data2.json
python3 gen_cube.py        # 6-factor cohort cube (needs numba)     -> cube.json
```

`gen_cube.py` reads `joint.json` / `joint2.json` (copy them next to it). It builds a 2,400-cell cube per product: age (5) × region (4) × annual income (5) × first-time/existing (2) × term (3) × channel (4). It reconciles exactly to every one-way cut and to the term × channel table, and prints the cohorts the app will discover.

Every table is built so margins reconcile (policies and complaints sum across all cuts). `data2.json` is pasted into `index.html` as `DATA2` and `cube.json` as `CUBE`; that step is manual for now.

## How Drivers finds segments

Every 1–3 factor cohort over age, region, income, customer type, term and channel is tested (about 1,700 combinations with at least 300 policies). A cohort is flagged when it runs at least 20% above average and, for combinations, at least 15% above what its factors predict alone. Near-duplicates (cell overlap of 60% or more) are dropped, and the rest are ranked by excess complaints. Segments can also be explored in a heatmap of any two factors, or built by hand.

## Known limits

- The F&U upload is simulated: the file is not read, and a sample draft product is always analysed.
- Cascade effect rates (per action) are assumed placeholders, not validated.
- Projection ranges combine analogue sample size with an assumed ±15% product-transfer uncertainty.
- Uses the Tailwind Play CDN, which is fine for a demo but not for production.
