<p align="center">
  <img src="assets/dashboard.png" alt="Excel dashboard: KPI cards, profit by month budget vs actual, cumulative profit vs budget, heatmap of profit impact by branch and line item, slicers for branch type, branch and month" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/-Excel_for_Mac-217346?logo=microsoftexcel&logoColor=white" alt="Excel for Mac" />
  <img src="https://img.shields.io/badge/-Power_Query-F2C811" alt="Power Query" />
  <img src="https://img.shields.io/badge/-PivotTables_%26_slicers-217346" alt="PivotTables and slicers" />
  <img src="https://img.shields.io/badge/-Python_(data_only)-3776AB?logo=python&logoColor=white" alt="Python for data generation" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/stages-3%2F3_done-2ea44f" alt="Stages 3 of 3 done" />
  <img src="https://img.shields.io/badge/data_checks-10%2F10_OK-2ea44f" alt="10 of 10 data checks OK" />
  <img src="https://img.shields.io/badge/profit_vs_budget-%2B3.4%25-2a78d6" alt="Profit vs budget +3.4%" />
  <img src="https://img.shields.io/badge/data-synthetic-8a8984" alt="Synthetic data" />
</p>

<p align="center">
  <a href="#key-findings">Key findings</a> ·
  <a href="#dashboard">Dashboard</a> ·
  <a href="#workbook">Workbook</a> ·
  <a href="#data">Data</a> ·
  <a href="#structure">Structure</a>
</p>

> [!NOTE]
> **All data is synthetic.** The bank, its branches and every number are fictional, generated to
> follow standard budgeting logic.

# Bank Branch Budget vs Actual

Excel project on a fictional Czech retail bank: finance compares what its **12 branches**
planned to earn and spend in 2026 (**budget**) with what really happened (**actual**), and
explains the gaps (**variance**, favourable or unfavourable).

```text
accounting export (CSV, Czech format) + wide budget ─► Power Query ─► fact table + formulas ─► checks ─► PivotTables ─► dashboard with slicers
```

| At a glance | |
|---|---|
| Branches | 12 in 12 Czech regions (2 flagship, 6 standard, 4 small) |
| P&L lines | 7: interest and fee income, staff, rent, IT, marketing, other costs |
| Period | Jan – Dec 2026, monthly |
| Fact table | 1,008 rows (branch × line item × month) |
| Data checks | 10, all OK |
| Tool | Excel for Mac: no Power Pivot / DAX, so tables are combined in Power Query and measures are formulas and PivotTable fields |

## Roadmap

| Stage | Content | Status |
|------:|---------|:------:|
| 1 | Synthetic data: actuals, budget, branches + data dictionary | ✅ done |
| 2 | Power Query (load, unpivot, merge) and variance calculations, PivotTables | ✅ done |
| 3 | Dashboard with KPI cards, charts, heatmap and slicers; findings | ✅ done |

Details: [project plan](docs/project_plan.md) · [data dictionary](docs/data_dictionary.md) ·
[how the workbook was built](docs/excel_build_guide.md).

## Key findings

The network ended 2026 **6.3 M CZK above budget** (profit 192.0 M vs 185.8 M, **+3.4 %**):
income +7.8 M (+1.7 %), expenses +1.5 M (+0.6 %, unfavourable).

1. **The whole beat comes from interest rates.** Interest income was 9.2 M above plan, 8.3 M of
   it in July – December, when rates stayed higher than the budget assumed. Without it the
   network would be about 3 M *below* budget.
2. **Year to date, the bank was below plan from June to August** (−0.9 M after June). Two
   things pushed it down: the spring marketing campaign moved from March to April (a "saving"
   of −68 % in March, then +200 % in April), and a one-off IT spend in Liberec in June.
3. **Ostrava has a structural problem.** Fee and commission income was **about 14 % below plan
   all year** (−1.04 M). Ostrava is the worst branch, −0.42 M below budget, even
   though it also gained from interest rates.
4. **Liberec's miss is a one-off.** It is −0.15 M below budget only because of an ATM and
   workstation replacement in June (IT −1.22 M vs plan); its other lines together are +1.07 M
   above plan.
5. **The other ten branches beat their budget**, Brno (+1.9 M) and Praha (+1.3 M) the most.

**Recommendations:** ask Ostrava to explain the fee shortfall (lost clients? a product
withdrawn?); report Liberec's IT replacement as a one-off, or budget equipment replacement
separately; phase the marketing budget by the month campaigns actually run; and set next year's
interest-income budget on current rates, not on this year's plan.

## Dashboard

One sheet, `Dashboard`. Three slicers on the left (**branch type, branch, month**) filter
every number, chart and the heatmap at once: they are connected to all six PivotTables, which
share one pivot cache.

| Element | Question it answers | How it is built |
|---|---|---|
| 4 KPI cards | Are we on plan? | `GETPIVOTDATA` from `ptKPI`; number formats colour the variance green / red, reversed for expenses |
| Profit by month: budget vs actual | Which months missed? | PivotChart, clustered columns |
| Profit vs budget, cumulative (YTD) | When did we fall behind and recover? | PivotChart on a **Running Total In** field |
| Heatmap branch × line item | Which branch, which line? | PivotTable sorted by total, 3-colour scale, thousand CZK |

Filtered to **Ostrava**: the fee-income shortfall (−1,044k) is the whole story, and the YTD line
never gets back above zero.

<p align="center">
  <img src="assets/dashboard_ostrava.png" alt="Dashboard filtered to the Ostrava branch: profit 0.4 M below budget, fee and commission income 1,044 thousand CZK below plan" width="85%" />
</p>

## Workbook

[`excel/bank_budget_vs_actual.xlsx`](excel), built in Excel for Mac
([step by step](docs/excel_build_guide.md)). GitHub cannot preview `.xlsx`; download it and open
it in Excel (Power Query needs the `data/` folder path, see the guide).

| Sheet | Content |
|---|---|
| `Dashboard` | KPI cards, two PivotCharts, heatmap, three slicers |
| `Data` | `BudgetVsActual`: 1,008 rows loaded by Power Query ([M code](powerquery)) + 7 calculated columns (XLOOKUP, variance, profit impact, favourable / unfavourable) |
| `Lists` | `tblLineItems`: line item → income / expense |
| `Checks` | 10 data checks against the source files, all OK |
| `Analysis` | PivotTables: profit by month with YTD, by branch, KPI block, chart sources |

| Excel skill | Where |
|---|---|
| Power Query | CSV import with the Czech locale, unpivot of the wide budget, merges, folder path as a query |
| Formulas | `XLOOKUP`, structured references, `GETPIVOTDATA`, `UNIQUE`, `COUNTBLANK` / `COUNTIF` checks |
| PivotTables | grouping by month, Running Total In (YTD), sorting by value |
| Conditional formatting | colour-scale heatmap, OK / CHECK flags, colour in custom number formats |
| Dashboard | PivotCharts, slicers connected to all PivotTables |

## Data

Three small CSV files in [`data/`](data), made by
[`scripts/generate_data.py`](scripts/generate_data.py) (Python standard library only, fixed seed):

| File | Rows | What it is |
|---|---:|---|
| `branches.csv` | 12 | branches: city, region, type |
| `budget.csv` | 84 | 2026 budget, one column per month (wide layout) |
| `actuals.csv` | 1,008 | monthly actuals as a Czech accounting export: `;`, decimal comma, `dd.mm.yyyy` |

To regenerate them:

```bash
python3 scripts/generate_data.py
```

## Structure

```text
data/                 branches.csv, budget.csv, actuals.csv
scripts/              generate_data.py (synthetic data, seed 42)
powerquery/           M code of the five Power Query queries
excel/                bank_budget_vs_actual.xlsx
assets/               dashboard images for this README
docs/                 project plan, data dictionary, workbook build guide
```

<p align="center"><sub>Built as a data analyst portfolio project · Excel · Power Query · PivotTables</sub></p>
