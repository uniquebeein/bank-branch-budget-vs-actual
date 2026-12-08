# Bank Branch Budget vs Actual

Excel analytics project on a fictional Czech retail bank: each month finance compares what its
**12 branches** planned to earn and spend (**budget**) with what really happened (**actual**),
and explains the gaps (**variance**, favourable or unfavourable).

**Stack:** Excel for Mac (Power Query, PivotTables, XLOOKUP, conditional formatting, slicers) ·
Python (data generation only)

> [!NOTE]
> Work in progress. All data is synthetic: the bank, its branches and every number are
> fictional and generated to follow standard budgeting logic.

## Roadmap

| Stage | Content | Status |
|------:|---------|:------:|
| 1 | Synthetic data: actuals, budget, branches + data dictionary | ✅ done |
| 2 | Power Query (load, unpivot, merge) and variance calculations, PivotTables | planned |
| 3 | Dashboard with KPI cards, charts and slicers; screenshots and README | planned |

Details: [project plan](docs/project_plan.md) · [data dictionary](docs/data_dictionary.md).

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
