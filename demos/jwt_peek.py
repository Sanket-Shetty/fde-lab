"""Open a token without any secret, then try to cheat."""

import base64
import json
from datetime import timedelta

import jwt

from fde_lab import config
from fde_lab.metrics_api.auth import AUDIENCE, READ, make_token

token = make_token("freshcart-ops", [READ])
head, body, signature = token.split(".")


def unpack(part: str) -> dict:
    return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))


def check(name: str, token: str) -> None:
    try:
        jwt.decode(token, config.METRICS_JWT_SECRET, algorithms=["HS256"], audience=AUDIENCE)
        print(f"{name:<9} accepted")
    except jwt.InvalidTokenError as err:
        print(f"{name:<9} {type(err).__name__}: {err}")


print("header: ", unpack(head))
print("payload:", unpack(body))

claims = unpack(body) | {"scope": "metrics:read issues:write"}  # give myself more rights
cheat = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
check("original", token)
check("changed", f"{head}.{cheat}.{signature}")
check("expired", make_token("freshcart-ops", [READ], life=timedelta(minutes=-1)))
