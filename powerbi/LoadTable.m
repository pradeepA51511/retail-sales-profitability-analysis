(tableName as text) as table =>
let
    Source = Csv.Document(File.Contents(DataFolder & "\" & tableName & ".csv"),
        [Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
    Types = List.Transform(Table.ColumnNames(Headers), (col) => {col,
        if List.Contains({"OrderDate","ShipDate","FirstOrder","LastOrder"},col) then type date
        else if List.Contains({"RowID","Year","Interior","Quantity","ProductKey","CustomerKey","GeographyKey"},col) then Int64.Type
        else if List.Contains({"Sales","Profit","Discount"},col) then type number
        else type text}),
    Result = Table.TransformColumnTypes(Headers,Types,"en-US")
in Result
