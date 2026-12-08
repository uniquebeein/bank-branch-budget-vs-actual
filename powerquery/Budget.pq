// Budget: the wide budget (one column per month) turned into one row per
// branch x line item x month (load: connection only).
let
    Source = Csv.Document(
        File.Contents(DataFolder & "budget.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    // Wide -> long: the 12 month columns become two columns, month and budget_czk
    Unpivoted = Table.UnpivotOtherColumns(PromotedHeaders, {"branch_id", "line_item"}, "month", "budget_czk"),
    // "2026-03" -> 1 March 2026
    MonthAsDate = Table.TransformColumns(Unpivoted, {{"month", each Date.FromText(_ & "-01"), type date}}),
    ChangedTypes = Table.TransformColumnTypes(
        MonthAsDate,
        {{"branch_id", type text}, {"line_item", type text}, {"budget_czk", type number}}
    )
in
    ChangedTypes
