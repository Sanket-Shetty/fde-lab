"""Data quality checks for app.orders, driven by contracts/app_orders.yml.

fde-quality contract           does the source table still match the contract?
fde-quality day 2026-11-21     does this day's data look normal?
Exits with code 1 if any check fails, so a scheduler can stop the pipeline.
"""

import argparse
import logging
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from statistics import median
from typing import Any

import psycopg
import yaml

from fde_lab import config

CONTRACT = Path("contracts/app_orders.yml")


@dataclass(frozen=True)
class Result:
    check: str
    status: str  # PASS, WARN or FAIL
    detail: str


def compare(check: str, value: float, history: list[float], warn: float, error: float) -> Result:
    """Compare today's value with the median of the previous days."""
    if value == 0:
        return Result(check, "FAIL", "0 today")
    if not history:
        return Result(check, "WARN", f"{value:.0f} today, no history to compare with")
    normal = median(history)
    change = value / normal - 1
    status = "FAIL" if abs(change) >= error else "WARN" if abs(change) >= warn else "PASS"
    return Result(check, status, f"{value:.0f} today, normal is {normal:.0f} ({change:+.0%})")


def check_stores(expected: set[str], seen: set[str]) -> Result:
    if missing := sorted(expected - seen):
        return Result("stores", "FAIL", f"no orders from {', '.join(missing)}")
    return Result("stores", "PASS", f"all {len(expected)} stores sent orders")


def check_contract(promised: dict[str, Any], actual: dict[str, tuple[str, bool]]) -> list[Result]:
    """promised: from the YAML file. actual: column -> (type, is it NOT NULL?)."""
    results = []
    for name, rule in promised.items():
        if name not in actual:
            results.append(Result(name, "FAIL", "column is gone"))
        elif actual[name][0] != rule["type"]:
            results.append(Result(name, "FAIL", f"is {actual[name][0]}, promised {rule['type']}"))
        elif rule["required"] and not actual[name][1]:
            results.append(Result(name, "FAIL", "can be empty, promised never"))
    for name in actual.keys() - promised.keys() - {"created_at"}:
        results.append(Result(name, "WARN", "new column, not in the contract"))
    return results or [Result("contract", "PASS", f"{len(promised)} columns as promised")]


def read_columns(src: psycopg.Connection) -> dict[str, tuple[str, bool]]:
    rows = src.execute(
        "SELECT column_name, data_type, is_nullable = 'NO' FROM information_schema.columns"
        " WHERE table_schema = 'app' AND table_name = 'orders'"
    ).fetchall()
    return {name: (type_, required) for name, type_, required in rows}


PER_DAY = """
SELECT order_date, count(*), coalesce(avg(amount) FILTER (WHERE status = 'delivered'), 0)
FROM stg.orders WHERE order_date BETWEEN %s::date - %s::int AND %s GROUP BY order_date
"""


def check_day(wh: psycopg.Connection, day: date, rules: dict[str, Any]) -> list[Result]:
    rows = wh.execute(PER_DAY, [day, rules["baseline_days"], day]).fetchall()
    past = [r for r in rows if r[0] != day]
    orders, avg_amount = next(((n, float(avg)) for d, n, avg in rows if d == day), (0, 0.0))
    stores = {r[0] for r in wh.execute("SELECT store_id FROM stg.stores")}
    seen = {
        r[0] for r in wh.execute("SELECT store_id FROM stg.orders WHERE order_date = %s", [day])
    }
    return [
        compare("orders", orders, [n for _, n, _ in past], **rules["orders"]),
        check_stores(stores, seen),
        compare("avg_amount", avg_amount, [float(a) for *_, a in past], **rules["avg_amount"]),
    ]


def save(wh: psycopg.Connection, day: date, results: list[Result]) -> None:
    """Keep every result, so we can see trends and what broke when."""
    wh.cursor().executemany(
        "INSERT INTO etl.quality_results (day, check_name, status, detail) VALUES (%s, %s, %s, %s)",
        [(day, r.check, r.status, r.detail) for r in results],
    )


def main() -> None:
    logging.basicConfig(level=config.LOG_LEVEL, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Data quality checks for app.orders.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("contract", help="compare the source table with the contract")
    sub.add_parser("day", help="check one day").add_argument("day", type=date.fromisoformat)
    args = parser.parse_args()

    contract = yaml.safe_load(CONTRACT.read_text())
    if args.command == "contract":
        with psycopg.connect(config.DATABASE_URL) as src:
            results = check_contract(contract["columns"], read_columns(src))
    else:
        with psycopg.connect(config.WAREHOUSE_URL) as wh:
            results = check_day(wh, args.day, contract["daily"])
            save(wh, args.day, results)
    for r in results:
        print(f"{r.status}  {r.check:<11} {r.detail}")
    if any(r.status == "FAIL" for r in results):
        raise SystemExit(1)
