"""Tests for reading CSV files (they touch the file system, via tmp_path)."""

from fde_lab.ingest import count_by, read_orders


def test_read_orders_reads_every_file(tmp_path):
    header = "order_id,status\n"
    (tmp_path / "orders_2026-11-01.csv").write_text(header + "1,delivered\n2,pending\n")
    (tmp_path / "orders_2026-11-02.csv").write_text(header + "3,delivered\n")
    (tmp_path / "notes.txt").write_text("not an orders file")

    rows = read_orders(tmp_path)

    assert [r["order_id"] for r in rows] == ["1", "2", "3"]


def test_read_orders_empty_folder(tmp_path):
    assert read_orders(tmp_path) == []


def test_count_by_normalises_case_and_spaces():
    rows = [{"status": "Delivered"}, {"status": " delivered "}, {"status": "pending"}]
    assert count_by(rows, "status") == {"delivered": 2, "pending": 1}
