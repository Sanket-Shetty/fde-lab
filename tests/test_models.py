"""Unit tests for the Order model's rules."""

from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from fde_lab.models import Order, Status


def test_valid_row_becomes_typed_order(valid_row):
    # Arrange: the valid_row fixture.  Act:
    order = Order.model_validate(valid_row)
    # Assert:
    assert order.order_id == 1001
    assert order.status is Status.DELIVERED
    assert order.amount == 215.0


def test_messy_text_is_cleaned(valid_row):
    row = {**valid_row, "city": "  MUMBAI ", "status": "Delivered", "amount": "1,250.00"}
    order = Order.model_validate(row)
    assert (order.city, order.status, order.amount) == ("Mumbai", "delivered", 1250.0)


@pytest.mark.parametrize("blank", ["", "  ", "NULL"])
def test_blank_amount_becomes_none(valid_row, blank):
    order = Order.model_validate({**valid_row, "amount": blank})
    assert order.amount is None
    assert not order.is_revenue


@pytest.mark.parametrize(
    ("field", "bad_value", "message"),
    [
        ("city", "Chennai", "unknown city"),
        ("status", "refunded", "Input should be 'delivered'"),
        ("amount", "abc", "valid number"),
        ("amount", "-5", "greater than or equal to 0"),
        ("store_id", "STORE1", "should match pattern"),
        ("order_date", "2026-13-01", "month value is outside"),
    ],
)
def test_bad_values_are_rejected(valid_row, field, bad_value, message):
    with pytest.raises(ValidationError, match=message):
        Order.model_validate({**valid_row, field: bad_value})


def test_store_must_be_in_order_city(valid_row):
    with pytest.raises(ValidationError, match="store FC-02 is in Pune, not Mumbai"):
        Order.model_validate({**valid_row, "store_id": "FC-02"})


def test_orders_are_frozen(valid_row):
    order = Order.model_validate(valid_row)
    with pytest.raises(ValidationError, match="frozen"):
        order.amount = 0


def test_future_order_date_is_rejected(valid_row):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    with pytest.raises(ValidationError, match="order_date cannot be in the future"):
        Order.model_validate({**valid_row, "order_date": tomorrow})
