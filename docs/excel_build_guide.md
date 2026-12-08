# Excel workbook — how it was built

Workbook: [`excel/bank_budget_vs_actual.xlsx`](../excel), built in **Excel for Mac** (16.x).
Excel for Mac has Power Query, PivotTables, slicers and dynamic arrays, but no Power Pivot /
Data Model, so tables are combined in Power Query and every measure is a formula or a
PivotTable field.

| Sheet | Content |
|---|---|
| `Dashboard` | KPI cards, two PivotCharts, heatmap, three slicers |
| `Data` | `BudgetVsActual` — the fact table loaded by Power Query + calculated columns |
| `Lists` | `tblLineItems` — line item → income / expense |
| `Checks` | data checks: row counts, blanks, totals against the source files |
| `Analysis` | PivotTables: profit by month with YTD, by branch, KPI block, chart sources |

## 1. Power Query

Five queries; their M code is in [`powerquery/`](../powerquery), one file per query.

```text
branches.csv ─► Branches ─────────────────────────┐
budget.csv   ─► Budget   (unpivot 12 month columns) ├─► BudgetVsActual ─► sheet "Data"
actuals.csv  ─► Actuals  (Czech locale)           ─┘
                DataFolder (path of the data folder, used by the three file queries)
```

| Query | Load to | What it does |
|---|---|---|
| `DataFolder` | connection only | text: the folder with the CSV files, ending with `/` |
| `Branches` | connection only | reads `branches.csv`, sets text types |
| `Budget` | connection only | reads `budget.csv`, **unpivots** the 12 month columns into `month` + `budget_czk`, turns `2026-03` into the date 1 Mar 2026 |
| `Actuals` | connection only | reads `actuals.csv` with `;` and the **Czech locale** (`cs-CZ`) so `31.01.2026` is a date and `5031195,34` a number; month = first day of the month |
| `BudgetVsActual` | table on sheet `Data` | **merges** actuals onto the budget by branch + line item + month, then merges branch name, region and type |

Steps in Excel for Mac:

1. **Data → Get Data (Power Query) → Text/CSV**, pick `data/branches.csv`, **Transform Data**.
2. In the Power Query editor: **Advanced Editor**, replace the code with
   [`Branches.pq`](../powerquery/Branches.pq), rename the query to `Branches`.
3. Create `DataFolder` (Home → New Source → Blank Query, or right-click a query → **Duplicate**),
   paste [`DataFolder.pq`](../powerquery/DataFolder.pq) and put in the real path of the `data/`
   folder.
4. In the same way create `Budget`, `Actuals` and `BudgetVsActual` from their `.pq` files.
5. **Close & Load To…**: `BudgetVsActual` → Table on a new sheet `Data`; the other four →
   **Only Create Connection**.

The result: table `BudgetVsActual`, **1,008 rows**, 8 columns
(`month`, `branch_id`, `branch_name`, `region`, `branch_type`, `line_item`, `budget_czk`,
`actual_czk`).

To use the workbook on another computer, change only the path in `DataFolder` and press
**Data → Refresh All**.

## 2. Line items and calculated columns

Sheet `Lists`, table **`tblLineItems`**:

| line_item | line_type |
|---|---|
| Interest income | income |
| Fee & commission income | income |
| Staff costs | expense |
| Rent & utilities | expense |
| IT & equipment | expense |
| Marketing | expense |
| Other operating costs | expense |

Calculated columns added to the right of the `BudgetVsActual` table. They stay and fill down
when Power Query refreshes the table.

| Column | Formula | Meaning |
|---|---|---|
| `line_type` | `=XLOOKUP([@line_item], tblLineItems[line_item], tblLineItems[line_type], "?")` | income or expense |
| `budget_pl` | `=IF([@line_type]="income", 1, -1) * [@budget_czk]` | budget with P&L sign: income +, expense − |
| `actual_pl` | `=IF([@line_type]="income", 1, -1) * [@actual_czk]` | actual with P&L sign |
| `variance_czk` | `=[@actual_czk] - [@budget_czk]` | actual − budget |
| `variance_pct` | `=IF([@budget_czk]=0, "", [@variance_czk] / [@budget_czk])` | variance as % of budget |
| `profit_impact` | `=[@actual_pl] - [@budget_pl]` | effect on profit: **+ is good, − is bad** for both income and expense |
| `status` | `=IF([@profit_impact] >= 0, "Favourable", "Unfavourable")` | favourable / unfavourable |

Why two kinds of variance: `variance_czk` answers *"how far from plan?"* in the line's own
direction (+20,000 on staff costs = spent 20,000 more); `profit_impact` answers *"good or bad
for the bank?"* (−20,000 = profit 20,000 lower). Sums of `budget_pl` and `actual_pl` are profit.

## 3. Checks

Sheet `Checks`: each row compares the workbook with a value computed from the source CSV files
by a separate script. `Result` = `OK` when they match, coloured green / red with conditional
formatting.

| Check | Formula | Expected |
|---|---|---:|
| Rows | `=ROWS(BudgetVsActual)` | 1,008 |
| Branches | `=COUNTA(UNIQUE(BudgetVsActual[branch_id]))` | 12 |
| Months | `=COUNTA(UNIQUE(BudgetVsActual[month]))` | 12 |
| Rows without actual | `=COUNTBLANK(BudgetVsActual[actual_czk])` | 0 |
| Rows without branch | `=COUNTBLANK(BudgetVsActual[branch_name])` | 0 |
| Unknown line items | `=COUNTIF(BudgetVsActual[line_type], "?")` | 0 |
| Total budget, CZK | `=SUM(BudgetVsActual[budget_czk])` | 705,632,000.00 |
| Total actual, CZK | `=SUM(BudgetVsActual[actual_czk])` | 714,882,010.29 |
| Budget profit, CZK | `=SUM(BudgetVsActual[budget_pl])` | 185,792,000.00 |
| Actual profit, CZK | `=SUM(BudgetVsActual[actual_pl])` | 192,045,422.95 |

The sheet is a plain range with columns `Check`, `Expected`, `Actual`, `Result`;
`Result` in row 2 is `=IF(ROUND(C2 - B2, 2) = 0, "OK", "CHECK")`, and so on for each row.

## 4. PivotTables

Sheet `Analysis` (at A3 and H3; the third was later moved to the dashboard as the heatmap),
all built on `BudgetVsActual`. Values: number format with thousands
separator, no decimals.

| PivotTable | Rows | Columns | Values | Check value |
|---|---|---|---|---:|
| **Profit by month** | `month` (grouped by months) | — | `budget_pl`, `actual_pl`, `profit_impact`, `profit_impact` again shown as **Running Total In → month** (= YTD) | YTD after June −921,002; after December +6,253,423 |
| **Profit by branch** | `branch_name`, sorted by `profit_impact` ascending | — | `budget_pl`, `actual_pl`, `profit_impact` | Ostrava −419,560 and Liberec −149,699: the only branches below plan |
| **Branch × line item** | `branch_name` | `line_item` | `profit_impact`, colour scale red → white → green | Ostrava × fee income −1,043,636 and Liberec × IT −1,218,670 are the reddest cells |

## 5. Dashboard

Sheet `Dashboard`, gridlines and headings off, zoom 85 %. All PivotTables are built on the same
table, so they share **one pivot cache**: that is what lets one slicer filter all of them.

```text
 slicers        │  title
 Branch type    │  [Income] [Expenses] [Profit] [Profit vs budget]      ← KPI cards
 Branch         │  Profit by month: budget vs actual │ Profit vs budget, cumulative (YTD)
 Month          │  Heatmap: profit impact, branch × line item
```

### KPI cards

A small PivotTable `ptKPI` on `Analysis` (N3): rows `line_type`, values `budget_czk` and
`actual_czk` renamed **Budget** and **Actual**. Next to it, a block that reads it with
`GETPIVOTDATA`, so it follows the slicers:

| Row | Budget | Actual | Variance | Variance % |
|---|---|---|---|---|
| Income | `=GETPIVOTDATA("Budget",$N$3,"line_type","income")` | `=GETPIVOTDATA("Actual",$N$3,"line_type","income")` | `=P11-O11` | `=Q11/O11` |
| Expenses | same with `"expense"` | same with `"expense"` | `=P12-O12` | `=Q12/O12` |
| Profit | `=O11-O12` | `=P11-P12` | `=P13-O13` | `=Q13/O13` |

Each card is two merged cells, four rows: label, big number, budget, variance.

| Card | Big number | Second line | Third line |
|---|---|---|---|
| Income | `=Analysis!P11` | `="Budget "&TEXT(Analysis!O11,"#,##0.0,,")&" M"` | `=Analysis!R11` |
| Expenses | `=Analysis!P12` | same with `O12` | `=Analysis!R12` |
| Profit | `=Analysis!P13` | same with `O13` | `=Analysis!R13` |
| Profit vs budget | `=Analysis!Q13` | text | `=IF(Analysis!R13>=0,"above budget","below budget")` |

The colours come from **custom number formats** (Format Cells → Number → Custom), no
conditional formatting needed:

| Format | Used for |
|---|---|
| `#,##0.0,," M"` | big numbers: 192045423 → `192.0 M` (each `,` at the end divides by 1,000) |
| `[Color10]+0.0%" vs budget";[Red]-0.0%" vs budget"` | income and profit variance: + green, − red |
| `[Red]+0.0%" vs budget";[Color10]-0.0%" vs budget"` | expense variance: reversed, spending more is bad |
| `[Color10]+#,##0.0,," M";[Red]-#,##0.0,," M"` | profit vs budget card |

### Charts

PivotTables `ptChartMonth` (N17) and `ptChartYTD` (R17) on `Analysis`, each with a
**PivotChart** (PivotTable Analyze → PivotChart), moved to the dashboard
(Chart Design → Move Chart → Object in `Dashboard`).

| Chart | PivotTable | Type | Formatting |
|---|---|---|---|
| Profit by month: budget vs actual | rows `month`; values `budget_pl` (Budget), `actual_pl` (Actual) | clustered column | budget grey, actual blue `#2a78d6`, field buttons hidden |
| Profit vs budget, cumulative (YTD) | rows `month`; value `profit_impact` shown as **Running Total In → month** | line | axis in `M`, labels at the bottom so they stay readable when the line goes below zero |

### Heatmap

PivotTable `ptHeatmap` (Dashboard E27): rows `branch_name`, columns `line_item`, values
`profit_impact`, number format `#,##0,"k";-#,##0,"k";0` (thousand CZK). Rows sorted by
`profit_impact` ascending, so the worst branches are on top. **Conditional Formatting → Color
Scales** red – white – green. In PivotTable Options, *Autofit column widths on update* is off so
the layout does not jump when a slicer changes.

### Slicers

PivotTable Analyze → **Insert Slicer** → `branch_type`, `branch_name`, `month`. Then for each
slicer: right-click → **Report Connections** → tick all six PivotTables. Check: pick Ostrava in
the Branch slicer, the cards show income 34.7 M and profit −0.4 M vs budget, and the reddest
heatmap cell is fee income −1,044k.
