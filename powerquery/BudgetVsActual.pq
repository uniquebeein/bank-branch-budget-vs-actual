// BudgetVsActual: budget and actual side by side, with branch attributes.
// One row per branch x line item x month. Loaded to the sheet "Data".
let
    // Budget is the master grid; actuals are matched on branch, line item and month
    JoinedActuals = Table.NestedJoin(
        Budget, {"branch_id", "line_item", "month"},
        Actuals, {"branch_id", "line_item", "month"},
        "Actuals", JoinKind.LeftOuter
    ),
    ExpandedActuals = Table.ExpandTableColumn(JoinedActuals, "Actuals", {"actual_czk"}),
    JoinedBranches = Table.NestedJoin(ExpandedActuals, {"branch_id"}, Branches, {"branch_id"}, "Branches", JoinKind.LeftOuter),
    ExpandedBranches = Table.ExpandTableColumn(JoinedBranches, "Branches", {"branch_name", "region", "branch_type"}),
    Reordered = Table.SelectColumns(
        ExpandedBranches,
        {"month", "branch_id", "branch_name", "region", "branch_type", "line_item", "budget_czk", "actual_czk"}
    ),
    Sorted = Table.Sort(Reordered, {{"month", Order.Ascending}, {"branch_id", Order.Ascending}, {"line_item", Order.Ascending}})
in
    Sorted
