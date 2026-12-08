# Project plan

**Goal:** show the everyday Excel toolkit of a financial / FP&A analyst on the report a bank's
finance team builds every month: *Are we on plan? Which branches and which cost lines are off,
and by how much?*

**Scope:** a deliberately light project — three stages, three small input files, one workbook,
one dashboard. No forecasting, no currency conversion, no machine learning.

**Tooling constraint:** built in **Excel for Mac**. It has Power Query, PivotTables, slicers and
dynamic arrays, but no Power Pivot / Data Model, so there is no DAX: tables are combined in
Power Query and measures are written as formulas and PivotTable fields.

## The bank (fictional)

A retail bank with 12 branches across Czech regions (for example Praha, Brno, Ostrava, Plzeň,
Liberec, Olomouc, Jihlava, České Budějovice, Hradec Králové, Pardubice, Zlín, Karlovy Vary),
financial year **Jan – Dec 2026**, all amounts in **CZK**.

Each branch has a monthly budget and monthly actuals for seven P&L lines:

| Line item | Type | Variance is favourable when |
|---|---|---|
| Interest income | income | actual > budget |
| Fee & commission income | income | actual > budget |
| Staff costs | expense | actual < budget |
| Rent & utilities | expense | actual < budget |
| IT & equipment | expense | actual < budget |
| Marketing | expense | actual < budget |
| Other operating costs | expense | actual < budget |

**Branch profit** = income − expenses.

## Key definitions

* **Budget** — the plan approved at the start of the year: expected income and allowed expenses
  per branch, line item and month.
* **Actual** — what was really earned and spent, from the accounting system.
* **Variance** = actual − budget, in CZK; **variance %** = variance / budget.
* **Favourable / unfavourable** — the sign alone is not enough: more income than planned is good,
  more expense than planned is bad. The dashboard colours by this, not by the sign.
* **YTD** (year to date) — sum from January to the selected month.

## Data

Generated in Python with a fixed seed (stage 1) and committed to the repository — the files are
small, so the workbook works right after cloning.

| File | Grain | Content | Why it is shaped this way |
|---|---|---|---|
| `actuals.csv` | branch × line item × month | actual amount | exported like a Czech accounting system: `;` separator, decimal comma, `dd.mm.yyyy` dates — Power Query has to read it with the Czech locale |
| `budget.csv` | branch × line item | one column per month (Jan … Dec) | the "wide" layout budgets usually arrive in — Power Query unpivots it |
| `branches.csv` | branch | city, region, branch type (flagship / standard / small) | lookup table, merged in Power Query |

A small `line_items` table (type income / expense) lives in the workbook itself.

Approximate size: 12 branches × 7 lines × 12 months ≈ 1,000 actual rows, 84 budget rows.

## Stories hidden in the data (to be found on the dashboard)

* one branch earns consistently less fee income than planned all year;
* a one-off IT cost spike in one branch in one month (equipment replacement);
* a marketing campaign moved from March to April: a "saving" in March, an overspend in April;
* interest income runs above plan in the second half of the year across the network.

## Stages

### Stage 1 — synthetic data ✅
* Python generator (reproducible with a seed) → `data/actuals.csv`, `data/budget.csv`,
  `data/branches.csv`.
* [Data dictionary](data_dictionary.md).
* Deliverables: `scripts/generate_data.py`, `data/*.csv`, `docs/data_dictionary.md`.

### Stage 2 — Power Query and calculations ✅
* Power Query: import the three CSV files (Czech locale for actuals), **unpivot** the budget,
  **merge** branch attributes, **append / merge** actuals and budget into one fact table
  (branch × line item × month × budget × actual). The data folder is a parameter, so the
  workbook can be refreshed on another computer.
* Calculated columns: variance, variance %, favourable / unfavourable flag (`XLOOKUP` on the
  line-item type).
* A few simple checks: row counts, totals of actuals and budget match the source files.
* PivotTables: P&L by month, by branch, by line item; YTD.
* Deliverables: `excel/bank_budget_vs_actual.xlsx` (data, checks and analysis sheets).

### Stage 3 — dashboard and README
* One dashboard sheet:
  * KPI cards — income, expenses, profit, variance vs budget (YTD);
  * budget vs actual by month (chart);
  * branch table with variance and green / red conditional formatting;
  * top variances by line item;
  * slicers: region, branch, month.
* Findings: the hidden stories, written up in the README.
* Screenshots of the dashboard in `assets/` (GitHub cannot preview `.xlsx`), final README.
* Deliverables: finished workbook, `assets/*.png`, README with findings.

## Excel skills shown

| Skill | Where |
|---|---|
| Power Query | CSV import with locale, unpivot, merge, append, parameterised source folder |
| PivotTables | P&L by month / branch / line item, YTD |
| XLOOKUP, dynamic arrays | favourable flag, KPI cards, top-variance list (`SORTBY`, `FILTER`) |
| Conditional formatting | favourable / unfavourable colours, variance thresholds |
| Dashboard with slicers | one-page dashboard driven by region / branch / month slicers |
| Power Pivot / DAX | not used — not available in Excel for Mac |
