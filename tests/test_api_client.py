"""api_client tests against a fake API (httpx.MockTransport). No network, no waiting."""

from pathlib import Path

import httpx
import pytest

from fde_lab import api_client


def make_client(handler) -> httpx.Client:
    """An httpx client whose requests go to `handler` instead of the internet."""
    return httpx.Client(base_url="http://supplier.test", transport=httpx.MockTransport(handler))


def test_follows_cursor_until_null():
    pages = {
        None: httpx.Response(200, json={"data": [{"id": 1}, {"id": 2}], "next_cursor": "c2"}),
        "c2": httpx.Response(200, json={"data": [{"id": 3}], "next_cursor": None}),
    }
    asked = []

    def handler(request: httpx.Request) -> httpx.Response:
        asked.append(request.url.params.get("cursor"))
        return pages[asked[-1]]

    responses = list(api_client.fetch_pages(make_client(handler), since="2026-11-01"))

    assert [len(r.json()["data"]) for r in responses] == [2, 1]
    assert asked == [None, "c2"]


def test_retries_429_using_retry_after():
    replies = iter(
        [httpx.Response(429, headers={"Retry-After": "3"}), httpx.Response(200, json={})]
    )
    waits: list[float] = []

    resp = api_client.get_with_retry(
        make_client(lambda request: next(replies)), "/v1/x", {}, sleep=waits.append
    )

    assert resp.status_code == 200
    assert waits == [3.0]  # waited exactly what the server asked for


def test_gives_up_after_max_attempts():
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(503)

    with pytest.raises(httpx.HTTPStatusError, match="503"):
        api_client.get_with_retry(
            make_client(handler), "/v1/x", {}, max_attempts=3, sleep=lambda s: None
        )
    assert len(calls) == 3


def test_does_not_retry_401():
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(401)

    with pytest.raises(httpx.HTTPStatusError, match="401"):
        api_client.get_with_retry(make_client(handler), "/v1/x", {}, sleep=lambda s: None)
    assert len(calls) == 1  # a wrong password won't fix itself


def test_land_writes_bytes_unchanged(tmp_path: Path):
    raw = b'{"data": [{"id": 1}],   "next_cursor": null}\n'  # odd spacing on purpose
    resp = httpx.Response(200, content=raw, request=httpx.Request("GET", "http://supplier.test/v1"))

    assert api_client.land(iter([resp]), tmp_path) == (1, 1)
    assert (tmp_path / "page_001.json").read_bytes() == raw
