"""Clean FreshCart order exports: fix values, quarantine bad rows, dedupe."""

import csv
import json
import logging
from datetime import UTC, date, datetime
from pathlib import Path

from fde_lab import config
from fde_lab.ingest import read_orders

log = logging.getLogger(__name__)

CITY_ALIASES = {
    "mumbai": "Mumbai",
    "pune": "Pune",
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "hyderabad": "Hyderabad",
}
VALID_STATUSES = {"delivered", "cancelled", "returned", "pending"}


class DataError(ValueError):
    """A value in the customer's data can't be cleaned."""


def clean_amount(raw: str) -> float | None:
    """'1,250.00' -> 1250.0; '' or 'NULL' -> None; anything else -> DataError."""
    text = raw.strip().replace(",", "")
    if text in ("", "NULL"):
        return None
    try:
        return float(text)
    except ValueError:
        raise DataError(f"bad amount: {raw!r}") from None


def normalise_city(raw: str) -> str:
    """Map every spelling of a city to one standard name."""
    key = raw.strip().lower()
    if key not in CITY_ALIASES:
        raise DataError(f"unknown city: {raw!r}")
    return CITY_ALIASES[key]


def clean_status(raw: str) -> str:
    status = raw.strip().lower()
    if status not in VALID_STATUSES:
        raise DataError(f"unknown status: {raw!r}")
    return status


def clean_row(row: dict) -> dict:
    """Return a cleaned copy of one raw CSV row (raises DataError if it can't)."""
    return {
        "order_id": int(row["order_id"]),
        "order_date": date.fromisoformat(row["order_date"]),
        "customer_id": row["customer_id"].strip(),
        "store_id": row["store_id"].strip(),
        "city": normalise_city(row["city"]),
        "status": clean_status(row["status"]),
        "amount": clean_amount(row["amount"]),
    }


def clean_orders(raw_rows: list[dict]) -> tuple[list[dict], list[dict]]:
    """Split rows into (cleaned, rejected). Rejected rows keep an 'error' column."""
    cleaned, rejected = [], []
    for row in raw_rows:
        try:
            cleaned.append(clean_row(row))
        except (DataError, ValueError) as err:
            rejected.append({**row, "error": str(err)})
    return cleaned, rejected


def dedupe(rows: list[dict], key: str = "order_id") -> list[dict]:
    """Keep the first row for each key."""
    seen: set = set()
    unique = []
    for row in rows:
        if row[key] not in seen:
            seen.add(row[key])
            unique.append(row)
    return unique


def revenue_by_city(rows: list[dict]) -> dict[str, float]:
    totals: dict[str, float] = {}
    for row in rows:
        if row["status"] == "delivered" and row["amount"] is not None:
            totals[row["city"]] = totals.get(row["city"], 0) + row["amount"]
    ranked = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    return {city: round(total, 2) for city, total in ranked}


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    logging.basicConfig(level=config.LOG_LEVEL, format="%(levelname)s %(message)s")
    raw = read_orders(Path(config.DATA_DIR) / "orders")
    cleaned, rejected = clean_orders(raw)
    unique = dedupe(cleaned)
    out = Path("data/clean")

    write_csv(unique, out / "orders_clean.csv")
    if rejected:
        write_csv(rejected, out / "orders_rejected.csv")
    for row in rejected:
        log.warning("rejected order %s: %s", row["order_id"], row["error"])

    report = {
        "run_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "raw_rows": len(raw),
        "clean_rows": len(unique),
        "duplicates_removed": len(cleaned) - len(unique),
        "rejected_rows": len(rejected),
        "missing_amount": sum(1 for r in unique if r["amount"] is None),
        "delivered_revenue_by_city": revenue_by_city(unique),
    }
    (out / "report.json").write_text(json.dumps(report, indent=2))
    log.info("clean=%d rejected=%d -> %s", len(unique), len(rejected), out)
