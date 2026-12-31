# Power BI on FreshCart's numbers

| Way | When | What you need |
|---|---|---|
| CSV in the browser | A quick report, also on a Mac | "Download as CSV" in the dashboard |
| Metrics API | People without database access | Power BI Desktop (Windows), `powerbi/revenue.pq` |
| Postgres, schema `analytics` | The data team's own reports | Power BI Desktop, a read-only database user |

## CSV in the browser
1. Dashboard, tab Revenue: Download as CSV.
2. app.powerbi.com, a workspace: New item, Semantic model, CSV, Upload file.
3. Create a report, and check the total first: November 2026 is 596,401.36.

## Metrics API (Power BI Desktop)
1. Transform data, Manage Parameters: two text parameters, `ApiUrl` and `ApiKey`.
2. New blank query, Advanced Editor: paste `powerbi/revenue.pq`, name it `revenue`.
3. Credentials: Anonymous (the key travels in the header).
4. Add the measures from `powerbi/measures.dax`, one by one.
5. Check the total: November 2026 is 596,401.36.

`http://localhost:8000` works only when Power BI runs on the same computer as the API.
The Power BI website can refresh this query only when the API has a public address (chapter 22).
Everyone who can edit the report can read `ApiKey`. Give Power BI its own key.
