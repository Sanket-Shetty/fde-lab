"""Ten callers at the same moment. How long until all have an answer?"""

import time
from concurrent.futures import ThreadPoolExecutor

import httpx

for path in ("def", "async-bad", "async-good"):
    start = time.perf_counter()
    with ThreadPoolExecutor(10) as pool:
        list(pool.map(lambda _: httpx.get(f"http://localhost:8000/{path}", timeout=30), range(10)))
    print(f"{path:<11} {time.perf_counter() - start:5.1f} s")
