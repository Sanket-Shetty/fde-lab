from datetime import UTC, datetime, timedelta

from fde_lab.incremental import EPOCH, window

WATERMARK = datetime(2026, 11, 5, 19, 30, tzinfo=UTC)


def test_first_run_reads_everything():
    assert window(EPOCH) < datetime(2000, 1, 1, tzinfo=UTC)


def test_normal_run_looks_back_a_little():
    assert window(WATERMARK) == WATERMARK - timedelta(minutes=5)


def test_backfill_uses_its_own_start():
    since = datetime(2026, 11, 4, tzinfo=UTC)
    assert window(WATERMARK, since) == since
