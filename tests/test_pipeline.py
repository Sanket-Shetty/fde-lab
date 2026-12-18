"""Integration tests: run the whole fde-clean pipeline end to end."""

import json
from pathlib import Path

import pytest

from fde_lab import clean, config

REAL_DATA = Path(__file__).parent.parent / "data" / "freshcart_raw"


def run_clean(monkeypatch, tmp_path: Path, data_dir: Path) -> dict:
    monkeypatch.chdir(tmp_path)  # outputs go to tmp_path/data/clean
    monkeypatch.setattr(config, "DATA_DIR", str(data_dir))
    clean.main()
    return json.loads((tmp_path / "data" / "clean" / "report.json").read_text())


@pytest.mark.integration
def test_pipeline_on_small_known_file(monkeypatch, tmp_path, raw_dir):
    report = run_clean(monkeypatch, tmp_path, raw_dir)

    assert report["raw_rows"] == 5
    assert report["duplicates_removed"] == 1
    assert report["rejected_rows"] == 1
    assert report["clean_rows"] == 3
    assert report["delivered_revenue_by_city"] == {"Pune": 1000.5, "Mumbai": 215.0}
    rejected = (tmp_path / "data" / "clean" / "orders_rejected.csv").read_text()
    assert "unknown city: 'Chennai'" in rejected


@pytest.mark.integration
@pytest.mark.skipif(not REAL_DATA.exists(), reason="sample data not downloaded")
def test_pipeline_on_real_sample_reconciles(monkeypatch, tmp_path):
    report = run_clean(monkeypatch, tmp_path, REAL_DATA)

    assert (report["raw_rows"], report["clean_rows"]) == (106, 97)
    total = report["clean_rows"] + report["duplicates_removed"] + report["rejected_rows"]
    assert total == report["raw_rows"]
    assert report["delivered_revenue_by_city"]["Delhi"] == 19296.2
