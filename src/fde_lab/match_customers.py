"""Match finance accounts to app customers: same person, different spelling.

Contact details first, names second, and a person for the unclear ones.
Writes one row per account to ref.customer_map.
"""

import logging
import re
from collections import Counter
from dataclasses import dataclass

import psycopg
from rapidfuzz import fuzz

from fde_lab import config

log = logging.getLogger(__name__)

TITLES = {"mr", "mrs", "ms", "dr", "smt", "shri"}
CITIES = {"bombay": "mumbai", "bangalore": "bengaluru", "new delhi": "delhi", "hyd": "hyderabad"}
SURE, MAYBE = 90, 70  # name scores: 90+ is a match, 70-89 goes to a person
SAME_CONTACT = 60  # same phone or email, so the name may differ more


def clean_name(text: str) -> str:
    """'Ms. SHARMA, Ananya (new)' -> 'sharma ananya'"""
    text = re.sub(r"\(.*?\)", " ", text.lower()).replace("'", "")
    return " ".join(w for w in re.findall(r"[a-z]+", text) if w not in TITLES)


def clean_phone(text: str | None) -> str | None:
    """The last 10 digits, or None for empty and made-up numbers."""
    digits = re.sub(r"\D", "", text or "")[-10:]
    if len(digits) < 10 or len(set(digits)) == 1:  # 9999999999 isn't a phone number
        return None
    return digits


def clean_email(text: str | None) -> str | None:
    return text.strip().lower() if text and "@" in text else None


def clean_city(text: str | None) -> str | None:
    city = (text or "").strip().lower()
    return CITIES.get(city, city) or None


@dataclass(frozen=True)
class Person:
    id: str
    name: str
    phone: str | None
    email: str | None
    city: str | None

    @classmethod
    def read(
        cls, id: str, name: str, phone: str | None, email: str | None, city: str | None
    ) -> "Person":
        return cls(id, clean_name(name), clean_phone(phone), clean_email(email), clean_city(city))


@dataclass(frozen=True)
class Match:
    customer_id: str | None
    method: str  # phone, email, name or none
    score: int
    status: str  # auto, review or no match


def score(a: Person, b: Person) -> int:
    """How alike are two names, 0-100? Word order doesn't matter."""
    return round(fuzz.token_sort_ratio(a.name, b.name))


def match(account: Person, customers: list[Person]) -> Match:
    for method in ("phone", "email"):
        value = getattr(account, method)
        same = [c for c in customers if value and getattr(c, method) == value]
        if same:
            best = max(same, key=lambda c: score(account, c))
            if score(account, best) >= SAME_CONTACT:
                return Match(best.id, method, score(account, best), "auto")

    nearby = [c for c in customers if account.city in (None, c.city)]  # unknown city: try all
    ranked = sorted(nearby, key=lambda c: score(account, c), reverse=True)
    if not ranked or score(account, ranked[0]) < MAYBE:
        return Match(None, "none", score(account, ranked[0]) if ranked else 0, "no match")
    top = score(account, ranked[0])
    second = score(account, ranked[1]) if len(ranked) > 1 else 0
    sure = top >= SURE and top - second >= 10  # and nobody else comes close
    return Match(ranked[0].id, "name", top, "auto" if sure else "review")


def main() -> None:
    logging.basicConfig(level=config.LOG_LEVEL, format="%(levelname)s %(message)s")
    # Customers come straight from the app: no second copy of phone numbers in the warehouse.
    with psycopg.connect(config.DATABASE_URL) as src, psycopg.connect(config.WAREHOUSE_URL) as wh:
        customers = [
            Person.read(*row)
            for row in src.execute(
                "SELECT customer_id, name, phone, email, city FROM app.customers"
                " ORDER BY customer_id"
            )
        ]
        accounts = [
            Person.read(*row)
            for row in wh.execute(
                "SELECT account_no, account_name, phone, email, city FROM raw.finance_customers"
            )
        ]
        matches = {a.id: match(a, customers) for a in accounts}
        wh.execute("TRUNCATE ref.customer_map")
        wh.cursor().executemany(
            "INSERT INTO ref.customer_map VALUES (%s, %s, %s, %s, %s)",
            [(id, m.customer_id, m.method, m.score, m.status) for id, m in matches.items()],
        )
    for (status, method), n in sorted(
        Counter((m.status, m.method) for m in matches.values()).items()
    ):
        log.info("%-8s by %-5s %d", status, method, n)
