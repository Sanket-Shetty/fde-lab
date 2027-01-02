"""The routes. Run: uv run uvicorn fde_lab.metrics_api.main:app --reload"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import date
from decimal import Decimal
from typing import Annotated, Any, Literal

import psycopg
from fastapi import Depends, FastAPI, Form, HTTPException, Path, Query, Request
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from psycopg_pool import ConnectionPool

from fde_lab import config
from fde_lab.metrics_api.auth import READ, REPORT, TOKEN_LIFE, Caller, make_token, needs, same
from fde_lab.metrics_api.schemas import (
    Issue,
    IssueIn,
    OrderPage,
    RevenueReport,
    Store,
    Token,
)
from fde_lab.metrics_api.warehouse import WarehouseDep
from fde_lab.models import Status

log = logging.getLogger("uvicorn.error")
MAX_DAYS = 92


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Runs once: before the first request, and after the last one."""
    if not (config.METRICS_API_KEY and config.METRICS_CLIENT_SECRET and config.METRICS_JWT_SECRET):
        raise RuntimeError("set the METRICS_ secrets in .env first (chapter 19)")
    with ConnectionPool(config.METRICS_DATABASE_URL, min_size=1, max_size=5, timeout=3) as pool:
        app.state.pool = pool
        yield


app = FastAPI(title="FreshCart metrics API", version="1.0.0", lifespan=lifespan)
Reader = Annotated[Caller, Depends(needs(READ))]
Reporter = Annotated[Caller, Depends(needs(REPORT))]


@app.exception_handler(psycopg.OperationalError)
def database_down(request: Request, err: psycopg.OperationalError) -> JSONResponse:
    log.error("database problem on %s: %s", request.url.path, err)  # details for us
    return JSONResponse({"detail": "database unavailable, try again soon"}, 503)  # not for them


@app.get("/health")
def health(wh: WarehouseDep) -> dict[str, str]:
    wh.ping()
    return {"status": "ok", "version": config.APP_VERSION}


@app.get("/v1/stores")
def list_stores(wh: WarehouseDep, _: Reader) -> list[Store]:
    return [Store(**row) for row in wh.stores()]


@app.get("/v1/stores/{store_id}")
def get_store(
    store_id: Annotated[str, Path(pattern=r"^FC-\d{2}$")], wh: WarehouseDep, _: Reader
) -> Store:
    for row in wh.stores():
        if row["store_id"] == store_id:
            return Store(**row)
    raise HTTPException(404, f"no store {store_id}")


@app.get("/v1/revenue")
def revenue(
    wh: WarehouseDep, _: Reader, start: date, end: date, city: str | None = None
) -> RevenueReport:
    """Delivered revenue per day and city. Amounts include GST."""
    if not 0 <= (end - start).days < MAX_DAYS:
        raise HTTPException(422, f"end must be 0 to {MAX_DAYS - 1} days after start")
    days = wh.revenue(start, end, city)
    total = sum((d["revenue_inr"] for d in days), Decimal(0))
    return RevenueReport(start=start, end=end, total_inr=total, days=days)


@app.get("/v1/orders")
def list_orders(
    wh: WarehouseDep,
    _: Reader,
    after: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    status: Status | None = None,
) -> OrderPage:
    rows: list[dict[str, Any]] = wh.orders(after, limit + 1, status)  # one extra: is there more?
    items = rows[:limit]
    more = len(rows) > limit
    return OrderPage(items=items, next_after=items[-1]["order_id"] if more else None)


@app.post("/v1/token")
def get_token(
    client: Annotated[HTTPBasicCredentials, Depends(HTTPBasic())],
    grant_type: Annotated[Literal["client_credentials"], Form()],
) -> Token:
    ok_id = same(client.username, config.METRICS_CLIENT_ID)
    ok_secret = same(client.password, config.METRICS_CLIENT_SECRET)
    if not (ok_id and ok_secret):
        raise HTTPException(401, "wrong client id or secret", {"WWW-Authenticate": "Basic"})
    token = make_token(client.username, [READ, REPORT])
    return Token(access_token=token, expires_in=int(TOKEN_LIFE.total_seconds()))


@app.post("/v1/issues", status_code=201)
def report_issue(issue: IssueIn, wh: WarehouseDep, caller: Reporter) -> Issue:
    """Report a problem with an order."""
    if not wh.order_exists(issue.order_id):
        raise HTTPException(404, f"no order {issue.order_id}")
    return Issue(**wh.add_issue(issue.order_id, issue.problem, caller.name))
