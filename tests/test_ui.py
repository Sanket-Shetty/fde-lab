"""The dashboard without a browser and without the API."""

import json

import httpx
import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from fde_lab import metrics_client
from fde_lab.metrics_client import ApiError, MetricsClient, rupees

DAY = {"order_date": "2026-11-21", "orders": 4, "delivered_orders": 3}


def answer(request: httpx.Request) -> httpx.Response:
    """Plays the metrics API."""
    path = request.url.path
    if path == "/v1/revenue":
        pune = DAY | {"store_city": "Pune", "revenue_inr": "100000.50"}
        delhi = DAY | {"store_city": "Delhi", "revenue_inr": "20000.00"}
        return httpx.Response(200, json={"days": [pune, delhi]})
    if path == "/v1/orders":
        after = int(request.url.params["after"])
        row = {"order_id": after + 1, "order_status": "pending"}
        return httpx.Response(200, json={"items": [row], "next_after": None if after else 1})
    if path == "/v1/token":
        return httpx.Response(200, json={"access_token": "t"})
    if "X-API-Key" in request.headers:  # like the real API: the key wins, and it can only read
        return httpx.Response(403, json={"detail": "this needs the scope issues:write"})
    if json.loads(request.content)["order_id"] == 1105:
        return httpx.Response(201, json={"issue_id": 7})
    return httpx.Response(404, json={"detail": "no order 9999"})


def client(handler) -> MetricsClient:
    http = httpx.Client(transport=httpx.MockTransport(handler), base_url="http://test")
    return MetricsClient(http, "test-key")


@pytest.fixture
def app(monkeypatch):
    st.cache_data.clear()
    st.cache_resource.clear()
    monkeypatch.setattr(metrics_client, "connect", lambda: client(answer))
    return AppTest.from_file("../ui/app.py", default_timeout=20)


@pytest.mark.parametrize(
    ("amount", "text"), [(0, "0"), (999, "999"), (1234, "1,234"), (12345678.4, "1,23,45,678")]
)
def test_rupees_are_grouped_the_indian_way(amount, text):
    assert rupees(amount) == "\u20b9" + text


def test_money_becomes_a_number():
    days = client(answer).revenue(pd.Timestamp("2026-11-21"), pd.Timestamp("2026-11-21"))
    assert days["revenue_inr"].sum() == 120000.50


def test_city_filter_changes_the_total(app):
    app.run()
    assert app.metric[0].value == "\u20b91,20,000"
    app.multiselect[0].select("Delhi").run()
    assert app.metric[0].value == "\u20b920,000"


def test_next_page(app):
    app.run()
    app.button[0].click().run()
    assert app.dataframe[0].value["order_id"].tolist() == [2]


def test_error_is_shown_in_plain_words(app):
    app.run()
    app.number_input[0].set_value(9999)
    app.text_area[0].set_value("where is it?")
    next(b for b in app.button if b.label == "Send").click().run()
    assert app.error[0].value == "no order 9999"
    assert not app.exception


def test_reporting_uses_the_token_and_not_the_key():
    assert client(answer).report_issue(1105, "refund is missing") == 7


def test_api_is_down():
    def down(request):
        raise httpx.ConnectError("connection refused to 10.0.0.5")

    with pytest.raises(ApiError, match="Is it running"):
        client(down).orders()
