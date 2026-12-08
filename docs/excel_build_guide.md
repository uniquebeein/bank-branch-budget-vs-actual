# Excel workbook — how it was built

Workbook: [`excel/bank_budget_vs_actual.xlsx`](../excel), built in **Excel for Mac** (16.x).
Excel for Mac has Power Query, PivotTables, slicers and dynamic arrays, but no Power Pivot /
Data Model, so tables are combined in Power Query and every measure is a formula or a
PivotTable field.

| Sheet | Content |
|---|---|
| `Data` | `BudgetVsActual` — the fact table loaded by Power Query + calculated columns |
| `Lists` | `tblLineItems` — line item → income / expense |
| `Checks` | data checks: row counts, blanks, totals against the source files |
| `Analysis` | PivotTables: profit by month with YTD, by branch, branch × line item |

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

Sheet `Analysis` (at A3, H3 and A22), all three built on `BudgetVsActual`. Values: number format with thousands
separator, no decimals.

| PivotTable | Rows | Columns | Values | Check value |
|---|---|---|---|---:|
| **Profit by month** | `month` (grouped by months) | — | `budget_pl`, `actual_pl`, `profit_impact`, `profit_impact` again shown as **Running Total In → month** (= YTD) | YTD after June −921,002; after December +6,253,423 |
| **Profit by branch** | `branch_name`, sorted by `profit_impact` ascending | — | `budget_pl`, `actual_pl`, `profit_impact` | Ostrava −419,560 and Liberec −149,699: the only branches below plan |
| **Branch × line item** | `branch_name` | `line_item` | `profit_impact`, colour scale red → white → green | Ostrava × fee income −1,043,636 and Liberec × IT −1,218,670 are the reddest cells |
