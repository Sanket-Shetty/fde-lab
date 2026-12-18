"""Small helpers for summarising cleaned results."""


def top_city(revenue: dict[str, float]) -> str:
    """Return the city with the highest revenue."""
    return max(revenue, key=lambda city: revenue[city])
