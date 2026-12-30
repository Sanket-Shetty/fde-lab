"""The metrics API without a database: a fake warehouse takes its place."""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import psycopg
import pytest
from fastapi.testclient import TestClient

from fde_lab import config
from fde_lab.metrics_api.auth import READ, make_token
from fde_lab.metrics_api.main import app
from fde_lab.metrics_api.warehouse import get_warehouse

KEY = {"X-API-Key": "test-key"}
DAY = date(2026, 11, 21)


class FakeWarehouse:
    def revenue(self, start, end, city):
        row = {"order_date": DAY, "orders": 7, "delivered_orders": 6}
        return [
            row | {"store_city": "Pune", "revenue_inr": Decimal("0.10")},
            row | {"store_city": "Delhi", "revenue_inr": Decimal("0.20")},
        ]

    def orders(self, after, limit, status):
        row = {"order_date": DAY, "store_id": "FC-01", "customer_id": "C001", "secret": "x"}
        row |= {"order_status": "delivered", "amount_inr": None}
        return [row | {"order_id": i} for i in range(1, 6) if i > after][:limit]

    def order_exists(self, order_id):
        return order_id < 6

    def add_issue(self, order_id, problem, reported_by):
        row = {"issue_id": 1, "created_at": datetime.now(UTC), "reported_by": reported_by}
        return row | {"order_id": order_id, "problem": problem}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(config, "METRICS_API_KEY", "test-key")
    monkeypatch.setattr(config, "METRICS_CLIENT_ID", "ops")
    monkeypatch.setattr(config, "METRICS_CLIENT_SECRET", "test-secret")
    monkeypatch.setattr(config, "METRICS_JWT_SECRET", "j" * 32)
    app.dependency_overrides[get_warehouse] = FakeWarehouse
    yield TestClient(app)
    app.dependency_overrides.clear()


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def test_without_a_key_nothing_works(client):
    assert client.get("/v1/orders").status_code == 401
    assert client.get("/v1/orders", headers={"X-API-Key": "wrong"}).status_code == 401


def test_revenue_total_is_exact(client):
    r = client.get("/v1/revenue?start=2026-11-21&end=2026-11-21", headers=KEY)
    assert r.json()["total_inr"] == "0.30"  # with floats: 0.30000000000000004


@pytest.mark.parametrize("end", ["2026-11-20", "2027-11-21", "tomorrow"])
def test_bad_dates_are_rejected(client, end):
    r = client.get(f"/v1/revenue?start=2026-11-21&end={end}", headers=KEY)
    assert r.status_code == 422


def test_pages_give_every_order_once(client):
    seen, after = [], 0
    while after is not None:
        page = client.get(f"/v1/orders?limit=2&after={after}", headers=KEY).json()
        seen += [o["order_id"] for o in page["items"]]
        after = page["next_after"]
    assert seen == [1, 2, 3, 4, 5]
    assert "secret" not in page["items"][0]


def test_reporting_needs_a_token(client):
    issue = {"order_id": 1, "problem": "wrong amount"}
    assert client.post("/v1/issues", json=issue, headers=KEY).status_code == 403

    form = {"grant_type": "client_credentials"}
    token = client.post("/v1/token", data=form, auth=("ops", "test-secret")).json()
    r = client.post("/v1/issues", json=issue, headers=bearer(token["access_token"]))
    assert (r.status_code, r.json()["reported_by"]) == (201, "ops")


def test_expired_and_changed_tokens_are_refused(client):
    old = make_token("ops", [READ], life=timedelta(minutes=-1))
    assert "expired" in client.get("/v1/orders", headers=bearer(old)).json()["detail"]
    head, body, signature = make_token("ops", [READ]).split(".")
    changed = f"{head}.{body[:-2]}AA.{signature}"
    assert client.get("/v1/orders", headers=bearer(changed)).status_code == 401


def test_database_details_stay_inside(client):
    def broken():
        raise psycopg.OperationalError("password for fc_api at 10.0.0.5 failed")

    app.dependency_overrides[get_warehouse] = broken
    r = client.get("/health")
    assert r.status_code == 503
    assert "10.0.0.5" not in r.text
