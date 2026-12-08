// Actuals: the Czech accounting export (';', decimal comma, dd.mm.yyyy),
// one row per branch x line item x month (load: connection only).
let
    Source = Csv.Document(
        File.Contents(DataFolder & "actuals.csv"),
        [Delimiter = ";", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // Read the date and the amount with the Czech locale: "31.01.2026" and "5031195,34"
    ChangedTypesCzech = Table.TransformColumnTypes(
        PromotedHeaders,
        {{"period_end", type date}, {"amount_czk", type number}},
        "cs-CZ"
    ),
    ChangedTypes = Table.TransformColumnTypes(ChangedTypesCzech, {{"branch_id", type text}, {"line_item", type text}}),
    // Month key that matches the budget: last day of the month -> first day of the month
    AddedMonth = Table.AddColumn(ChangedTypes, "month", each Date.StartOfMonth([period_end]), type date),
    Renamed = Table.RenameColumns(AddedMonth, {{"amount_czk", "actual_czk"}}),
    Selected = Table.SelectColumns(Renamed, {"branch_id", "line_item", "month", "actual_czk"})
in
    Selected
