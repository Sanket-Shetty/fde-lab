from pathlib import Path

orders = Path("data/freshcart_raw/orders")
first = orders / "orders_2026-11-01.csv"
print(first.name, first.stem, first.suffix)
print(first.exists(), orders.is_dir())
print(sorted(p.name for p in orders.glob("*.csv")))
print(first.read_text().splitlines()[0])
out = Path("data/clean")
out.mkdir(parents=True, exist_ok=True)
(out / "hello.txt").write_text("written by pathlib\n")
print((out / "hello.txt").read_text(), end="")
