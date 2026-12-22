# FreshCart analytics data model: v1 (star schema)

Postgres 16, database `freshcart`, schema `dw`. Built in Chapter 9 from the `app` tables with `sql/dw/01`–`05`.

## Star schema

```mermaid
erDiagram
    DIM_DATE ||--o{ FCT_ORDERS : "date_key"
    DIM_CUSTOMER ||--o{ FCT_ORDERS : "customer_key"
    DIM_STORE ||--o{ FCT_ORDERS : "store_key"
    DIM_DATE ||--o{ FCT_DELIVERY_LINES : "date_key"
    DIM_STORE ||--o{ FCT_DELIVERY_LINES : "store_key"
    FCT_ORDERS { bigint order_id PK
                 int date_key FK
                 int customer_key FK
                 int store_key FK
                 text status
                 numeric amount
                 numeric delivered_revenue }
    FCT_DELIVERY_LINES { text delivery_id PK
                         text sku PK
                         int date_key FK
                         int store_key FK
                         int quantity
                         numeric unit_cost
                         numeric line_cost }
    DIM_DATE { int date_key PK
               date full_date
               text day_name
               bool is_weekend
               text month_name
               int year }
    DIM_CUSTOMER { int customer_key PK
                   text customer_id
                   text city
                   text email
                   date valid_from
                   date valid_to
                   bool is_current }
    DIM_STORE { int store_key PK
                text store_id UK
                text city
                text region }
```

## Facts and their grain

| Fact table | Grain (one row per…) | Measures | Dimensions |
|---|---|---|---|
| `fct_orders` | order | `amount`, `delivered_revenue` (additive) | date, customer (as it was), store; `order_id` is degenerate |
| `fct_delivery_lines` | SKU per supplier delivery | `quantity`, `unit_cost`, `line_cost` | date (store's local day, IST), store |

## Bus matrix (conformed dimensions)

| Business process | dim_date | dim_store | dim_customer |
|---|---|---|---|
| Customer orders | ✓ | ✓ | ✓ |
| Supplier deliveries | ✓ | ✓ | |

Both facts share `dim_date` and `dim_store`, so they can be compared ("drilled across") by store and day: aggregate each fact to that grain first, then join. Never join two facts directly (fan-out).

## Dimensions and change handling

| Dimension | Keys | Changes |
|---|---|---|
| `dim_date` | `date_key` = YYYYMMDD | generated, 2026–2027 |
| `dim_store` | surrogate `store_key`, natural `store_id` | SCD Type 1 (overwrite) |
| `dim_customer` | surrogate `customer_key` (one per version), natural `customer_id` | `city`: **SCD Type 2** (`valid_from`, `valid_to`, `is_current`); `email`: Type 1 |

Facts join to the customer version valid on the order date: `order_date >= valid_from AND order_date < valid_to`.

## Metric definitions (single source of truth)

| Metric | Definition |
|---|---|
| Orders | count of orders, any status |
| Revenue | sum of `amount` for `status = 'delivered'` |
| Average order value | revenue ÷ delivered orders **with a known amount** (not additive: never average the averages) |
| Cancel rate | cancelled orders ÷ all orders |

SQL: `dw.metrics_store_day`. Wide, join-free version for tools: `dw.obt_orders`.

## Power BI mapping
Import the dims and facts (not the OBT), relate each dim to the facts one-to-many with single-direction filters, mark `dim_date` as the date table, and recreate the metrics above as DAX measures.
