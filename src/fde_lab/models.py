"""Validated data models for FreshCart (Pydantic)."""

from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

CITY_ALIASES = {
    "mumbai": "Mumbai",
    "pune": "Pune",
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "hyderabad": "Hyderabad",
}
STORE_CITY = {
    "FC-01": "Mumbai",
    "FC-02": "Pune",
    "FC-03": "Bengaluru",
    "FC-04": "Delhi",
    "FC-05": "Hyderabad",
}


class Status(StrEnum):
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    RETURNED = "returned"
    PENDING = "pending"


class Order(BaseModel):
    """One cleaned FreshCart order."""

    model_config = ConfigDict(str_strip_whitespace=True, frozen=True)

    order_id: int = Field(gt=0)
    order_date: date
    customer_id: str = Field(pattern=r"^C\d{3}$")
    store_id: str = Field(pattern=r"^FC-\d{2}$")
    city: str
    status: Status
    amount: float | None = Field(default=None, ge=0)

    @field_validator("status", mode="before")
    @classmethod
    def lower_status(cls, v: str) -> str:
        return v.strip().lower()

    @field_validator("amount", mode="before")
    @classmethod
    def parse_amount(cls, v: object) -> object:
        if isinstance(v, str):
            v = v.strip().replace(",", "")
            if v in ("", "NULL"):
                return None
        return v

    @field_validator("order_date")
    @classmethod
    def not_in_future(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("order_date cannot be in the future")
        return v

    @field_validator("city", mode="before")
    @classmethod
    def normalise_city(cls, v: str) -> str:
        key = v.strip().lower()
        if key not in CITY_ALIASES:
            raise ValueError(f"unknown city: {v!r}")
        return CITY_ALIASES[key]

    @model_validator(mode="after")
    def store_matches_city(self) -> "Order":
        expected = STORE_CITY.get(self.store_id)
        if expected is None:
            raise ValueError(f"unknown store: {self.store_id}")
        if expected != self.city:
            raise ValueError(f"store {self.store_id} is in {expected}, not {self.city}")
        return self

    @property
    def is_revenue(self) -> bool:
        return self.status is Status.DELIVERED and self.amount is not None


class Item(BaseModel):
    sku: str
    qty: int = Field(gt=0)
    unit_price: float = Field(gt=0)

    @property
    def value(self) -> float:
        return round(self.qty * self.unit_price, 2)


class Delivery(BaseModel):
    delivery_id: str
    store_id: str = Field(pattern=r"^FC-\d{2}$")
    delivered_at: datetime
    items: list[Item]

    @field_validator("delivered_at")
    @classmethod
    def must_have_timezone(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            raise ValueError("delivered_at needs a time zone")
        return v


class SupplierFile(BaseModel):
    supplier: str
    generated_at: datetime
    deliveries: list[Delivery]
