"""All the SQL of the API, in one place."""

from collections.abc import Iterator
from datetime import date
from typing import Annotated, Any

import psycopg
from fastapi import Depends, Request
from psycopg.rows import dict_row

Row = dict[str, Any]


class Warehouse:
    def __init__(self, conn: psycopg.Connection) -> None:
        self.conn = conn

    def _rows(self, sql: str, params: Row | None = None) -> list[Row]:
        with self.conn.cursor(row_factory=dict_row) as cur:
            return cur.execute(sql, params).fetchall()

    def ping(self) -> None:
        self.conn.execute("SELECT 1")

    def stores(self) -> list[Row]:
        return self._rows("SELECT * FROM analytics.dim_store ORDER BY store_id")

    def revenue(self, start: date, end: date, city: str | None) -> list[Row]:
        return self._rows(
            """SELECT order_date, store_city, orders, delivered_orders, revenue_inr
               FROM analytics.mart_store_day
               WHERE order_date BETWEEN %(start)s AND %(end)s
                 AND (%(city)s::text IS NULL OR store_city = %(city)s)
               ORDER BY order_date, store_city""",
            {"start": start, "end": end, "city": city},
        )

    def orders(self, after: int, limit: int, status: str | None) -> list[Row]:
        return self._rows(
            """SELECT * FROM analytics.fct_orders
               WHERE order_id > %(after)s
                 AND (%(status)s::text IS NULL OR order_status = %(status)s)
               ORDER BY order_id LIMIT %(limit)s""",
            {"after": after, "limit": limit, "status": status},
        )

    def order_exists(self, order_id: int) -> bool:
        sql = "SELECT 1 AS found FROM analytics.fct_orders WHERE order_id = %(id)s"
        return bool(self._rows(sql, {"id": order_id}))

    def add_issue(self, order_id: int, problem: str, reported_by: str) -> Row:
        return self._rows(
            """INSERT INTO api.issues (order_id, problem, reported_by)
               VALUES (%(order_id)s, %(problem)s, %(by)s) RETURNING *""",
            {"order_id": order_id, "problem": problem, "by": reported_by},
        )[0]


def get_warehouse(request: Request) -> Iterator[Warehouse]:
    """Borrow a connection from the pool, and give it back after the request."""
    with request.app.state.pool.connection() as conn:
        yield Warehouse(conn)


WarehouseDep = Annotated[Warehouse, Depends(get_warehouse)]
