"""Tests for the API client. No real network calls: we fake the API."""

from unittest.mock import patch

import httpx
import pytest
from pydantic import ValidationError

from fde_lab import api

URL = "https://api.freshcart.example/v1/stores/FC-01/status"


def fake_response(status_code: int, payload: dict) -> httpx.Response:
    """A real httpx.Response object, built locally instead of from the internet."""
    return httpx.Response(status_code, json=payload, request=httpx.Request("GET", URL))


def test_get_store_status_with_monkeypatch(monkeypatch):
    def fake_get(url, **kwargs):
        return fake_response(200, {"store_id": "FC-01", "is_open": True, "open_orders": 4})

    monkeypatch.setattr(api.httpx, "get", fake_get)

    status = api.get_store_status("FC-01")

    assert status.is_open is True
    assert status.open_orders == 4


def test_get_store_status_sends_url_and_key(monkeypatch):
    monkeypatch.setattr(api.config, "API_KEY", "test-key")
    ok = fake_response(200, {"store_id": "FC-01", "is_open": False, "open_orders": 0})
    with patch("fde_lab.api.httpx.get", return_value=ok) as mock_get:
        api.get_store_status("FC-01")

    mock_get.assert_called_once_with(URL, headers={"Authorization": "Bearer test-key"}, timeout=5.0)


def test_http_error_is_raised():
    not_found = fake_response(404, {"detail": "no such store"})
    with (
        patch("fde_lab.api.httpx.get", return_value=not_found),
        pytest.raises(httpx.HTTPStatusError, match="404 Not Found"),
    ):
        api.get_store_status("FC-01")


def test_bad_payload_is_rejected():
    weird = fake_response(200, {"store_id": "FC-01", "is_open": "maybe", "open_orders": -1})
    with (
        patch("fde_lab.api.httpx.get", return_value=weird),
        pytest.raises(ValidationError, match="2 validation errors"),
    ):
        api.get_store_status("FC-01")


def test_open_stores_skips_unreachable(caplog):
    def fake_get(url, **kwargs):
        if "FC-02" in url:
            raise httpx.ConnectError("connection refused")
        store_id = url.split("/")[-2]
        return fake_response(200, {"store_id": store_id, "is_open": True, "open_orders": 1})

    with patch("fde_lab.api.httpx.get", side_effect=fake_get) as mock_get:
        result = api.open_stores(["FC-01", "FC-02", "FC-03"])

    assert result == ["FC-01", "FC-03"]
    assert mock_get.call_count == 3
    assert "could not reach FC-02" in caplog.text
