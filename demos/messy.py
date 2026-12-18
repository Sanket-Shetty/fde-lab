import json

from fde_lab.models import Order


def total(orders: list[Order]) -> float:
    result = 0.0
    for o in orders:
        if o.amount != None:
            result = result + o.amount
    return result


def load(path: str) -> dict:
    data = json.loads(open(path).read())
    return data
