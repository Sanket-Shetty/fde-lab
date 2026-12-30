"""Who is calling, and what may they do? An API key can read; a token can do what it says."""

import hmac
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, Security
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer

from fde_lab import config

READ, REPORT = "metrics:read", "issues:write"
TOKEN_LIFE = timedelta(minutes=30)
AUDIENCE = "freshcart-metrics"

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
bearer_header = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Caller:
    name: str
    scopes: frozenset[str]


def same(given: str, expected: str) -> bool:
    """Compare secrets in constant time. An empty expected secret never matches."""
    return bool(expected) and hmac.compare_digest(given.encode(), expected.encode())


def make_token(name: str, scopes: list[str], life: timedelta = TOKEN_LIFE) -> str:
    expires = datetime.now(UTC) + life
    claims = {"sub": name, "scope": " ".join(scopes), "aud": AUDIENCE, "exp": expires}
    return jwt.encode(claims, config.METRICS_JWT_SECRET, algorithm="HS256")


def unauthorized(why: str) -> HTTPException:
    return HTTPException(401, why, headers={"WWW-Authenticate": "Bearer"})


def get_caller(
    key: Annotated[str | None, Security(api_key_header)],
    bearer: Annotated[HTTPAuthorizationCredentials | None, Security(bearer_header)],
) -> Caller:
    if key and same(key, config.METRICS_API_KEY):
        return Caller("api-key", frozenset({READ}))
    if bearer:
        try:
            claims = jwt.decode(
                bearer.credentials,
                config.METRICS_JWT_SECRET,
                algorithms=["HS256"],  # never trust the algorithm named inside the token
                audience=AUDIENCE,
                options={"require": ["exp", "sub", "scope"]},
            )
        except jwt.ExpiredSignatureError:
            raise unauthorized("token has expired, get a new one") from None
        except jwt.InvalidTokenError:
            raise unauthorized("token is not valid") from None
        return Caller(claims["sub"], frozenset(claims["scope"].split()))
    raise unauthorized("send X-API-Key or a Bearer token")


def needs(scope: str) -> Callable[[Caller], Caller]:
    """A dependency that lets only callers with this scope through."""

    def check(caller: Annotated[Caller, Depends(get_caller)]) -> Caller:
        if scope not in caller.scopes:
            raise HTTPException(403, f"this needs the scope {scope}")
        return caller

    return check
