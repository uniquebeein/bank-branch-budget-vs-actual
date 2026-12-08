// Branches: lookup table of the 12 branches (load: connection only).
let
    Source = Csv.Document(
        File.Contents(DataFolder & "branches.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    ChangedTypes = Table.TransformColumnTypes(
        PromotedHeaders,
        {{"branch_id", type text}, {"branch_name", type text}, {"region", type text}, {"branch_type", type text}}
    )
in
    ChangedTypes
