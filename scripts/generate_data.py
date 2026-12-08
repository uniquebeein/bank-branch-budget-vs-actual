"""Generate the synthetic data for the bank branch budget vs actual project.

Writes three CSV files to data/:

* branches.csv - 12 branches of a fictional Czech retail bank (lookup table)
* budget.csv   - the approved 2026 budget in the "wide" layout: one column per month
* actuals.csv  - monthly actuals exported like a Czech accounting system:
                 ';' separator, decimal comma, dd.mm.yyyy dates

Only the Python standard library is used. The output is reproducible: the same
seed always gives the same files.

Usage:
    python3 scripts/generate_data.py            # default seed 42
    python3 scripts/generate_data.py --seed 7
"""

from __future__ import annotations

import argparse
import calendar
import csv
import random
from pathlib import Path

YEAR = 2026
MONTHS = list(range(1, 13))
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# branch_id, branch_name, region, branch_type
BRANCHES = [
    ("BR01", "Praha", "Prague", "flagship"),
    ("BR02", "Brno", "South Moravian", "flagship"),
    ("BR03", "Ostrava", "Moravian-Silesian", "standard"),
    ("BR04", "Plzeň", "Plzeň", "standard"),
    ("BR05", "Liberec", "Liberec", "standard"),
    ("BR06", "Olomouc", "Olomouc", "standard"),
    ("BR07", "České Budějovice", "South Bohemian", "standard"),
    ("BR08", "Hradec Králové", "Hradec Králové", "standard"),
    ("BR09", "Jihlava", "Vysočina", "small"),
    ("BR10", "Pardubice", "Pardubice", "small"),
    ("BR11", "Zlín", "Zlín", "small"),
    ("BR12", "Karlovy Vary", "Karlovy Vary", "small"),
]

# How big a branch of each type is, relative to a standard branch.
TYPE_SCALE = {"flagship": 2.0, "standard": 1.0, "small": 0.6}

# line item -> (monthly amount of a standard branch in CZK, noise of actuals vs budget)
LINE_ITEMS = {
    "Interest income": (2_400_000, 0.03),
    "Fee & commission income": (650_000, 0.04),
    "Staff costs": (1_100_000, 0.02),
    "Rent & utilities": (280_000, 0.015),
    "IT & equipment": (160_000, 0.06),
    "Marketing": (90_000, 0.08),
    "Other operating costs": (120_000, 0.07),
}

# Planned seasonality, built into the budget (month -> multiplier).
SEASONALITY = {
    "Fee & commission income": {12: 1.15},           # Christmas card spending
    "Rent & utilities": {1: 1.12, 2: 1.10, 12: 1.08},  # heating
    "Marketing": {3: 3.0, 9: 2.5},                   # spring and autumn campaigns
}

# The stories hidden in the actuals (see docs/project_plan.md).
FEE_SHORTFALL_BRANCH = "BR03"   # Ostrava: fee income about 15 % below plan all year
FEE_SHORTFALL_FACTOR = 0.85
IT_SPIKE_BRANCH = "BR05"        # Liberec: ATM and workstation replacement
IT_SPIKE_MONTH = 6
IT_SPIKE_AMOUNT = 1_250_000
CAMPAIGN_PLANNED_MONTH = 3      # spring campaign budgeted in March ...
CAMPAIGN_ACTUAL_MONTH = 4       # ... but run in April
# Interest rates stayed higher than planned: interest income above plan from July.
INTEREST_UPLIFT = {7: 1.03, 8: 1.04, 9: 1.05, 10: 1.06, 11: 1.07, 12: 1.08}


def month_key(month: int) -> str:
    return f"{YEAR}-{month:02d}"


def build_budget(rng: random.Random) -> dict[tuple[str, str, int], int]:
    """Budget per (branch, line item, month), rounded to whole thousands of CZK."""
    budget = {}
    for branch_id, _, _, branch_type in BRANCHES:
        # Each branch is a bit different, even within one type.
        branch_scale = TYPE_SCALE[branch_type] * rng.uniform(0.9, 1.1)
        for item, (base, _) in LINE_ITEMS.items():
            for month in MONTHS:
                season = SEASONALITY.get(item, {}).get(month, 1.0)
                amount = base * branch_scale * season
                budget[(branch_id, item, month)] = round(amount, -3)
    return budget


def build_actuals(
    rng: random.Random, budget: dict[tuple[str, str, int], int]
) -> dict[tuple[str, str, int], float]:
    """Actuals = budget + random noise + the hidden stories, in CZK with hellers."""
    actuals = {}
    for (branch_id, item, month), planned in budget.items():
        base = planned

        if item == "Marketing" and month == CAMPAIGN_PLANNED_MONTH:
            # The campaign did not happen in March: only the usual monthly spend.
            base = budget[(branch_id, item, 1)]
        elif item == "Marketing" and month == CAMPAIGN_ACTUAL_MONTH:
            # ... it happened in April instead.
            base = budget[(branch_id, item, CAMPAIGN_PLANNED_MONTH)]

        noise = LINE_ITEMS[item][1]
        amount = base * (1 + rng.gauss(0, noise))

        if item == "Fee & commission income" and branch_id == FEE_SHORTFALL_BRANCH:
            amount *= FEE_SHORTFALL_FACTOR
        if item == "Interest income":
            amount *= INTEREST_UPLIFT.get(month, 1.0)
        if item == "IT & equipment" and (branch_id, month) == (IT_SPIKE_BRANCH, IT_SPIKE_MONTH):
            amount += IT_SPIKE_AMOUNT

        actuals[(branch_id, item, month)] = round(amount, 2)
    return actuals


def write_branches(path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["branch_id", "branch_name", "region", "branch_type"])
        writer.writerows(BRANCHES)


def write_budget(path: Path, budget: dict[tuple[str, str, int], int]) -> None:
    """Wide layout: one row per branch and line item, one column per month."""
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["branch_id", "line_item"] + [month_key(m) for m in MONTHS])
        for branch_id, *_ in BRANCHES:
            for item in LINE_ITEMS:
                writer.writerow(
                    [branch_id, item] + [int(budget[(branch_id, item, m)]) for m in MONTHS]
                )


def czech_number(value: float) -> str:
    """1234567.8 -> '1234567,80' (decimal comma, no thousands separator)."""
    return f"{value:.2f}".replace(".", ",")


def write_actuals(path: Path, actuals: dict[tuple[str, str, int], float]) -> None:
    """Long layout, Czech export conventions; the date is the last day of the month."""
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";", lineterminator="\n")
        writer.writerow(["branch_id", "line_item", "period_end", "amount_czk"])
        for month in MONTHS:
            last_day = calendar.monthrange(YEAR, month)[1]
            period_end = f"{last_day:02d}.{month:02d}.{YEAR}"
            for branch_id, *_ in BRANCHES:
                for item in LINE_ITEMS:
                    amount = actuals[(branch_id, item, month)]
                    writer.writerow([branch_id, item, period_end, czech_number(amount)])


def print_summary(budget: dict, actuals: dict) -> None:
    """Totals and the hidden stories, so the output can be checked at a glance."""
    income = [i for i in LINE_ITEMS if i.endswith("income")]

    def total(data: dict, items=None, branch=None, month=None) -> float:
        return sum(
            v
            for (b, i, m), v in data.items()
            if (items is None or i in items)
            and (branch is None or b == branch)
            and (month is None or m == month)
        )

    def profit(data: dict) -> float:
        return total(data, items=income) - total(data, items=set(LINE_ITEMS) - set(income))

    def line(label: str, planned: float, actual: float) -> None:
        var = actual - planned
        print(f"  {label:<38}{planned:>16,.0f}{actual:>16,.0f}{var:>+14,.0f}{var / planned:>+9.1%}")

    print(f"\n  {'':<38}{'budget':>16}{'actual':>16}{'variance':>14}{'%':>9}")
    line("Income, full year", total(budget, items=income), total(actuals, items=income))
    line("Profit, full year", profit(budget), profit(actuals))
    print("  Hidden stories:")
    line(
        "Ostrava fee income, full year",
        total(budget, items={"Fee & commission income"}, branch=FEE_SHORTFALL_BRANCH),
        total(actuals, items={"Fee & commission income"}, branch=FEE_SHORTFALL_BRANCH),
    )
    line(
        "Liberec IT & equipment, June",
        total(budget, items={"IT & equipment"}, branch=IT_SPIKE_BRANCH, month=IT_SPIKE_MONTH),
        total(actuals, items={"IT & equipment"}, branch=IT_SPIKE_BRANCH, month=IT_SPIKE_MONTH),
    )
    for month, name in ((3, "March"), (4, "April")):
        line(
            f"Marketing, all branches, {name}",
            total(budget, items={"Marketing"}, month=month),
            total(actuals, items={"Marketing"}, month=month),
        )
    for months, name in ((range(1, 7), "Jan-Jun"), (range(7, 13), "Jul-Dec")):
        line(
            f"Interest income, {name}",
            sum(total(budget, items={"Interest income"}, month=m) for m in months),
            sum(total(actuals, items={"Interest income"}, month=m) for m in months),
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    budget = build_budget(rng)
    actuals = build_actuals(rng, budget)

    DATA_DIR.mkdir(exist_ok=True)
    write_branches(DATA_DIR / "branches.csv")
    write_budget(DATA_DIR / "budget.csv", budget)
    write_actuals(DATA_DIR / "actuals.csv", actuals)

    print(f"Wrote to {DATA_DIR}:")
    print(f"  branches.csv  {len(BRANCHES)} rows")
    print(f"  budget.csv    {len(budget) // len(MONTHS)} rows x {len(MONTHS)} month columns")
    print(f"  actuals.csv   {len(actuals)} rows")
    print_summary(budget, actuals)


if __name__ == "__main__":
    main()
