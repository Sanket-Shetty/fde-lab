"""Shared fixtures: pytest finds this file automatically."""

from pathlib import Path

import pytest

HEADER = "order_id,order_date,customer_id,store_id,city,status,amount"


@pytest.fixture
def valid_row() -> dict:
    """One good raw order row, exactly as csv.DictReader returns it (all text)."""
    return {
        "order_id": "1001",
        "order_date": "2026-11-01",
        "customer_id": "C035",
        "store_id": "FC-01",
        "city": "Mumbai",
        "status": "delivered",
        "amount": "215.00",
    }


@pytest.fixture
def raw_dir(tmp_path: Path) -> Path:
    """A throwaway data folder with one small, known orders CSV."""
    orders = tmp_path / "freshcart_raw" / "orders"
    orders.mkdir(parents=True)
    (orders / "orders_2026-11-01.csv").write_text(
        "\n".join(
            [
                HEADER,
                "1001,2026-11-01,C035,FC-01,Mumbai,delivered,215.00",
                "1001,2026-11-01,C035,FC-01,Mumbai,delivered,215.00",
                '1002,2026-11-01,C014,FC-02,pune,DELIVERED,"1,000.50"',
                "1003,2026-11-01,C003,FC-03,Bangalore,cancelled,99.00",
                "1004,2026-11-01,C005,FC-04,Chennai,delivered,50.00",
            ]
        )
        + "\n"
    )
    return tmp_path / "freshcart_raw"
