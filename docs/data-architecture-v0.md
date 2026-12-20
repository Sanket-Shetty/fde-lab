# FreshCart data architecture: v0 (as-is)

*Status: draft, written in Chapter 7 · Owner: Sanket · Last updated: 2026-11*

## 1. How data flows today

```mermaid
flowchart LR
    subgraph Sources
        APP[(Orders app DB<br/>OLTP)]
        SUP[Supplier API<br/>GreenLeaf Farms]
        LOG[App server logs]
        CRM[Customer list]
    end
    APP -- "daily manual CSV export<br/>(ops team, by email)" --> RAW[/freshcart_raw/ folder<br/>on a laptop/]
    SUP -- "JSON file per day" --> RAW
    LOG -- "app.log copied by hand" --> RAW
    CRM -- "customers.csv" --> RAW
    RAW -- "fde-clean (Python ETL,<br/>run by hand)" --> CLEAN[/data/clean<br/>CSV + report.json/]
    CLEAN -- "imported by hand" --> PBI[Power BI report]
```

## 2. Source inventory

| Source | Owner | Format | Volume (sample) | Arrives | Known issues |
|---|---|---|---|---|---|
| Orders app DB | Engineering | CSV export, 1 file/day | 106 rows / 4 days | Daily, manual | Mixed case, city spellings, blank/NULL amounts, duplicates |
| Supplier API | GreenLeaf Farms | JSON, nested items | 3 deliveries / day | Daily | UTC timestamps, nested lists |
| App logs | Engineering | Text log | 72 lines / day | Ad hoc | Unstructured; slow-API warnings |
| Customers | Ops | CSV | 41 customers | Ad hoc | Missing emails |
| Stores | Ops | CSV | 5 stores | Rarely changes | None known |

## 3. Pipeline characteristics

| Question | Today |
|---|---|
| Processing style | **Batch**, once a day, run by hand |
| ETL or ELT | **ETL**: Python (`fde-clean`) cleans before saving |
| Storage | Files on one laptop; no warehouse, no lake |
| History | None: each export overwrites the last |
| Orchestration | A person remembers to run it |
| Data quality | Pydantic rules + 29 pytest tests; rejects quarantined |
| Latency (event → dashboard) | ~1 day |

## 4. Pain points (to confirm with the customer)

1. Manual exports and imports: one missed email means a missing day.
2. A single laptop is the "data platform": no backup, no access control.
3. No history, so trends and audits are impossible.
4. Analysts can't query the data directly; only the pre-built report exists.
5. Ops wants "orders right now", which a daily batch can't give.

## 5. Questions for the customer

- Who uses the dashboard, for which decisions, and how fresh must it be?
- Can we read the orders database directly (read replica / CDC) instead of CSV exports?
- Where must data live (AWS region, compliance)? Who may see customer emails?

## 6. Direction (v1 target, built through Chapters 8–30)

Sources → **ingestion** (incremental, idempotent) → **S3 data lake** (raw / staging / curated) → **warehouse** (dbt models) → **Power BI** and **APIs**, orchestrated by **Airflow**, with tests and alerts. Streaming only for the "orders right now" view.
