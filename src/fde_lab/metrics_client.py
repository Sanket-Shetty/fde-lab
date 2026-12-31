"""Python client for our metrics API. The Streamlit app gets all its data through here."""

import re
from datetime import date
from decimal import Decimal
from typing import Any

import httpx
import pandas as pd

from fde_lab import config


class ApiError(Exception):
    """Something went wrong, in words that a store manager understands."""


def rupees(amount: float | Decimal) -> str:
    """596401.36 -> 5,96,401 with a rupee sign: grouped the Indian way."""
    digits = str(round(amount))
    head, tail = digits[:-3], digits[-3:]
    head = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", head)
    return "\u20b9" + (f"{head},{tail}" if head else tail)


class MetricsClient:
    def __init__(self, http: httpx.Client, key: str) -> None:
        self.http = http
        self.key = key

    def _send(self, method: str, path: str, **kwargs: Any) -> Any:
        try:
            r = self.http.request(method, path, **kwargs)
        except httpx.TransportError:
            raise ApiError("Can't reach the metrics API. Is it running?") from None
        if r.status_code in (401, 403):
            raise ApiError("The API didn't accept this app's key. Please tell the data team.")
        if r.status_code >= 500:
            raise ApiError("The data is not available right now. Please try again in a minute.")
        if r.is_error:
            detail = r.json()["detail"]
            raise ApiError(detail if isinstance(detail, str) else detail[0]["msg"])
        return r.json()

    def get(self, path: str, params: dict[str, Any]) -> Any:
        """Reading: with the API key."""
        return self._send("GET", path, params=params, headers={"X-API-Key": self.key})

    def revenue(self, start: date, end: date) -> pd.DataFrame:
        """One row per day and city."""
        params = {"start": start.isoformat(), "end": end.isoformat()}
        days = pd.DataFrame(self.get("/v1/revenue", params)["days"])
        if days.empty:
            return days
        days["order_date"] = pd.to_datetime(days["order_date"]).dt.date
        days["revenue_inr"] = pd.to_numeric(days["revenue_inr"])  # the API sends money as text
        return days

    def orders(self, after: int = 0, status: str | None = None, limit: int = 20) -> dict[str, Any]:
        """One page: {"items": [...], "next_after": 1020 or None}."""
        params = {"after": after, "limit": limit} | ({"status": status} if status else {})
        page: dict[str, Any] = self.get("/v1/orders", params)
        return page

    def report_issue(self, order_id: int, problem: str) -> int:
        """Writing: with a token, and without the key. Returns the number of the issue."""
        login = httpx.BasicAuth(config.METRICS_CLIENT_ID, config.METRICS_CLIENT_SECRET)
        form = {"grant_type": "client_credentials"}
        token = self._send("POST", "/v1/token", auth=login, data=form)["access_token"]
        issue = self._send(
            "POST",
            "/v1/issues",
            json={"order_id": order_id, "problem": problem},
            headers={"Authorization": f"Bearer {token}"},
        )
        return int(issue["issue_id"])


def connect() -> MetricsClient:
    http = httpx.Client(base_url=config.METRICS_API_URL, timeout=10)
    return MetricsClient(http, config.METRICS_API_KEY)
