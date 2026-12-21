# FreshCart app database (OLTP): v1

Postgres 16, database `freshcart`, schema `app`. Built in Chapter 8 from `sql/schema.sql`.

```mermaid
erDiagram
    STORES ||--o{ ORDERS : "fulfils"
    CUSTOMERS ||--o{ ORDERS : "places"
    ORDERS ||--|{ ORDER_ITEMS : "contains"
    PRODUCTS ||--o{ ORDER_ITEMS : "appears in"
    STORES { text store_id PK
             text city
             date opened_on }
    CUSTOMERS { text customer_id PK
                text name
                text email UK
                text city
                date signup_date }
    PRODUCTS { text sku PK
               text name
               numeric unit_price }
    ORDERS { bigint order_id PK
             date order_date
             text customer_id FK
             text store_id FK
             text status
             numeric amount }
    ORDER_ITEMS { bigint order_id PK, FK
                  text sku PK, FK
                  int quantity
                  numeric unit_price }
```

## Design decisions
- **3NF:** an order's city is not stored; it comes from its store (the export's `city` column always matched the store).
- `order_items.unit_price` is copied on purpose: it records the price *at the time of the order*, even if the product's price changes later.
- Money is `numeric(10, 2)`, never `float`.
- Foreign-key columns have their own indexes (Postgres only indexes primary keys and UNIQUE columns automatically).

## Access
- `readonly` (group role): `SELECT` on schema `analytics` only. People get it with `CREATE ROLE <name> LOGIN IN ROLE readonly` (`sql/roles.sql`).
- Analysts never see `app` tables, so customer emails stay private.

## Backups
`pg_dump -Fc -d freshcart --exclude-table=app.orders_big -f backups/freshcart.dump`, restore-tested with `pg_restore` into `freshcart_restore`.
