# Complaint Predictor (HDFC Life · demo)

Interactive single-page demo that shows how complaints for a **new product** could be projected from complaint patterns across **all existing products**.

> **All data is synthetic and illustrative.** Nothing here is an actual HDFC Life finding. Projections show association, not causation.

## What it shows

- **Observed mode** – Sanchay Par Advantage (existing product): overview, a one-screen CEO overview (the headline driver, other single drivers, how they compound), Drivers (**One factor at a time** across Customer, Affordability, Product and Sales; **Combine factors** with the top 3 combinations and a build-your-own chip builder), risk analysis, five-function mitigation cascade, and Evidence by driver (which data was used for each conclusion, plus source data).
- **Projected mode** – upload an F&U draft (simulated) in **＋ New Analysis**, and the same pages run on a projection for *Guaranteed Income Plus (draft)*. Rates carry ranges. Projected numbers appear in Overview, Drivers and Risk only; Evidence always shows the existing-product data behind them, including the six pooled products under **Source data**.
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

The cube above fixes the totals. On load, the app turns it into about 50,000 synthetic policy records (seeded, so the same every time) and gives each one more attributes, drawn from its cell: city tier, language, premium size, premium as a share of income, the age the premium ends, payment mode, sale timing (quarter-end or not), welcome call, early query and app registration. That makes 16 attributes in five groups: Customer, Affordability, Product, Sales and Service. Service attributes (welcome call, payment mode handling, app registration, early query) are not used for discovery or the one-factor view; they only appear as levers. Complaints are placed inside each cell, so every total still reconciles exactly. The extra attributes carry designed effects (for example, no welcome call for first-time buyers, cash payers aged 50+, quarter-end bancassurance sales). They are illustrative, not findings.

Discovery tests every 1–3 attribute cohort (about 25,000 combinations with at least 300 policies). A combination is flagged when it runs at least 25% above average, at least 15% above what its factors predict alone, has a lower confidence bound above average, and each factor adds at least 12% over its parent. Attributes that are functions of each other (for example premium-to-income and income) are never tested together. Early query is treated as a signal, not a cohort. The Drivers page shows only the top three combinations. Near-duplicates are dropped (overlap of 60% or more) and each factor value and persona is capped, so the list stays varied.

For every cohort the app also finds levers: attributes the business can change (premium term, language, channel, sale timing, payment mode, welcome call, app registration). For each lever it takes the best option inside the cohort and counts the complaints that would not have happened if the other options matched it. That is an association, not proof of cause, and the app says so.

Demo data note: shorter premium-paying terms (5–7 yr, 3.3%) complain more than longer ones (11–15 yr, 1.5%).

Test packs: `npm test` in `tests/` renders the app in jsdom in both modes.

## Known limits

- The F&U upload is simulated: the file is not read, and a sample draft product is always analysed.
- Cascade effect rates (per action) are assumed placeholders, not validated.
- Projection ranges combine analogue sample size with an assumed ±15% product-transfer uncertainty.
- Uses the Tailwind Play CDN, which is fine for a demo but not for production.
