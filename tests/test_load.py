"""Unit tests for the loader's pure parts (no database needed)."""

from pathlib import Path

from fde_lab.load import TABLES, read_rows


def test_read_rows_maps_columns_and_blanks_to_null(tmp_path: Path) -> None:
    f = tmp_path / "stores.csv"
    f.write_text("store_id,city,opened\nFC-01,,2020-01-15\n")
    columns = {"store_id": "store_id", "city": "city", "opened_on": "opened"}
    assert read_rows(f, columns) == [("FC-01", None, "2020-01-15")]


def test_parents_load_before_orders() -> None:
    names = [t.name for t in TABLES]
    assert names.index("orders") > names.index("customers")
    assert names.index("orders") > names.index("stores")
