// Power Query: daily revenue from our metrics API.
// Needs two text parameters: ApiUrl (https://...) and ApiKey. Credentials: Anonymous.
let
    // The API gives at most 92 days per call, so ask month by month.
    FirstMonth = #date(2026, 10, 1),
    Months = List.Generate(
        () => FirstMonth,
        each _ <= Date.From(DateTime.LocalNow()),
        each Date.AddMonths(_, 1)
    ),
    GetMonth = (month as date) as list =>
        Json.Document(
            Web.Contents(
                ApiUrl,
                [
                    RelativePath = "v1/revenue",
                    Query = [
                        start = Date.ToText(month, "yyyy-MM-dd"),
                        end = Date.ToText(Date.EndOfMonth(month), "yyyy-MM-dd")
                    ],
                    Headers = [#"X-API-Key" = ApiKey]
                ]
            )
        )[days],
    Days = List.Combine(List.Transform(Months, GetMonth)),
    AsTable = Table.FromRecords(
        Days,
        {"order_date", "store_city", "orders", "delivered_orders", "revenue_inr"}
    ),
    // Money comes as text with a dot, so read it the en-US way on every computer.
    Typed = Table.TransformColumnTypes(
        AsTable,
        {
            {"order_date", type date},
            {"store_city", type text},
            {"orders", Int64.Type},
            {"delivered_orders", Int64.Type},
            {"revenue_inr", Currency.Type}
        },
        "en-US"
    )
in
    Typed
