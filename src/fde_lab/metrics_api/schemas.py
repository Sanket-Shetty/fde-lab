"""What goes in and out of the API. Changing a field here breaks other people's code."""

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from fde_lab.models import Status


class Store(BaseModel):
    store_id: str
    store_city: str
    opened_on: date


class RevenueDay(BaseModel):
    order_date: date
    store_city: str
    orders: int
    delivered_orders: int
    revenue_inr: Decimal  # becomes text in JSON, so no paise get lost


class RevenueReport(BaseModel):
    start: date
    end: date
    total_inr: Decimal
    days: list[RevenueDay]


class OrderOut(BaseModel):
    order_id: int
    order_date: date
    store_id: str
    customer_id: str
    order_status: Status
    amount_inr: Decimal | None  # some delivered orders have no amount (chapter 14)


class OrderPage(BaseModel):
    items: list[OrderOut]
    next_after: int | None  # send it back as ?after=... to get the next page; null = the end


class IssueIn(BaseModel):
    order_id: int = Field(gt=0)
    problem: str = Field(min_length=5, max_length=500)


class Issue(IssueIn):
    issue_id: int
    reported_by: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "Bearer"
    expires_in: int
