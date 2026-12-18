"""Tiny client for FreshCart's store-status API."""

import logging

import httpx
from pydantic import BaseModel, Field

from fde_lab import config

log = logging.getLogger(__name__)

BASE_URL = "https://api.freshcart.example/v1"


class StoreStatus(BaseModel):
    store_id: str
    is_open: bool
    open_orders: int = Field(ge=0)


def get_store_status(store_id: str) -> StoreStatus:
    """Call the API for one store and return its validated status."""
    resp = httpx.get(
        f"{BASE_URL}/stores/{store_id}/status",
        headers={"Authorization": f"Bearer {config.API_KEY}"},
        timeout=5.0,
    )
    resp.raise_for_status()  # 4xx / 5xx -> httpx.HTTPStatusError
    return StoreStatus.model_validate(resp.json())


def open_stores(store_ids: list[str]) -> list[str]:
    """Return the stores that are open; skip (and log) any we can't reach."""
    result = []
    for store_id in store_ids:
        try:
            if get_store_status(store_id).is_open:
                result.append(store_id)
        except httpx.HTTPError as err:
            log.warning("could not reach %s: %s", store_id, err)
    return result
