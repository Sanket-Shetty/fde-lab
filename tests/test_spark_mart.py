from datetime import date
from decimal import Decimal

import pytest

pytest.importorskip("pyspark")
from fde_lab.spark import get_spark  # noqa: E402  (loads .env first)
from fde_lab.spark_mart import store_day  # noqa: E402

DAY = date(2026, 11, 1)


@pytest.fixture(scope="session")
def spark():
    session = get_spark("tests", cores="2")
    yield session
    session.stop()


@pytest.fixture
def mart(spark):
    orders = spark.createDataFrame(
        [
            (1, DAY, "FC-01", "delivered", Decimal("100.00")),
            (2, DAY, "FC-01", "delivered", None),  # no amount: counted, but no revenue
            (3, DAY, "FC-01", "cancelled", Decimal("70.00")),
            (4, DAY, "FC-99", "delivered", Decimal("50.00")),  # a store we don't know
        ],
        "order_id long, order_date date, store_id string, order_status string,"
        " amount_inr decimal(10,2)",
    )
    stores = spark.createDataFrame([("FC-01", "Mumbai")], "store_id string, store_city string")
    return {r["store_city"]: r for r in store_day(orders, stores).collect()}


def test_only_delivered_orders_are_revenue(mart):
    assert mart["Mumbai"]["revenue_inr"] == Decimal("100.00")
    assert (mart["Mumbai"]["orders"], mart["Mumbai"]["cancelled_orders"]) == (3, 1)


def test_unknown_store_is_kept(mart):
    assert mart["Unknown"]["revenue_inr"] == Decimal("50.00")
