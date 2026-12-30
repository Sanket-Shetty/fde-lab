"""How alike are two names? 100 = the same."""

from rapidfuzz import fuzz

PAIRS = [
    ("chetan gowda", "chethan gowda"),
    ("rao venkatesh", "venkatesh rao"),
    ("laxmi narayanan", "lakshmi narayanan"),
    ("md irfan", "mohammed irfan"),
    ("anjali rao", "anjali rai"),
]
print(f"{'':37}ratio  sorted")
for a, b in PAIRS:
    print(f"{a:<18} {b:<18} {fuzz.ratio(a, b):>4.0f} {fuzz.token_sort_ratio(a, b):>7.0f}")
