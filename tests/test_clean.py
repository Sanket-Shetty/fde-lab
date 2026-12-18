"""Unit tests for the cleaning steps in clean.py."""

from fde_lab.clean import clean_orders, dedupe, revenue_by_city
from fde_lab.models import Order


def make(valid_row: dict, **changes) -> Order:
    """Helper: build an Order from the valid row plus some changes."""
    return Order.model_validate({**valid_row, **changes})


def test_clean_orders_splits_good_and_bad(valid_row):
    rows = [valid_row, {**valid_row, "order_id": "1002", "city": "Chennai"}]
    cleaned, rejected = clean_orders(rows)
    assert [o.order_id for o in cleaned] == [1001]
    assert len(rejected) == 1
    assert rejected[0]["order_id"] == "1002"
    assert rejected[0]["error"] == "city: Value error, unknown city: 'Chennai'"


def test_dedupe_keeps_first_of_each_id(valid_row):
    first = make(valid_row, amount="10")
    again = make(valid_row, amount="99")
    other = make(valid_row, order_id="1002")
    result = dedupe([first, again, other])
    assert [o.order_id for o in result] == [1001, 1002]
    assert result[0].amount == 10.0


def test_revenue_counts_only_delivered_with_amount(valid_row):
    orders = [
        make(valid_row, order_id="1", amount="100"),
        make(valid_row, order_id="2", amount="50.255"),
        make(valid_row, order_id="3", status="cancelled", amount="999"),
        make(valid_row, order_id="4", amount=""),
        make(valid_row, order_id="5", store_id="FC-02", city="Pune", amount="300"),
    ]
    assert revenue_by_city(orders) == {"Pune": 300.0, "Mumbai": 150.26}


def test_revenue_of_nothing_is_empty():
    assert revenue_by_city([]) == {}
