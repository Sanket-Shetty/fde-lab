"""The smallest useful API. Run: uv run uvicorn api_hello:app --app-dir demos --reload"""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()
STORES = {1: "Mumbai", 2: "Pune", 3: "Bengaluru"}


@app.get("/stores/{number}")
def get_store(number: int, shout: bool = False):
    city = STORES.get(number, "unknown")
    return {"number": number, "city": city.upper() if shout else city}


class CustomerOut(BaseModel):
    customer_id: str
    city: str


@app.get("/customers/leaky")
def leaky():
    return {"customer_id": "C001", "city": "Pune", "phone": "9000001001"}


@app.get("/customers/safe")
def safe() -> CustomerOut:
    return {"customer_id": "C001", "city": "Pune", "phone": "9000001001"}
