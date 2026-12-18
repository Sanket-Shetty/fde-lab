"""Clean FreshCart order exports with validated models: quarantine bad rows, dedupe, report."""

import csv
import json
import logging
from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from pydantic import ValidationError

from fde_lab import config
from fde_lab.ingest import read_orders
from fde_lab.models import Order

log = logging.getLogger(__name__)

CENT = Decimal("0.01")


def first_error(err: ValidationError) -> str:
    """Short, human-readable reason from a Pydantic error."""
    e = err.errors()[0]
    where = ".".join(str(p) for p in e["loc"]) or "row"
    return f"{where}: {e['msg']}"


def clean_orders(raw_rows: list[dict]) -> tuple[list[Order], list[dict]]:
    """Split rows into (valid Orders, rejected rows with an 'error' column)."""
    cleaned, rejected = [], []
    for row in raw_rows:
        try:
            cleaned.append(Order.model_validate(row))
        except ValidationError as err:
            rejected.append({**row, "error": first_error(err)})
    return cleaned, rejected


def dedupe(orders: list[Order]) -> list[Order]:
    """Keep the first Order for each order_id."""
    seen: set[int] = set()
    unique = []
    for o in orders:
        if o.order_id not in seen:
            seen.add(o.order_id)
            unique.append(o)
    return unique


def revenue_by_city(orders: list[Order]) -> dict[str, float]:
    """Delivered revenue per city, summed exactly with Decimal (money!), highest first."""
    totals: dict[str, Decimal] = {}
    for o in orders:
        if o.is_revenue and o.amount is not None:
            totals[o.city] = totals.get(o.city, Decimal("0")) + Decimal(str(o.amount))
    ranked = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    return {city: float(total.quantize(CENT, ROUND_HALF_UP)) for city, total in ranked}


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

    write_csv([o.model_dump(mode="json") for o in unique], out / "orders_clean.csv")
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
        "missing_amount": sum(1 for o in unique if o.amount is None),
        "delivered_revenue_by_city": revenue_by_city(unique),
    }
    (out / "report.json").write_text(json.dumps(report, indent=2))
    log.info("clean=%d rejected=%d -> %s", len(unique), len(rejected), out)
