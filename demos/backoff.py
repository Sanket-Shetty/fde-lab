"""Exponential backoff with jitter: how long to wait before each retry."""

import random

random.seed(1)  # same numbers every run, for the demo
for attempt in range(1, 7):
    base = min(30.0, 0.5 * 2 ** (attempt - 1))  # 0.5, 1, 2, 4 ... capped at 30 s
    wait = base * random.uniform(0.8, 1.2)  # +/- 20% jitter
    print(f"after failure {attempt}: wait {base:>4} s, with jitter {wait:5.2f} s")
