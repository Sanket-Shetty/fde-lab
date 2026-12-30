"""Three ways to wait one second. Run: uv run uvicorn api_blocking:app --app-dir demos"""

import asyncio
import time

from fastapi import FastAPI

app = FastAPI()


@app.get("/def")
def plain():  # FastAPI runs this in a thread
    time.sleep(1)


@app.get("/async-bad")
async def blocking():  # this stops the whole server for a second
    time.sleep(1)


@app.get("/async-good")
async def awaiting():  # this lets others work while it waits
    await asyncio.sleep(1)
